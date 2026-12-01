#include "net_common.h"

static int server(const char *host, const char *port) {
    int fd=bound_socket(host,port,SOCK_DGRAM);
    if(fd<0) { perror("bind"); return 1; }
    fprintf(stderr,"UDP listening %s:%s; max datagram 2048 bytes\n",host,port);
    for(;;) {
        char buf[2048]; struct sockaddr_storage peer;
        struct iovec iov={ .iov_base=buf, .iov_len=sizeof(buf) };
        struct msghdr msg={ .msg_name=&peer,.msg_namelen=sizeof(peer),.msg_iov=&iov,.msg_iovlen=1 };
        ssize_t n=recvmsg(fd,&msg,0);
        if(n<0) { if(errno==EINTR) continue; perror("recvmsg"); break; }
        if(msg.msg_flags & MSG_TRUNC) { fprintf(stderr,"drop: truncated datagram\n"); continue; }
        ssize_t sent;
        do { sent=sendto(fd,buf,(size_t)n,0,(struct sockaddr *)&peer,msg.msg_namelen); } while(sent<0 && errno==EINTR);
        if(sent!=n) perror("sendto");
    }
    close(fd); return 1;
}
static int client(const char *host,const char *port,const char *text) {
    struct addrinfo hints={0},*list=NULL;
    hints.ai_family=AF_UNSPEC;hints.ai_socktype=SOCK_DGRAM;
    int rc=getaddrinfo(host,port,&hints,&list);
    if(rc) { fprintf(stderr,"getaddrinfo: %s\n",gai_strerror(rc));return 1; }
    int fd=-1;
    for(struct addrinfo *a=list;a;a=a->ai_next) {
        fd=socket(a->ai_family,a->ai_socktype,a->ai_protocol);
        if(fd>=0 && connect(fd,a->ai_addr,a->ai_addrlen)==0) break;
        if(fd>=0)close(fd);
        fd=-1;
    }
    freeaddrinfo(list);
    if(fd<0) { perror("UDP connect");return 1; }
    size_t len=strlen(text);
    if(len>2048) { fprintf(stderr,"message exceeds 2048 bytes\n");close(fd);return 1; }
    if(send(fd,text,len,0)!=(ssize_t)len) { perror("send");close(fd);return 1; }
    if(wait_io(fd,POLLIN,now_ms()+2000)<0) { perror("wait reply");close(fd);return 1; }
    char reply[2048];ssize_t n=recv(fd,reply,sizeof(reply),0);
    if(n<0) { perror("recv");close(fd);return 1; }
    if((size_t)n!=len || memcmp(reply,text,len)!=0) { fprintf(stderr,"reply mismatch\n");close(fd);return 1; }
    printf("echo %zd bytes: ",n);fwrite(reply,1,(size_t)n,stdout);putchar('\n');
    close(fd);return 0;
}
int main(int argc,char **argv) {
    if(argc==4 && strcmp(argv[1],"server")==0)return server(argv[2],argv[3]);
    if(argc==5 && strcmp(argv[1],"client")==0)return client(argv[2],argv[3],argv[4]);
    fprintf(stderr,"Usage: %s server HOST PORT | client HOST PORT MESSAGE\n",argv[0]);return 2;
}
