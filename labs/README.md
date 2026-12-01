# Mã mẫu và lab Linux Networking

Các file trong thư mục này được giải thích trong giáo trình Markdown và HTML.

## Build và kiểm tra không cần sudo

Từ thư mục cha chứa labs/:

```bash
make -C labs
make -C labs test
```

Cần Linux, compiler C và Python 3. Tests dùng loopback và không thay cấu hình mạng.

## Ví dụ ngay trên loopback

Terminal A:

```bash
./labs/epoll_echo 127.0.0.1 9001
```

Terminal B:

```bash
./labs/framed_echo client 127.0.0.1 9001 HELLO
./labs/telemetry_client 127.0.0.1 9001 5
```

## Lab network namespace

Dùng VM Linux riêng đã cài iproute2, ping, tcpdump, nftables, conntrack và iperf3.

```bash
sudo bash labs/setup.sh
sudo ip netns exec lnx-router nft -f labs/gateway.nft
```

Terminal A:

```bash
sudo ip netns exec lnx-server ./labs/epoll_echo 0.0.0.0 9001
```

Terminal B:

```bash
sudo ip netns exec lnx-client ./labs/telemetry_client 10.10.1.1 15201 5
```

Dừng process trong namespace bằng Ctrl+C trước khi chạy `sudo bash labs/cleanup.sh`.
`topology.sh bridge setup|cleanup` và `topology.sh dual setup|cleanup` là topology riêng.
`trace.sh` cần tracefs và quyền root, được giải thích ở chương 18.

`gateway.nft` dùng inet NAT (cần kernel hỗ trợ, từ Linux 5.2), chỉ áp trong lnx-router.
Nó tạo table mới; hãy dùng lab sạch. Cần địa chỉ/route IPv6 chương 5 để thử luồng IPv6.

Các ví dụ C là chương trình giảng dạy có giới hạn payload/connection, chưa phải dịch vụ
production có TLS, xác thực, persistence hay application deduplication.
