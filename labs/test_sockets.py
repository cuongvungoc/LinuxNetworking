#!/usr/bin/env python3
"""Behavior checks over loopback; no sudo or namespace mutation required."""
import concurrent.futures
import contextlib
import socket
import struct
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

def free_port(kind=socket.SOCK_STREAM):
    with socket.socket(socket.AF_INET, kind) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]

@contextlib.contextmanager
def server(program, port):
    args = [str(HERE / program)]
    if program != 'epoll_echo':
        args.append('server')
    args += ['127.0.0.1', str(port)]
    p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 3
        while True:
            if p.poll() is not None:
                raise RuntimeError(f'{program} exited during startup')
            try:
                if program == 'udp_echo':
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                        s.settimeout(.1)
                        s.sendto(b'ready', ('127.0.0.1', port))
                        assert s.recv(100) == b'ready'
                else:
                    with socket.create_connection(('127.0.0.1', port), timeout=.1):
                        pass
                break
            except (OSError, AssertionError):
                if time.monotonic() > deadline:
                    raise
                time.sleep(.02)
        yield p
    finally:
        p.terminate()
        try:
            p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill(); p.wait()

def frame(data):
    return struct.pack('!I', len(data)) + data

def exact(s, n):
    data = bytearray()
    while len(data) < n:
        chunk = s.recv(n - len(data))
        if not chunk:
            raise RuntimeError('unexpected EOF')
        data.extend(chunk)
    return bytes(data)

def receive(s):
    n, = struct.unpack('!I', exact(s, 4))
    assert n <= 4096
    return exact(s, n)

def closed(s):
    try:
        return s.recv(1) == b''
    except ConnectionResetError:
        return True

def test_udp():
    port = free_port(socket.SOCK_DGRAM)
    with server('udp_echo', port), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(.2)
        for data in (b'', b'hello', b'\x00\xff', b'x'*2048):
            s.sendto(data, ('127.0.0.1', port))
            assert s.recv(4096) == data
        s.sendto(b'x'*3000, ('127.0.0.1', port))
        try:
            s.recv(4096)
            raise AssertionError('truncated datagram was echoed')
        except TimeoutError:
            pass
        s.sendto(b'ok', ('127.0.0.1', port))
        assert s.recv(4096) == b'ok'
    print('PASS UDP: empty/binary/max payload, truncation drop and recovery')

def test_framing(program):
    port = free_port()
    with server(program, port):
        with socket.create_connection(('127.0.0.1', port), timeout=2) as s:
            data = frame(b'hello')
            for b in data[:4]:
                s.sendall(bytes([b]))
            s.sendall(data[4:] + frame(b'') + frame(b'\x00'*4096))
            s.shutdown(socket.SHUT_WR)
            assert receive(s) == b'hello'
            assert receive(s) == b''
            assert receive(s) == b'\x00'*4096
            assert closed(s)
        with socket.create_connection(('127.0.0.1', port), timeout=2) as s:
            s.sendall(struct.pack('!I', 4097))
            assert closed(s)
        with socket.create_connection(('127.0.0.1', port), timeout=2) as s:
            s.sendall(struct.pack('!I', 10) + b'abc')
            s.shutdown(socket.SHUT_WR)
            assert closed(s)
        with socket.create_connection(('127.0.0.1', port), timeout=2) as s:
            s.sendall(frame(b'alive'))
            assert receive(s) == b'alive'
    print(f'PASS {program}: split/coalesced frames, empty/max frame, half-close, oversize/truncated rejection')

def test_epoll_concurrency():
    port = free_port()
    with server('epoll_echo', port):
        with socket.create_connection(('127.0.0.1', port), timeout=2) as slow:
            slow.settimeout(.05)
            # Bounded load; let socket buffers fill without reading replies.
            packet = frame(b'z'*4096)
            for _ in range(2048):
                try:
                    slow.sendall(packet)
                except TimeoutError:
                    break
            def exchange(i):
                with socket.create_connection(('127.0.0.1', port), timeout=2) as s:
                    payload = f'client-{i}'.encode()
                    s.sendall(frame(payload))
                    assert receive(s) == payload
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(exchange, range(16)))
    print('PASS epoll: other clients progress while one peer does not read')

def test_telemetry_retry():
    port = free_port()
    p = subprocess.Popen([str(HERE/'telemetry_client'), '127.0.0.1', str(port), '2'],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        time.sleep(.2)  # First connection attempt is refused; server starts later.
        with server('epoll_echo', port):
            out, err = p.communicate(timeout=8)
            assert p.returncode == 0, err
            assert 'ack seq=0' in out and 'ack seq=1' in out, out
            assert 'reconnect in' in err, err
    finally:
        if p.poll() is None:
            p.kill(); p.wait()
    print('PASS telemetry: bounded retry then acknowledged sequence 0/1')

if __name__ == '__main__':
    test_udp()
    test_framing('framed_echo')
    test_framing('epoll_echo')
    test_epoll_concurrency()
    test_telemetry_retry()
    print('All socket behavior checks passed; namespace/hardware labs require separate execution.')
