#include "net_common.h"

/* Sequential server for learning framing; week 11 removes global blocking. */
static int server(const char *host,const char *port) {
    int listenfd=bound_socket(host,port,SOCK_STREAM);
    if(listenfd<0 || listen(listenfd,16)<0) { perror("listen/bind");if(listenfd>=0)close(listenfd);return 1; }
    fprintf(stderr,"Framed TCP listening %s:%s\n",host,port);
    for(;;) {
        int fd=accept(listenfd,NULL,NULL);
        if(fd<0) { if(errno==EINTR)continue;perror("accept");break; }
        for(;;) {
            unsigned char buf[MAX_PAYLOAD];uint32_t len;
            int rc=recv_frame(fd,buf,&len,now_ms()+5000);
            if(rc==0)break;
            if(rc<0) { perror("recv_frame");break; }
            if(send_frame(fd,buf,len,now_ms()+5000)<0) { perror("send_frame");break; }
        }
        close(fd);
    }
    close(listenfd);return 1;
}
int main(int argc,char **argv) {
    if(argc==4 && strcmp(argv[1],"server")==0)return server(argv[2],argv[3]);
    if(argc!=5 || strcmp(argv[1],"client")!=0) {
        fprintf(stderr,"Usage: %s server HOST PORT | client HOST PORT MESSAGE\n",argv[0]);return 2;
    }
    size_t len=strlen(argv[4]);if(len>MAX_PAYLOAD){fprintf(stderr,"message too large\n");return 1;}
    int fd=connect_tcp(argv[2],argv[3],3000);
    if(fd<0){perror("connect_tcp");return 1;}
    unsigned char buf[MAX_PAYLOAD];uint32_t got;
    if(send_frame(fd,argv[4],(uint32_t)len,now_ms()+3000)<0 || recv_frame(fd,buf,&got,now_ms()+3000)!=1){perror("frame exchange");close(fd);return 1;}
    if(got!=len || memcmp(buf,argv[4],len)!=0){fprintf(stderr,"reply mismatch\n");close(fd);return 1;}
    printf("echo %u bytes: ",got);fwrite(buf,1,got,stdout);putchar('\n');
    close(fd);return 0;
}
