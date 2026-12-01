#include "net_common.h"
#include <sys/epoll.h>

#define CLIENTS 32
#define FRAME_CAP (MAX_PAYLOAD + 4u)
struct connection {
    int fd;
    unsigned char in[FRAME_CAP],out[FRAME_CAP];
    size_t have,need,outlen,sent;
    int64_t touched;
};
static void drop(int ep,struct connection *c) {
    if(c->fd>=0){epoll_ctl(ep,EPOLL_CTL_DEL,c->fd,NULL);close(c->fd);}
    memset(c,0,sizeof(*c));c->fd=-1;
}
static int interests(int ep,struct connection *c) {
    struct epoll_event event={0};
    /* At most one frame queued. Stop reading while output is pending. */
    event.events=c->outlen?EPOLLOUT:(EPOLLIN|EPOLLRDHUP);
    event.data.ptr=c;
    return epoll_ctl(ep,EPOLL_CTL_MOD,c->fd,&event);
}
static int receive_one(struct connection *c) {
    for(;;) {
        ssize_t n=recv(c->fd,c->in+c->have,c->need-c->have,0);
        if(n>0) {
            c->have+=(size_t)n;c->touched=now_ms();
            if(c->have<c->need)continue;
            if(c->need==4){
                uint32_t netlen;memcpy(&netlen,c->in,4);
                uint32_t len=ntohl(netlen);
                if(len>MAX_PAYLOAD){errno=EMSGSIZE;return -1;}
                c->need=4+(size_t)len;
                if(c->have<c->need)continue;
            }
            memcpy(c->out,c->in,c->need);c->outlen=c->need;c->sent=0;
            c->have=0;c->need=4;return 0;
        }
        if(n==0)return -1;
        if(errno==EINTR)continue;
        if(errno==EAGAIN||errno==EWOULDBLOCK)return 0;
        return -1;
    }
}
static int transmit_one(struct connection *c) {
    while(c->sent<c->outlen){
        ssize_t n=send(c->fd,c->out+c->sent,c->outlen-c->sent,MSG_NOSIGNAL);
        if(n>0){c->sent+=(size_t)n;c->touched=now_ms();continue;}
        if(n<0 && errno==EINTR)continue;
        if(n<0 && (errno==EAGAIN||errno==EWOULDBLOCK))return 0;
        return -1;
    }
    c->outlen=0;c->sent=0;return 0;
}
int main(int argc,char **argv){
    if(argc!=3){fprintf(stderr,"Usage: %s HOST PORT\n",argv[0]);return 2;}
    int listener=bound_socket(argv[1],argv[2],SOCK_STREAM);
    if(listener<0||nonblock(listener)<0||listen(listener,32)<0){perror("listener");if(listener>=0)close(listener);return 1;}
    int ep=epoll_create1(EPOLL_CLOEXEC);
    if(ep<0){perror("epoll_create1");close(listener);return 1;}
    struct epoll_event event={.events=EPOLLIN,.data.ptr=NULL};
    if(epoll_ctl(ep,EPOLL_CTL_ADD,listener,&event)<0){perror("epoll_ctl");close(listener);close(ep);return 1;}
    struct connection clients[CLIENTS];memset(clients,0,sizeof(clients));
    for(int i=0;i<CLIENTS;i++)clients[i].fd=-1;
    fprintf(stderr,"epoll framed echo %s:%s; %d clients\n",argv[1],argv[2],CLIENTS);
    for(;;){
        struct epoll_event events[CLIENTS+1];
        int count=epoll_wait(ep,events,CLIENTS+1,1000);
        if(count<0){if(errno==EINTR)continue;perror("epoll_wait");break;}
        for(int i=0;i<count;i++){
            struct connection *c=events[i].data.ptr;
            if(!c){
                for(;;){
                    int fd=accept(listener,NULL,NULL);
                    if(fd<0){if(errno==EINTR)continue;if(errno!=EAGAIN&&errno!=EWOULDBLOCK)perror("accept");break;}
                    int slot=0;while(slot<CLIENTS&&clients[slot].fd>=0)slot++;
                    if(slot==CLIENTS||nonblock(fd)<0){close(fd);continue;}
                    c=&clients[slot];memset(c,0,sizeof(*c));c->fd=fd;c->need=4;c->touched=now_ms();
                    event.events=EPOLLIN|EPOLLRDHUP;event.data.ptr=c;
                    if(epoll_ctl(ep,EPOLL_CTL_ADD,fd,&event)<0)drop(ep,c);
                }
                continue;
            }
            if(c->fd<0)continue;
            if(events[i].events&EPOLLERR){drop(ep,c);continue;}
            if(!c->outlen && (events[i].events&(EPOLLIN|EPOLLRDHUP|EPOLLHUP)) && receive_one(c)<0){drop(ep,c);continue;}
            if(c->outlen && transmit_one(c)<0){drop(ep,c);continue;}
            if(interests(ep,c)<0)drop(ep,c);
        }
        int64_t now=now_ms();
        for(int i=0;i<CLIENTS;i++)if(clients[i].fd>=0&&now-clients[i].touched>30000)drop(ep,&clients[i]);
    }
    for(int i=0;i<CLIENTS;i++)drop(ep,&clients[i]);
    close(ep);close(listener);return 1;
}
