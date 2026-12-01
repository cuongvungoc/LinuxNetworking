#ifndef NET_COMMON_H
#define NET_COMMON_H
#define _POSIX_C_SOURCE 200809L
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <netdb.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define MAX_PAYLOAD 4096u

/* Monotonic time: wall-clock adjustments do not extend I/O deadlines. */
static inline int64_t now_ms(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) { perror("clock_gettime"); exit(1); }
    return (int64_t)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}
static inline int nonblock(int fd) {
    int f = fcntl(fd, F_GETFL, 0);
    return f < 0 ? -1 : fcntl(fd, F_SETFL, f | O_NONBLOCK);
}
/* POLLHUP may coexist with unread data; caller must still call recv(). */
static inline int wait_io(int fd, short events, int64_t deadline) {
    for (;;) {
        int64_t left = deadline - now_ms();
        if (left <= 0) { errno = ETIMEDOUT; return -1; }
        struct pollfd p = { .fd = fd, .events = events };
        int rc = poll(&p, 1, left > INT_MAX ? INT_MAX : (int)left);
        if (rc > 0) {
            if (p.revents & POLLNVAL) { errno = EBADF; return -1; }
            return 0;
        }
        if (rc == 0) { errno = ETIMEDOUT; return -1; }
        if (errno != EINTR) return -1;
    }
}
/* AF_UNSPEC permits explicit IPv4 or IPv6 addresses. */
static inline int bound_socket(const char *host, const char *port, int type) {
    struct addrinfo hints = {0}, *list = NULL;
    hints.ai_family = AF_UNSPEC; hints.ai_socktype = type; hints.ai_flags = AI_PASSIVE;
    int rc = getaddrinfo(host, port, &hints, &list);
    if (rc != 0) { fprintf(stderr,"getaddrinfo: %s\n",gai_strerror(rc)); return -1; }
    int fd = -1;
    for (struct addrinfo *a=list; a; a=a->ai_next) {
        fd = socket(a->ai_family, a->ai_socktype, a->ai_protocol);
        if (fd < 0) continue;
        int one=1;
        if (setsockopt(fd,SOL_SOCKET,SO_REUSEADDR,&one,sizeof(one)) == 0 &&
            bind(fd,a->ai_addr,a->ai_addrlen) == 0) break;
        close(fd); fd=-1;
    }
    freeaddrinfo(list);
    return fd;
}
/* Deadline bounds connect attempts after DNS lookup. getaddrinfo is synchronous. */
static inline int connect_tcp(const char *host, const char *port, int timeout_ms) {
    struct addrinfo hints={0}, *list=NULL;
    hints.ai_family=AF_UNSPEC; hints.ai_socktype=SOCK_STREAM;
    int rc=getaddrinfo(host,port,&hints,&list);
    if (rc != 0) { fprintf(stderr,"getaddrinfo: %s\n",gai_strerror(rc)); errno=EHOSTUNREACH; return -1; }
    int fd=-1, saved=ECONNREFUSED;
    int64_t deadline=now_ms()+timeout_ms;
    for (struct addrinfo *a=list; a && now_ms()<deadline; a=a->ai_next) {
        fd=socket(a->ai_family,a->ai_socktype,a->ai_protocol);
        if(fd<0) { saved=errno; continue; }
        if(nonblock(fd)<0) { saved=errno; close(fd); fd=-1; continue; }
        rc=connect(fd,a->ai_addr,a->ai_addrlen);
        if(rc==0) break;
        if(errno==EINPROGRESS && wait_io(fd,POLLOUT,deadline)==0) {
            int error=0; socklen_t size=sizeof(error);
            if(getsockopt(fd,SOL_SOCKET,SO_ERROR,&error,&size)==0 && error==0) break;
            saved=error ? error : errno;
        } else saved=errno;
        close(fd); fd=-1;
    }
    freeaddrinfo(list);
    if(fd<0) errno=saved;
    return fd;
}
/* Return 1 = complete, 0 = clean EOF before any byte, -1 = error/truncated. */
static inline int read_exact(int fd, void *buf, size_t len, int64_t deadline) {
    size_t off=0;
    while(off<len) {
        ssize_t n=recv(fd,(char *)buf+off,len-off,MSG_DONTWAIT);
        if(n>0) { off+=(size_t)n; continue; }
        if(n==0) { if(off==0) return 0; errno=EPROTO; return -1; }
        if(errno==EINTR) continue;
        if(errno!=EAGAIN && errno!=EWOULDBLOCK) return -1;
        if(wait_io(fd,POLLIN,deadline)<0) return -1;
    }
    return 1;
}
static inline int write_all(int fd, const void *buf, size_t len, int64_t deadline) {
    size_t off=0;
    while(off<len) {
        ssize_t n=send(fd,(const char *)buf+off,len-off,MSG_DONTWAIT|MSG_NOSIGNAL);
        if(n>0) { off+=(size_t)n; continue; }
        if(n==0) { errno=EPIPE; return -1; }
        if(errno==EINTR) continue;
        if(errno!=EAGAIN && errno!=EWOULDBLOCK) return -1;
        if(wait_io(fd,POLLOUT,deadline)<0) return -1;
    }
    return 0;
}
static inline int send_frame(int fd, const void *buf, uint32_t len, int64_t deadline) {
    if(len>MAX_PAYLOAD) { errno=EMSGSIZE; return -1; }
    uint32_t netlen=htonl(len);
    if(write_all(fd,&netlen,4,deadline)<0) return -1;
    return write_all(fd,buf,len,deadline);
}
static inline int recv_frame(int fd, void *buf, uint32_t *len, int64_t deadline) {
    uint32_t netlen;
    int rc=read_exact(fd,&netlen,4,deadline);
    if(rc!=1) return rc;
    *len=ntohl(netlen);
    if(*len>MAX_PAYLOAD) { errno=EMSGSIZE; return -1; }
    if(*len==0) return 1;
    rc=read_exact(fd,buf,*len,deadline);
    if(rc==0) { errno=EPROTO; return -1; }
    return rc;
}
#endif
