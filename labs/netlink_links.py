#!/usr/bin/env python3
"""Dump interface name/index/flags via rtnetlink using Python standard library."""
import os
import socket
import struct

def align4(n):
    return (n + 3) & ~3

def main():
    seq = 1
    with socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, socket.NETLINK_ROUTE) as s:
        s.bind((0, 0)); s.settimeout(2)
        port_id = s.getsockname()[0]
        payload = struct.pack('=BBHiII', socket.AF_UNSPEC, 0, 0, 0, 0, 0)
        header = struct.pack('=IHHII', 16+len(payload), 18, 1|0x300, seq, port_id)
        s.sendto(header+payload, (0, 0))
        while True:
            data = s.recv(65535)
            offset = 0
            while offset+16 <= len(data):
                size, kind, flags, reply_seq, pid = struct.unpack_from('=IHHII', data, offset)
                if size < 16 or offset+size > len(data):
                    raise RuntimeError('invalid Netlink message length')
                body = data[offset+16:offset+size]
                offset += align4(size)
                if reply_seq != seq:
                    continue
                if kind == 3:  # NLMSG_DONE
                    if flags & 0x10:  # NLM_F_DUMP_INTR
                        raise RuntimeError('dump interrupted; retry')
                    return
                if kind == 2:  # NLMSG_ERROR (0 is ACK)
                    error, = struct.unpack_from('=i', body)
                    if error:
                        raise OSError(-error, os.strerror(-error))
                    continue
                if kind != 16 or len(body) < 16:  # RTM_NEWLINK
                    continue
                family, pad, link_type, index, iflags, change = struct.unpack_from('=BBHiII', body)
                attr = 16
                name = '?'
                while attr+4 <= len(body):
                    length, attr_type = struct.unpack_from('=HH', body, attr)
                    if length < 4 or attr+length > len(body):
                        raise RuntimeError('invalid attribute length')
                    if attr_type & 0x3fff == 3:  # IFLA_IFNAME
                        name = body[attr+4:attr+length].rstrip(b'\0').decode(errors='replace')
                    attr += align4(length)
                print(f'index={index} name={name} flags=0x{iflags:x}')

if __name__ == '__main__':
    main()
