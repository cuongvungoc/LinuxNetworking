#include "net_common.h"
#include <signal.h>

static volatile sig_atomic_t stopped=0;
static void stop_handler(int signo){(void)signo;stopped=1;}
static void pause_ms(unsigned ms){
    struct timespec ts={.tv_sec=ms/1000,.tv_nsec=(long)(ms%1000)*1000000};
    while(!stopped&&nanosleep(&ts,&ts)<0&&errno==EINTR){}
}
int main(int argc,char **argv){
    if(argc!=4){fprintf(stderr,"Usage: %s HOST PORT COUNT (0=forever)\n",argv[0]);return 2;}
    char *end=NULL;errno=0;unsigned long limit=strtoul(argv[3],&end,10);
    if(errno||!argv[3][0]||*end||argv[3][0]=='-'){fprintf(stderr,"invalid count\n");return 2;}
    struct sigaction sa={0};sa.sa_handler=stop_handler;sigemptyset(&sa.sa_mask);
    if(sigaction(SIGINT,&sa,NULL)<0||sigaction(SIGTERM,&sa,NULL)<0){perror("sigaction");return 1;}
    int fd=-1;unsigned backoff=1000;unsigned long seq=0;
    while(!stopped&&(!limit||seq<limit)){
        if(fd<0){fd=connect_tcp(argv[1],argv[2],3000);if(fd<0){perror("connect");goto retry;}}
        char payload[128],reply[MAX_PAYLOAD];uint32_t got=0;
        int n=snprintf(payload,sizeof(payload),"seq=%lu temp_mC=25000",seq);
        if(n<0||(size_t)n>=sizeof(payload)){fprintf(stderr,"format failed\n");break;}
        if(send_frame(fd,payload,(uint32_t)n,now_ms()+3000)<0||
           recv_frame(fd,reply,&got,now_ms()+3000)!=1||
           got!=(uint32_t)n||memcmp(reply,payload,(size_t)n)!=0){
            fprintf(stderr,"exchange failed; retry same seq=%lu\n",seq);
            close(fd);fd=-1;goto retry;
        }
        printf("ack %.*s\n",n,payload);fflush(stdout);seq++;backoff=1000;
        if(!limit||seq<limit)pause_ms(1000);
        continue;
retry:
        if(stopped)break;
        /* Small jitter derived from monotonic clock; no cryptographic purpose. */
        unsigned delay=backoff+(unsigned)(now_ms()%251);
        fprintf(stderr,"reconnect in %u ms\n",delay);pause_ms(delay);
        if(backoff<8000)backoff*=2;
    }
    if(fd>=0)close(fd);
    return stopped?0:(limit&&seq==limit?0:1);
}
