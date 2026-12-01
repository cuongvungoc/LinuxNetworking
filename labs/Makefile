CC ?= cc
CFLAGS ?= -std=c11 -O2 -g -Wall -Wextra -Wpedantic -Werror
PROGRAMS = udp_echo framed_echo epoll_echo telemetry_client
.PHONY: all clean test
all: $(PROGRAMS)
%: %.c net_common.h
	$(CC) $(CFLAGS) $< -o $@
test: all
	python3 test_sockets.py
clean:
	rm -f $(PROGRAMS)
