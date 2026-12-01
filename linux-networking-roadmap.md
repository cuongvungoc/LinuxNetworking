# Giáo trình tự học Linux Networking cho Embedded Software Engineer

> 24 chương / 24 tuần · 8–10 giờ/tuần · biên soạn 01/12/2026.

## Cách sử dụng giáo trình

Đọc lần lượt từ nền tảng tới ứng dụng, kernel, phần cứng và hiệu năng. Mỗi chương có giảng giải, ví dụ, lab, bài tập và lời giải. Nội dung cần học nằm trong tài liệu; liên kết ngoài dùng để kiểm chứng hoặc đọc sâu thêm. Các khối mã dài là source hoàn chỉnh được cung cấp cùng tài liệu.

Giả định biết C cơ bản và terminal; chương 1 ôn các phần C đặc biệt quan trọng cho networking. Máy học cần Linux/VM, compiler và các gói được liệt kê trong chương 1. Lần cài gói ban đầu cần repository hoặc bộ cài offline; việc đọc và lab nội bộ không cần Internet. Phần board có mô hình đủ để phân tích khi chưa có phần cứng, nhưng chỉ đánh dấu đã thực hành board sau khi đo thật.

Một nhịp học: đọc và dự đoán → chạy ví dụ → tạo lỗi → ghi bằng chứng → làm bài tập → đối chiếu lời giải. Output minh họa được ghi rõ; số đo thực phụ thuộc kernel, phần cứng và tải. Không giả định tài liệu đã kiểm chứng mọi board/BSP.

Mở `index.html` để dùng mục lục nhỏ, tìm kiếm, đánh dấu tiến độ, ghi chú, tải mã mẫu và tiếp tục vị trí đọc. Trang hoạt động offline và không tải thư viện ngoài. Dữ liệu học lưu trên trình duyệt; dùng Sao lưu JSON để chuyển máy/đường dẫn. Mã nguồn, capture và report của bạn cần sao lưu riêng.

## Mục lục

- [Chương 01 — Linux, C và bộ công cụ quan sát](#week-1)
- [Chương 02 — Namespace, veth và lab lặp lại được](#week-2)
- [Chương 03 — Ethernet, ARP và subnet](#week-3)
- [Chương 04 — Routing, ICMP và MTU](#week-4)
- [Chương 05 — TCP, UDP, DHCP, DNS và IPv6](#week-5)
- [Chương 06 — Linux bridge và VLAN](#week-6)
- [Chương 07 — Policy routing và cấu hình bền vững](#week-7)
- [Chương 08 — Quy trình chẩn đoán và DNS resolver](#week-8)
- [Chương 09 — UDP và vòng đời socket bằng C](#week-9)
- [Chương 10 — TCP framing, partial I/O và đóng kết nối](#week-10)
- [Chương 11 — Nonblocking I/O, poll/epoll và backpressure](#week-11)
- [Chương 12 — Netfilter hooks và firewall có trạng thái](#week-12)
- [Chương 13 — SNAT, masquerade và conntrack](#week-13)
- [Chương 14 — DNAT, port forwarding và truy vết rule](#week-14)
- [Chương 15 — Đường TX: socket tới driver](#week-15)
- [Chương 16 — Đường RX, NAPI và softirq](#week-16)
- [Chương 17 — qdisc, Netlink và các cấu trúc trung tâm](#week-17)
- [Chương 18 — Tracing một đường đi packet cụ thể](#week-18)
- [Chương 19 — MAC, PHY, MDIO và Device Tree](#week-19)
- [Chương 20 — Driver Ethernet: probe, DMA và RX/TX ring](#week-20)
- [Chương 21 — Bring-up, link và lỗi phần cứng](#week-21)
- [Chương 22 — Đo throughput, latency và packet loss](#week-22)
- [Chương 23 — Queueing, offload và tối ưu có bằng chứng](#week-23)
- [Chương 24 — Dự án Linux gateway và telemetry](#week-24)

## Khung 8 giai đoạn

| Tuần | Nội dung |
|---|---|
| 01–02 | Nền tảng & môi trường |
| 03–05 | Giao thức & đường đi packet |
| 06–08 | Cấu hình & chẩn đoán |
| 09–11 | Lập trình socket bằng C |
| 12–14 | Firewall, NAT & conntrack |
| 15–18 | Linux networking stack |
| 19–21 | Ethernet trên embedded Linux |
| 22–24 | Hiệu năng & dự án tổng hợp |

<a id="week-1"></a>

## Chương 01 — Linux, C và bộ công cụ quan sát

### Vì sao một kết nối cần cả ứng dụng và kernel?

Giả sử một cảm biến cần gửi chuỗi `temp=25` tới server. Ứng dụng sở hữu chuỗi byte trong bộ nhớ của process. Kernel sở hữu TCP/IP stack, routing table và driver interface. Lệnh `send()` là điểm ứng dụng yêu cầu kernel tiếp nhận dữ liệu; driver và phần cứng thực hiện những bước tiếp theo. Vì mỗi tầng có trạng thái riêng, “ứng dụng gọi send thành công” chưa chứng minh server đã xử lý dữ liệu.

Một **process** là chương trình đang chạy cùng tài nguyên của nó. **Thread** là luồng thực thi trong process; các thread thường dùng chung bộ nhớ. **File descriptor**, viết tắt FD, là số nguyên làm tay cầm tới một đối tượng kernel: file, pipe hoặc socket. FD `3` chỉ có ý nghĩa trong bảng descriptor của process đó, không phải port 3. Port là số trong địa chỉ tầng transport, ví dụ TCP 9000.

Khi ứng dụng gọi syscall, CPU đi vào kernel theo một đường được kiểm soát. **Blocking** nghĩa là thread có thể ngủ chờ điều kiện, ví dụ dữ liệu đến; **nonblocking** yêu cầu trả về khi chưa thể tiến hành, thường bằng `EAGAIN`. Thread ngủ không đồng nghĩa CPU bận quay vòng. Sau này poll/epoll cho phép một thread chờ nhiều socket.

```text
Buffer của process → socket API → TCP/UDP → IP → interface/driver → link
                    syscall      kernel                     phần cứng
```

### C tối thiểu để đọc ví dụ mạng

Một buffer C gồm địa chỉ và độ dài. Chuỗi có ký tự kết thúc `\0`, nhưng packet nhị phân không có nghĩa vụ chứa ký tự đó. Vì thế `recv()` trả số byte phải được dùng trực tiếp; gọi `strlen()` trên dữ liệu nhận chưa kết thúc có thể đọc vượt buffer. `sizeof(pointer)` chỉ là kích thước con trỏ, không phải vùng nhớ được trỏ tới.

`uint16_t` và `uint32_t` biểu diễn số nguyên có độ rộng xác định. Host có thể lưu byte thấp trước; network byte order dùng byte cao trước. Giá trị `0x1234` được truyền bằng hai byte `12 34`. Dùng `htons/ntohs` cho 16 bit, `htonl/ntohl` cho 32 bit. Không gửi trực tiếp một C struct: compiler có thể chèn padding, endian khác nhau và pointer không có ý nghĩa trên máy khác.

```c
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
int main(void) {
    uint32_t n = htonl(0x01020304u);
    const unsigned char *p = (const unsigned char *)&n;
    for (unsigned i = 0; i < sizeof(n); i++) printf("%02x ", p[i]);
    puts("");
    return 0;
}
```

Lưu thành `bytes.c`, chạy `cc -Wall -Wextra bytes.c -o bytes && ./bytes`. Output là `01 02 03 04` trên host little-endian lẫn big-endian. Cast sang `unsigned char *` cho phép quan sát biểu diễn byte của đối tượng.

### Dựng bàn học và đọc output Linux

Các lab dùng Linux, iproute2, Python 3 và compiler C. Cài gói một lần cần kho phần mềm hoặc bộ cài offline; nội dung giáo trình và lab nội bộ không cần Internet sau khi chuẩn bị.

```bash
sudo apt update
sudo apt install iproute2 iputils-ping iputils-tracepath tcpdump ethtool \
  iperf3 nftables conntrack dnsutils curl strace build-essential \
  python3 dnsmasq-base busybox openssl
mkdir -p notes captures
uname -r
ip -br link
ip -br address
ip route
ss -lnt
```

Ví dụ `eth0 UP 192.168.1.20/24` cho biết interface đã có địa chỉ. Dòng `default via 192.168.1.1 dev eth0` chỉ đường dùng khi không có prefix cụ thể hơn. `ss -lnt` đọc các TCP listener: `-l` listening, `-n` không phân giải tên, `-t` TCP. Listener `127.0.0.1:9000` chỉ nhận qua loopback của namespace hiện tại; `0.0.0.0:9000` nhận trên các địa chỉ IPv4 cục bộ phù hợp.

Thử `strace -e trace=network python3 -m http.server 8000 --bind 127.0.0.1` trong terminal A, rồi `curl http://127.0.0.1:8000/` ở B. Dừng server bằng Ctrl+C. Bạn sẽ thấy socket, bind, listen, accept và truyền dữ liệu; FD listener và FD accepted là hai đối tượng khác nhau. Đây là dịch vụ loopback, không phụ thuộc Internet.

### Bài tập và lỗi để tự phân tích

1. Chạy hai HTTP server cùng bind 127.0.0.1:8000 trong một namespace. Dự đoán syscall nào thất bại.
2. Đổi server thứ hai sang port 8001. Dùng ss chứng minh có hai listener.
3. Một buffer được cấp phát 1024 byte, `recv()` trả 17. Bạn được phép phân tích bao nhiêu byte dữ liệu mới? Ghi lại trước khi mở lời giải.

### Lời giải và điều cần nhớ

Server thứ hai thường lỗi ở bind với `EADDRINUSE`; không phải “mạng chưa thông”. Sau khi đổi port, hai địa chỉ local socket khác nhau nên bind được. Với buffer nhận, chỉ 17 byte đầu là dữ liệu mới; phần còn lại không được coi là nội dung message. Bộ nhớ hợp lệ và số byte có ý nghĩa là hai khái niệm khác nhau.

Lưu output `uname`, `ip`, `ss`, một đoạn strace và ví dụ byte order. Các tên interface và FD trong máy bạn có thể khác ví dụ. Bằng chứng cần giữ là quan hệ giữa các thao tác, không phải sự trùng khớp từng con số.


<a id="week-2"></a>

## Chương 02 — Namespace, veth và lab lặp lại được

### Tạo nhiều máy bên trong một Linux kernel

[Ôn process và FD ở chương 1](#week-1). Một network namespace cung cấp không gian tài nguyên mạng riêng: interface, địa chỉ, route, socket/port, firewall và nhiều sysctl. Các namespace vẫn dùng cùng kernel; chúng không giả lập một kernel độc lập. Vì thế version kernel chung nhưng bảng route có thể khác hoàn toàn.

**Veth** là cặp interface ảo: frame truyền vào một đầu được đưa sang đầu kia. Chuyển mỗi đầu vào một namespace tạo một link giữa hai “máy”. Loopback `lo` là link nội bộ của namespace; localhost của client không phải localhost của server. Việc tạo namespace không tự gán địa chỉ, bật link hoặc tạo default route.

Ba namespace chung của giáo trình là `lnx-client`, `lnx-router`, `lnx-server`. Client và router dùng mạng 10.10.1.0/24; router và server dùng mạng 10.10.2.0/24. Router có hai interface, nên có thể chuyển packet giữa hai link khi forwarding được bật.

```text
lnx-client             lnx-router                  lnx-server
c0 10.10.1.2/24 ─── r0 10.10.1.1/24
                       r1 10.10.2.1/24 ─── s0 10.10.2.2/24
```

### Hiểu từng bước trong script setup

`ip netns add` tạo namespace có tên. `ip -n NAME` yêu cầu ip thao tác trong namespace đó. `ip netns exec NAME COMMAND` chạy một chương trình với network namespace được chọn; filesystem không tự trở thành một máy ảo riêng. Với `/etc/netns/NAME/`, ip-netns có thêm cơ chế bind mount một số file cấu hình khi exec, sẽ dùng ở chương DNS.

`ip addr add .../24` vừa gán địa chỉ vừa thường tạo connected route cho subnet. `ip link set ... up` thay đổi trạng thái quản trị. Carrier là trạng thái link phía dưới; `UP` và `LOWER_UP` vì thế có ý nghĩa khác nhau. Với veth, peer đang down có thể làm link không có carrier.

Default route của client trỏ 10.10.1.1, một next hop nằm trên link trực tiếp. Server cần default route về 10.10.2.1. Bật `net.ipv4.ip_forward=1` trong router cho phép IPv4 chuyển tiếp, nhưng không tự bỏ qua firewall.

### Lab đầy đủ và cách quan sát

Lưu script dưới đây thành `labs/setup.sh` nếu chỉ có một bản HTML, hoặc tải file ngay ở khối mã. Chạy từ thư mục dự án bằng `sudo bash labs/setup.sh`. Script cố ý dừng nếu namespace đã tồn tại để không trộn trạng thái cũ vào thí nghiệm mới.

**Tệp: `labs/setup.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
# Chạy trong VM Linux: sudo bash setup.sh
# Dừng nếu namespace đã tồn tại; dùng cleanup trước khi dựng lại.
if [ "$(id -u)" -ne 0 ]; then
  echo "Chạy script bằng sudo trong VM lab." >&2
  exit 1
fi
for ns in lnx-client lnx-router lnx-server; do
  if ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    echo "Namespace $ns đã tồn tại; cleanup trước khi dựng lại." >&2
    exit 1
  fi
done
for ns in lnx-client lnx-router lnx-server; do
  ip netns add "$ns"
  ip -n "$ns" link set lo up
done
# Tạo veth trực tiếp trong namespace để không đụng tên interface host.
ip -n lnx-client link add c0 type veth peer name r0 netns lnx-router
ip -n lnx-server link add s0 type veth peer name r1 netns lnx-router
ip -n lnx-client addr add 10.10.1.2/24 dev c0
ip -n lnx-router addr add 10.10.1.1/24 dev r0
ip -n lnx-router addr add 10.10.2.1/24 dev r1
ip -n lnx-server addr add 10.10.2.2/24 dev s0
ip -n lnx-client link set c0 up
ip -n lnx-router link set r0 up
ip -n lnx-router link set r1 up
ip -n lnx-server link set s0 up
ip -n lnx-client route add default via 10.10.1.1
ip -n lnx-server route add default via 10.10.2.1
ip netns exec lnx-router sysctl -w net.ipv4.ip_forward=1
echo "Lab sẵn sàng. Không có kết nối Internet mặc định."
ip netns exec lnx-client ping -c 3 10.10.2.2
```

```bash
sudo ip -n lnx-client -br address
sudo ip -n lnx-router route
sudo ip netns exec lnx-client ping -c 3 10.10.2.2
sudo ip -n lnx-client link set c0 down
sudo ip netns exec lnx-client ping -c 1 10.10.1.1
sudo ip -n lnx-client link set c0 up
```

Router phải có hai connected route: 10.10.1.0/24 qua r0 và 10.10.2.0/24 qua r1. Ping xuyên router thành công xác nhận đường đi và đường về cho trường hợp này. Khi c0 down, ping thất bại; địa chỉ có thể vẫn được liệt kê, cho thấy “đã cấu hình IP” chưa đủ cho kết nối.

### Thu dọn và giới hạn của mô hình

Ctrl+C tất cả tcpdump, iperf3 hoặc ứng dụng chạy trong namespace trước khi cleanup. Xóa tên namespace khi vẫn còn process không bảo đảm mọi tài nguyên được giải phóng ngay; process có thể vẫn giữ namespace cũ. Script cleanup sẽ báo PID và từ chối xóa trong trường hợp đó.

**Tệp: `labs/cleanup.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
# Trước hết Ctrl+C các capture, iperf3 và ứng dụng đang chạy trong lab.
if [ "$(id -u)" -ne 0 ]; then
  echo "Chạy script bằng sudo trong VM lab." >&2
  exit 1
fi
# Không xóa namespace khi còn process: tránh để lab cũ tồn tại ẩn.
for ns in lnx-client lnx-router lnx-server; do
  if ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    if [ -n "$(ip netns pids "$ns")" ]; then
      echo "$ns còn process; dừng các terminal/ứng dụng trong lab trước." >&2
      ip netns pids "$ns"
      exit 1
    fi
  fi
done
for ns in lnx-client lnx-router lnx-server; do
  if ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    ip netns del "$ns"
  fi
done
```

Veth giúp học Ethernet/IP và control plane, nhưng không tái hiện cáp, PHY, DMA, tốc độ thực hay interrupt moderation của NIC. Khi đo hiệu năng, CPU host và scheduling là một phần của môi trường đo. Lab này không có uplink Internet; tên miền bên ngoài chưa chắc phân giải được dù ping giữa client và server chạy.

### Bài tập

1. Vì sao hai namespace có thể cùng chạy server port 9000?
2. Bật interface nhưng chưa gán IP: nó đã có thể mang Ethernet frame chưa? Ping IPv4 cần thêm gì?
3. Xóa default route client rồi ping gateway và server. Giải thích sự khác biệt, sau đó cleanup/setup lại.

### Lời giải và bằng chứng cần lưu

Port nằm trong tài nguyên mạng cô lập nên không xung đột giữa hai namespace. Một interface lớp 2 có thể mang frame mà không cần địa chỉ IPv4 trên chính interface; ping IPv4 từ host cần địa chỉ nguồn và route phù hợp. Khi xóa default route, gateway vẫn cùng connected subnet nên có thể tới được, còn server khác subnet thường báo không có đường đi. Lưu topology, hai connected route, default route ở endpoint và output trước/sau khi làm link down.


<a id="week-3"></a>

## Chương 03 — Ethernet, ARP và subnet

### Frame, packet và phạm vi của địa chỉ

Ethernet vận chuyển **frame** trên một link lớp 2. IPv4 vận chuyển **packet** qua các mạng. TCP/UDP nằm trong IP; dữ liệu ứng dụng nằm bên trong transport. Khi đóng gói, mỗi tầng thêm thông tin của mình. Các từ frame/packet thường được dùng lẫn trong hội thoại, nhưng phân biệt chúng sẽ giúp đọc capture chính xác.

Một Ethernet header thông thường chứa MAC destination 6 byte, MAC source 6 byte và EtherType 2 byte. EtherType 0x0800 chỉ IPv4, 0x0806 chỉ ARP, 0x86dd chỉ IPv6. MAC broadcast `ff:ff:ff:ff:ff:ff` được phát trong broadcast domain; router IP thông thường không chuyển broadcast ARP qua subnet khác.

IPv4 có địa chỉ 32 bit. Prefix `/24` nghĩa là 24 bit đầu biểu diễn mạng, còn 8 bit cho phần host trong mô hình subnet này. Với 10.10.1.2/24, network là 10.10.1.0 và broadcast là 10.10.1.255. Phép AND giữa IP với netmask 255.255.255.0 tạo network address. Một `/27` có block 32 địa chỉ; 192.168.4.70/27 nằm trong block .64–.95, host thông thường .65–.94. Quy tắc loại network/broadcast không áp máy móc cho mọi prefix đặc biệt như /31.

### Tại sao cần ARP?

Route trả lời “đưa packet qua interface nào, tới next hop nào”. Ethernet cần MAC next hop để đóng frame. **ARP** giải quyết bước ánh xạ IPv4 next hop sang MAC trên link cục bộ. Nó không hỏi DNS và không tra MAC của server ở xa xuyên Internet.

Khi client gửi tới 10.10.2.2: route default chọn gateway 10.10.1.1; neighbor cache chưa có MAC gateway thì phát ARP request broadcast hỏi 10.10.1.1. Router trả ARP reply thường bằng unicast với MAC r0. Client lưu entry và gửi frame tới MAC r0, bên trong vẫn là IP destination 10.10.2.2. Router phân giải MAC 10.10.2.2 trên r1 nếu cần rồi tạo frame mới.

```text
Link client–router: Ethernet C → R0 | IPv4 10.10.1.2 → 10.10.2.2
Link router–server: Ethernet R1 → S | IPv4 10.10.1.2 → 10.10.2.2
```

Chưa có NAT thì IP source/destination không bị thay ở hai link; TTL sẽ giảm. Chữ C/R0/R1/S ở đây là MAC minh họa, không phải giá trị hex thực tế. Neighbor entry có vòng đời: có thể REACHABLE, STALE, DELAY, PROBE hoặc FAILED; STALE không đồng nghĩa packet chắc chắn bị drop. Kernel có thể dùng thông tin đã biết rồi kiểm tra reachability.

### Lab: đọc một lần ping từ lúc cache trống

Dựng lab [chương 2](#week-2). Terminal A chạy capture, terminal B xóa cache rồi ping. Lệnh `-n` tránh phân giải tên, `-i c0` chọn interface, `-e` in Ethernet header. MAC thay đổi giữa các lần dựng; không chép cứng MAC mẫu vào kết luận.

```bash
# Terminal A
sudo ip netns exec lnx-client tcpdump -ni c0 -e 'arp or icmp'
# Terminal B
sudo ip -n lnx-client neigh flush dev c0
sudo ip netns exec lnx-client ping -c 2 10.10.2.2
sudo ip -n lnx-client neigh show
```

Một phần output minh họa:

```text
ARP, Request who-has 10.10.1.1 tell 10.10.1.2
ARP, Reply 10.10.1.1 is-at <MAC-r0>
<MAC-c0> > <MAC-r0>, IPv4, 10.10.1.2 > 10.10.2.2: ICMP echo request
```

Trong capture bên client, thường không xuất hiện ARP hỏi 10.10.2.2. Để thấy bước ARP còn lại, bắt ở r1 và xóa neighbor cache r1. Nếu cache đã có entry hoặc có traffic nền, thứ tự dòng có thể khác; so sánh ý nghĩa trường thay vì bắt output giống tuyệt đối.

### Tạo lỗi và bài tập subnet

Đổi địa chỉ client thành 10.10.1.2/16 trên lab sạch. Connected route /16 làm client tưởng 10.10.2.2 nằm trực tiếp trên c0; nó có thể ARP cho server thay vì dùng default gateway. Trong cấu hình chuẩn không bật proxy ARP, không ai trên link này sở hữu IP đó, nên ARP không nhận được reply. Dùng `ip route get 10.10.2.2` để kiểm chứng route trước khi quy lỗi cáp.

1. Tính network/broadcast của 192.168.4.130/26.
2. Neighbor table khác routing table ở câu hỏi nào?
3. Nếu thấy ARP reply của gateway, đã chứng minh server hoạt động chưa?

### Lời giải

/26 có block 64 địa chỉ: .128–.191, host thông thường .129–.190. Route chọn next hop/interface; neighbor cung cấp địa chỉ lớp liên kết của next hop trên link. ARP reply gateway chỉ xác nhận một trao đổi cục bộ; server, route phía sau, firewall và ứng dụng vẫn cần kiểm tra. Sau bài sai prefix, cleanup/setup để quay lại /24 và lưu capture của cả hai trường hợp.


<a id="week-4"></a>

## Chương 04 — Routing, ICMP và MTU

### Quyết định route và đường về

[Chương 3](#week-3) đã chọn next hop bằng route. Trong một bảng routing, kernel ưu tiên prefix khớp dài nhất: /32 cụ thể hơn /24, /24 cụ thể hơn /0. Ví dụ route 10.10.2.0/24 đi r1 thắng default route dù default có metric nhỏ hơn; metric chủ yếu so sánh các lựa chọn phù hợp trong cùng ngữ cảnh. Chương 7 sẽ thêm rule để chọn bảng trước khi áp dụng tra cứu này.

Route `local` chỉ địa chỉ thuộc chính host, còn connected route chỉ mạng trực tiếp. Một packet nhận tại router có thể được giao cho socket cục bộ hoặc được forward; bật forwarding không làm mọi packet đều trở thành transit. Forwarding còn chịu firewall và các kiểm tra khác.

Luôn vẽ hai chiều. Request tới server không bảo đảm reply biết quay về. Trong lab, server dùng gateway 10.10.2.1 để tới nguồn 10.10.1.2. Xóa default route server có thể làm bạn thấy request ở s0 nhưng không thấy reply ở client. Đây là lý do một capture đơn lẻ không đủ kết luận end-to-end.

### TTL, ICMP và traceroute

IPv4 TTL giới hạn số hop, không phải thời gian truyền tính bằng giây trong hoạt động thông thường. Router giảm TTL khi forward; TTL cạn có thể tạo ICMP Time Exceeded. traceroute/tracepath khai thác việc này bằng probe có TTL tăng dần. Router có thể hạn chế ICMP hoặc có nhiều đường nên một dấu `*` không tự chứng minh forwarding hỏng.

ICMP mang thông báo điều khiển và lỗi, ngoài echo request/reply của ping. ICMP error thường trích một phần packet gốc để bên nhận liên hệ với flow. Ping dùng ICMP, vì thế ping thành công chưa kiểm tra TCP port 9000 hay DNS.

### MTU, MSS và Path MTU Discovery

**MTU** là kích thước packet lớp mạng mà link mang trong cấu hình thông thường, không bao gồm Ethernet header. Với IPv4 không option, ICMP echo có 20 byte IPv4 header và 8 byte ICMP header. `ping -s 1300` tạo packet IP khoảng 1328 byte. Nếu một link MTU 1200 và DF được đặt, router không thể chia packet đó theo IPv4 fragmentation; nó báo cần giảm kích thước bằng ICMP phù hợp.

Path MTU là MTU nhỏ nhất trên đường. **MSS** trong TCP chỉ payload TCP tối đa phía nhận quảng bá, không phải Ethernet MTU; với MTU 1500, header IPv4/TCP tối thiểu, giá trị thường gặp là 1460. Option và encapsulation có thể làm con số thực tế khác. IPv6 router không fragment như IPv4 router; bên gửi phải thích ứng với Packet Too Big hoặc cơ chế khám phá khác.

### Lab: thay một điều kiện mỗi lần

```bash
sudo ip -n lnx-client route get 10.10.2.2
sudo ip netns exec lnx-client tracepath -n 10.10.2.2
sudo ip netns exec lnx-router sysctl -w net.ipv4.ip_forward=0
sudo ip netns exec lnx-client ping -c 2 10.10.2.2
sudo ip netns exec lnx-router sysctl -w net.ipv4.ip_forward=1
sudo ip -n lnx-router link set r1 mtu 1200
sudo ip -n lnx-server link set s0 mtu 1200
sudo ip netns exec lnx-client ping -c 2 -M do -s 1300 10.10.2.2
sudo ip netns exec lnx-client ping -c 2 -M do -s 1100 10.10.2.2
```

Bắt bằng `tcpdump -ni r0 -vv icmp` trong router. Trường hợp 1300 vượt link đầu ra, 1100 thì không. Sau khi kernel học PMTU, lỗi lần sau có thể được phát hiện ngay ở nguồn và không tạo probe giống lần đầu. Output lỗi có thể khác theo phiên bản, nhưng bằng chứng cần giữ là kích thước, MTU, DF và ICMP/route cache liên quan.

### Bài tập

1. Một bảng có default qua A, 10.0.0.0/8 qua B và 10.10.0.0/16 qua C. Đích 10.10.2.2 đi đâu?
2. Link MTU 1280, ping IPv4 không option. Payload ICMP lớn nhất vừa MTU là bao nhiêu?
3. Kết nối TCP handshake được nhưng tải dữ liệu lớn treo. Nêu hai bằng chứng nên thu trước khi chỉnh buffer.

### Lời giải và cách khôi phục

Đích chọn C vì /16 dài nhất trong các prefix phù hợp. Payload ICMP tối đa là 1280−20−8 = 1252 byte khi không có option hay encapsulation bổ sung. Với TCP treo, thu capture hai phía để xem kích thước/retransmission và tìm ICMP fragmentation-needed/Packet Too Big; kiểm tra route/MTU cùng firewall. Tăng buffer không sửa được một PMTU black hole. Dừng capture, cleanup/setup để xóa MTU và trạng thái route đã học của lab cũ.


<a id="week-5"></a>

## Chương 05 — TCP, UDP, DHCP, DNS và IPv6

### TCP và UDP phục vụ hai kiểu trao đổi

Một địa chỉ IP xác định endpoint ở lớp mạng; port phân biệt các dịch vụ transport. TCP connection thường được nhận diện bằng local IP/port và remote IP/port trong namespace tương ứng. UDP cũng dùng source/destination port, nhưng bản thân nó không thiết lập kết nối tin cậy bằng handshake.

UDP có header 8 byte: source port, destination port, length và checksum. Một lần gửi tạo một datagram; receive nhận tối đa một datagram, có thể bị cắt nếu buffer nhỏ. Mất packet không làm UDP tự retransmit. TCP cung cấp stream byte có thứ tự; bên nhận dùng sequence number để sắp xếp và loại bản sao. “Tin cậy” của TCP không thay thế application acknowledgment cho nghiệp vụ đã xử lý.

Ví dụ handshake dùng số minh họa: client gửi SYN seq=100; server gửi SYN+ACK seq=500 ack=101; client ACK ack=501. SYN tiêu thụ một sequence number. Sau đó client gửi 5 byte thì ACK mong đợi có thể là 106. ACK là vị trí byte tiếp theo muốn nhận, không phải số thứ tự message. Khi đóng, FIN kết thúc một chiều gửi; hai chiều có thể đóng ở thời điểm khác nhau. RST kết thúc bất thường.

```text
Client                         Server
SYN seq=100 ------------------>
             <---------------- SYN,ACK seq=500 ack=101
ACK ack=501 ------------------>
5 byte seq=101 ---------------->
             <---------------- ACK ack=106
```

### DHCP và DNS diễn ra trước khi gửi dữ liệu thế nào?

DHCPv4 cấp cấu hình bằng trao đổi client/server. Khi chưa có lease, client thường phát Discover; server Offer; client Request lựa chọn; server ACK xác nhận. Lease có thời hạn và được gia hạn; boot lại không luôn bắt đầu toàn bộ chuỗi từ đầu. UDP server port 67, client port 68. Default gateway và DNS server là hai cấu hình khác nhau được cấp qua option.

DNS chuyển tên sang bản ghi: A cho IPv4, AAAA cho IPv6, CNAME là alias. Resolver có thể hỏi recursive server, cache kết quả theo TTL; NXDOMAIN là tên không tồn tại, khác SERVFAIL là không hoàn thành xử lý. DNS có thể chạy UDP hoặc TCP; ứng dụng dùng thư viện phân giải tên chứ không nhất thiết tự tạo DNS packet. Chương 8 có DNS server nội bộ để thực hành offline.

Lab DHCP tùy chọn: từ lab sạch, terminal A chạy dnsmasq chỉ trên r0, không mở DNS; terminal B gọi udhcpc cùng hook được cung cấp. Có thể chạy terminal C capture `udp port 67 or udp port 68` trên r0. Sau bài phải cleanup/setup để trả client về 10.10.1.2.

```bash
# Terminal A, cần dnsmasq-base
sudo ip netns exec lnx-router dnsmasq --conf-file=/dev/null --no-daemon --port=0 \
  --interface=r0 --bind-interfaces --dhcp-authoritative \
  --dhcp-range=10.10.1.100,10.10.1.110,255.255.255.0,5m \
  --dhcp-option=3,10.10.1.1 --dhcp-leasefile=/tmp/lnx-dhcp.leases
# Terminal B, chạy từ thư mục dự án; hook bên dưới cần có quyền thực thi
chmod +x labs/udhcpc-config.sh
sudo ip netns exec lnx-client busybox udhcpc -f -n -q -i c0 \
  -s "$PWD/labs/udhcpc-config.sh"
```

**Tệp: `labs/udhcpc-config.sh`**

```bash
#!/usr/bin/env sh
# Only use as udhcpc hook inside lnx-client, after stopping static-IP exercises.
set -eu
case "${1:-}" in
deconfig) ip -4 addr flush dev "$interface" ;;
bound|renew)
  prefix=$(python3 -c 'import ipaddress,sys; print(ipaddress.IPv4Network("0.0.0.0/"+sys.argv[1]).prefixlen)' "$subnet")
  ip -4 addr flush dev "$interface"
  ip addr add "$ip/$prefix" dev "$interface"
  ip link set "$interface" up
  if [ -n "${router:-}" ]; then
    first_router=${router%% *}
    ip route replace default via "$first_router" dev "$interface"
  fi
  printf 'DHCP address=%s/%s router=%s DNS=%s\n' "$ip" "$prefix" "${router:-}" "${dns:-}"
  ;;
esac
```

### IPv6: địa chỉ và neighbor discovery

IPv6 có 128 bit, viết theo nhóm hex. `fd10:1::2/64` rút gọn các nhóm 0; dấu `::` chỉ xuất hiện tối đa một lần trong địa chỉ. Link-local thường thuộc fe80::/10; dùng để liên lạc trên link và cần scope/interface khi đích không đủ phân biệt. IPv6 không dùng broadcast Ethernet để ARP: Neighbor Solicitation/Advertisement qua ICMPv6 thực hiện khám phá neighbor bằng multicast thích hợp.

Router Advertisement có thể quảng bá prefix và thông tin router. SLAAC cho phép host tự hình thành địa chỉ theo thông tin RA; DHCPv6 là cơ chế khác và không thay mọi vai trò của RA. Trong bài này dùng địa chỉ tĩnh để tách các cơ chế. Khi bật forwarding trên Linux, hành vi chấp nhận RA mặc định có thể thay đổi, nên không suy từ lab tĩnh sang cấu hình router WAN thực tế.

```bash
sudo ip -n lnx-client -6 addr add fd10:1::2/64 dev c0
sudo ip -n lnx-router -6 addr add fd10:1::1/64 dev r0
sudo ip -n lnx-router -6 addr add fd10:2::1/64 dev r1
sudo ip -n lnx-server -6 addr add fd10:2::2/64 dev s0
sudo ip -n lnx-client -6 route add default via fd10:1::1
sudo ip -n lnx-server -6 route add default via fd10:2::1
sudo ip netns exec lnx-router sysctl -w net.ipv6.conf.all.forwarding=1
sudo ip netns exec lnx-client ping -6 -c 3 fd10:2::2
sudo ip -n lnx-client -6 neigh show
```

Nếu địa chỉ còn `tentative`, đợi Duplicate Address Detection hoàn tất rồi thử lại. Không chặn toàn bộ ICMPv6: neighbor discovery và báo MTU cần các thông điệp của nó. Bộ lọc phải xét loại ICMPv6 thay vì coi tất cả như ping.

### Đọc capture và bài tập

Chạy `sudo ip netns exec lnx-server iperf3 -s` ở A và `sudo ip netns exec lnx-client iperf3 -c 10.10.2.2 -t 5` ở B. Bắt `tcp port 5201` trên router. Wireshark/tcpdump có thể hiển thị sequence tương đối thay cho số thực; SYN thường hiện seq 0, nên không so cứng với ví dụ 100.

1. Client gửi 20 byte từ seq 101, không mất byte: ACK tiếp theo mong đợi là gì?
2. DNS A thành công nhưng ứng dụng vẫn không kết nối. DNS đã xác nhận điều gì?
3. UDP connect thành công có chứng minh server đang chạy không?

### Lời giải

ACK mong đợi là 121. DNS chỉ xác nhận việc phân giải theo câu hỏi/server/cache đó, không kiểm tra route, port, TLS hay ứng dụng. UDP connect chọn peer mặc định và ảnh hưởng nhận/lọc lỗi; không có TCP-style handshake để chứng minh peer sống. Lưu một handshake, một DNS/DHCP trao đổi mẫu hoặc kết quả phân tích và một neighbor entry IPv6.


<a id="week-6"></a>

## Chương 06 — Linux bridge và VLAN

### Bridge học địa chỉ MAC ra sao?

[Ôn MAC/ARP ở chương 3](#week-3). Bridge là thiết bị lớp 2 có nhiều port. Khi frame vào, bridge học source MAC trên port đó vào **FDB**, bảng ánh xạ MAC–port. Nếu destination MAC đã biết, nó chuyển ra port thích hợp. Unknown unicast và broadcast có thể được flood tới các port được phép khác trong cùng miền chuyển tiếp; vì vậy frame đầu tiên có thể xuất hiện ở nhiều port hơn các frame sau.

FDB không phải neighbor table: neighbor ánh xạ IP next hop sang MAC, còn FDB giúp bridge chọn port từ MAC. Bridge có thể có IP cho quản trị, nhưng chuyển frame giữa port không đòi hỏi chính bridge sở hữu một IP trong subnet của endpoint. Linux bridge đồng thời là net_device và chứa các port member.

Nếu nối bridge thành vòng lặp mà không có cơ chế kiểm soát, broadcast có thể quay vòng. STP/RSTP giải quyết vòng lặp bằng lựa chọn cây và trạng thái port. Lab chỉ dùng topology hình sao để tập trung MAC learning, không tạo loop.

### VLAN: phân tách link logic trên cùng switch

VLAN ID phân biệt miền lớp 2; tag 802.1Q thường thêm 4 byte vào Ethernet frame. Access port tiếp nhận/phát frame untagged cho một VLAN được cấu hình; trunk mang nhiều VLAN bằng tag. **PVID** là VLAN gán cho frame ingress không có tag. `untagged` trong cấu hình bridge điều khiển việc bỏ tag khi egress ở VLAN đó. Đây là hai hướng xử lý khác nhau, dù access port thường cấu hình cả hai.

Hai host cùng /24 nhưng ở hai VLAN vẫn không ARP trực tiếp được. Muốn liên lạc cần một router có interface/subinterface ở các VLAN và địa chỉ/route phù hợp. Việc thêm default route không tự làm bridge chuyển broadcast giữa VLAN.

### Lab đầy đủ: từ chung VLAN tới cách ly

Script sau tạo switch namespace và ba endpoint .2/.3/.4. Các topology dùng tên riêng nên có thể tồn tại bên cạnh lab router. Chạy `sudo bash labs/topology.sh bridge setup`; đọc nhánh bridge trong script, còn nhánh dual dành cho chương 7.

**Tệp: `labs/topology.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then echo "Chạy bằng sudo trong VM lab." >&2; exit 1; fi
kind=${1:-}; action=${2:-}
case "$kind" in
  bridge) names=(lnx-sw lnx-a lnx-b lnx-c) ;;
  dual) names=(lnx-dual lnx-u1 lnx-u2) ;;
  *) echo "Usage: $0 bridge|dual setup|cleanup" >&2; exit 2 ;;
esac
exists() { ip netns list | awk '{print $1}' | grep -Fxq "$1"; }
case "$action" in
cleanup)
  for ns in "${names[@]}"; do
    if exists "$ns" && [ -n "$(ip netns pids "$ns")" ]; then
      echo "Dừng process trong $ns trước khi cleanup." >&2; exit 1
    fi
  done
  for ns in "${names[@]}"; do if exists "$ns"; then ip netns del "$ns"; fi; done
  exit 0 ;;
setup)
  for ns in "${names[@]}"; do if exists "$ns"; then echo "$ns đã tồn tại; cleanup trước." >&2; exit 1; fi; done ;;
*) echo "Action phải là setup hoặc cleanup." >&2; exit 2 ;;
esac
for ns in "${names[@]}"; do ip netns add "$ns"; ip -n "$ns" link set lo up; done
if [ "$kind" = bridge ]; then
  ip -n lnx-sw link add br0 type bridge vlan_filtering 1
  ip -n lnx-sw link set br0 up
  for pair in a:2 b:3 c:4; do
    name=${pair%%:*}; host=${pair##*:}
    ip -n "lnx-$name" link add e0 type veth peer name "p$name" netns lnx-sw
    ip -n "lnx-$name" addr add "10.20.0.$host/24" dev e0
    ip -n "lnx-$name" link set e0 up
    ip -n lnx-sw link set "p$name" master br0
    ip -n lnx-sw link set "p$name" up
    ip netns exec lnx-sw bridge vlan del dev "p$name" vid 1
    ip netns exec lnx-sw bridge vlan add dev "p$name" vid 10 pvid untagged
  done
  echo "a/b/c hiện cùng access VLAN 10. Địa chỉ .2/.3/.4."
else
  for i in 1 2; do
    ip -n lnx-dual link add "d$i" type veth peer name e0 netns "lnx-u$i"
    ip -n lnx-dual addr add "10.30.$i.2/24" dev "d$i"
    ip -n "lnx-u$i" addr add "10.30.$i.1/24" dev e0
    ip -n "lnx-u$i" addr add 203.0.113.9/32 dev lo
    ip -n lnx-dual link set "d$i" up
    ip -n "lnx-u$i" link set e0 up
    ip -n lnx-dual route add "10.30.$i.0/24" dev "d$i" table "$((100+i))"
    ip -n lnx-dual route add default via "10.30.$i.1" table "$((100+i))"
    ip -n lnx-dual rule add priority "$((100+i))" from "10.30.$i.2/32" table "$((100+i))"
  done
  # Strict reverse-path filtering would conflict with this deliberately asymmetric lab.
  ip netns exec lnx-dual sysctl -qw net.ipv4.conf.all.rp_filter=0
  ip netns exec lnx-dual sysctl -qw net.ipv4.conf.d1.rp_filter=0
  ip netns exec lnx-dual sysctl -qw net.ipv4.conf.d2.rp_filter=0
  echo "203.0.113.9 là endpoint mô phỏng riêng ở mỗi uplink, không phải Internet."
fi
```

```bash
sudo ip netns exec lnx-a ping -c 2 10.20.0.3
sudo ip netns exec lnx-a ping -c 2 10.20.0.4
sudo ip netns exec lnx-sw bridge fdb show br br0
sudo ip netns exec lnx-sw bridge vlan show
# Chuyển port pc của endpoint c sang access VLAN 20
sudo ip netns exec lnx-sw bridge vlan del dev pc vid 10
sudo ip netns exec lnx-sw bridge vlan add dev pc vid 20 pvid untagged
sudo ip netns exec lnx-a ping -c 2 10.20.0.4
sudo ip netns exec lnx-a ping -c 2 10.20.0.3
```

Ban đầu cả ba endpoint giao tiếp. Sau thay đổi, a→c thất bại, a→b vẫn chạy. Bridge không cần địa chỉ 10.20.0.x. Bắt `tcpdump -ni pa -e arp` và `-i pc` trong switch bằng hai terminal để quan sát broadcast có đi qua VLAN boundary hay không.

Ví dụ membership mong đợi là pa/pb VLAN 10 PVID Egress Untagged; pc VLAN 20 PVID Egress Untagged. Các entry FDB `self`, `permanent` hoặc multicast không phải đều là MAC host học động; tìm MAC của e0 bằng `ip -n lnx-a link show e0` để đối chiếu chính xác.

### Trường hợp lỗi thường gặp

Nếu bỏ VLAN 10 nhưng quên thêm PVID 20, frame untagged từ c không có membership phù hợp. Nếu chỉ thêm VID mà quên `untagged`, endpoint không có VLAN subinterface có thể nhận frame tagged không xử lý như mong muốn. Kiểm tra cả ingress classification lẫn egress tagging trước khi đổi địa chỉ IP.

Chạy `sudo bash labs/topology.sh bridge cleanup` sau khi dừng capture. Tạo lại topology nếu muốn lặp từ đầu, tránh lưu neighbor cache/FDB rồi kết luận một thay đổi không có tác động.

### Bài tập

1. Bridge chưa biết MAC đích nhưng biết source sẽ làm gì?
2. Vì sao neighbor entry còn tồn tại không bảo đảm a→c tiếp tục chạy sau tách VLAN?
3. Một port access cần cấu hình vai trò PVID và untagged như thế nào?

### Lời giải

Bridge học source MAC rồi flood unknown unicast theo chính sách và VLAN membership. Neighbor cache có thể giữ MAC c nhưng bridge vẫn áp VLAN filtering; biết MAC không vượt qua ranh giới VLAN. Với access VLAN 20, frame ingress untagged được gán VID 20 bằng PVID, còn egress VLAN 20 được bỏ tag bằng untagged. Lưu bảng FDB, membership trước/sau và capture để giải thích hai hướng.


<a id="week-7"></a>

## Chương 07 — Policy routing và cấu hình bền vững

### Rule chọn bảng, bảng chọn route

Ở [chương 4](#week-4), ta tra một bảng. Khi thiết bị có hai uplink, Linux dùng **routing policy database** để xét rule theo priority tăng dần; số nhỏ được xét trước. Rule có thể match source prefix, fwmark hoặc thuộc tính khác. Một rule lookup table không tìm được route thường cho phép tiếp tục xét rule sau; một route blackhole/unreachable là kết quả đặc biệt, không đơn thuần “thiếu route”.

Ví dụ `from 10.30.1.2 table 101` đưa traffic có source đó vào bảng 101. Source phải đã được chọn hoặc được ứng dụng bind; chỉ thêm source rule không phải luôn đủ để định tuyến mọi socket chưa có source theo ý muốn. Dùng `ip route get DEST from SOURCE` để hỏi đúng trường hợp, rồi capture để xác nhận traffic thật.

Các rule local/main/default thường có sẵn. Không xóa bảng local trong bài lab. Prefix và metric được áp trong bảng đang xét, không so tất cả route ở mọi bảng như một danh sách phẳng.

### Lab hai uplink có thể chạy độc lập

Dùng file topology.sh đã cung cấp ở chương 6. Nhánh dual tạo lnx-dual với d1/d2 và hai uplink độc lập. Mỗi uplink có cùng IP loopback 203.0.113.9 để giả lập cùng một đích dịch vụ qua hai đường. Hai endpoint đó nằm trong namespace riêng, không phải một máy thật được nối qua Internet.

```bash
sudo bash labs/topology.sh dual setup
sudo ip -n lnx-dual rule show
sudo ip -n lnx-dual route show table 101
sudo ip -n lnx-dual route show table 102
sudo ip -n lnx-dual route get 203.0.113.9 from 10.30.1.2
sudo ip -n lnx-dual route get 203.0.113.9 from 10.30.2.2
sudo ip netns exec lnx-dual ping -I 10.30.1.2 -c 2 203.0.113.9
sudo ip netns exec lnx-dual ping -I 10.30.2.2 -c 2 203.0.113.9
```

Kết quả tra cứu thứ nhất phải có gateway 10.30.1.1 và d1, thứ hai là 10.30.2.1 và d2. Các bảng chứa connected route riêng để next hop được giải quyết đúng. Đối chiếu bằng capture ở từng uplink e0. Ping không chỉ định source có thể không tới đích vì main table không có default trong mô hình này; đó là chủ ý để làm rõ việc chọn source.

**Reverse path filtering** kiểm tra source của packet nhận dựa trên route ngược. Strict mode có thể xung đột với đường bất đối xứng hoặc policy routing. Script tắt rp_filter chỉ trong namespace lnx-dual, gồm all và hai interface; không coi thao tác tắt toàn host là cách sửa chung. Trên hệ thống thật cần thiết kế route và chính sách chống giả mạo phù hợp.

### Runtime và persistent configuration

Lệnh `ip` sửa trạng thái runtime của kernel. Khi reboot hoặc dịch vụ mạng áp lại cấu hình, các thay đổi có thể mất. Một interface nên có một cơ chế quản lý rõ ràng. NetworkManager và systemd-networkd cùng quản lý một interface có thể tạo thay đổi khó giải thích.

Ví dụ dưới là file `/etc/systemd/network/20-lab.network` cho một interface VM riêng **đã thực sự có tên lab0**. Nó không áp vào namespace veth của script. Dùng khi bạn chủ động thêm một NIC lab vào VM; thay tên theo `ip -br link` và giữ đường quản trị ở NIC khác.

```ini
[Match]
Name=lab0

[Network]
Address=192.0.2.2/24
DNS=192.0.2.1

[Route]
Destination=198.51.100.0/24
Gateway=192.0.2.1
```

Address tạo IP/subnet; route chỉ gửi prefix mục tiêu qua gateway, không đổi default uplink quản trị. Sau khi systemd-networkd quản lý lab0, kiểm tra `networkctl status lab0`, `ip addr show lab0`, `ip route`, reboot rồi kiểm tra lại. Nếu VM dùng NetworkManager, thực hành persistence bằng profile của nó hoặc chuyển riêng NIC lab sau khi ghi trạng thái; không bật hai manager chỉ để file ví dụ chạy. Xóa file/profile lab và áp lại cấu hình để hoàn nguyên.

### Bài tập

1. Rule priority 100 lookup 101 không có route tới đích; rule priority 32766 lookup main có default. Kết quả thường thế nào?
2. Có route trong table 102 nhưng không rule nào dẫn tới 102. Tại sao traffic vẫn không đi đường đó?
3. Tại sao chỉ lưu `ip route` thiếu thông tin khi debug dual uplink?

### Lời giải

Lookup thiếu route thông thường tiếp tục tới rule sau và có thể dùng default main. Bảng không được chọn không tự có hiệu lực chỉ vì chứa route. Cần lưu ip rule, route của từng bảng, source/mark của flow và chiều phản hồi. Thu dọn bằng `sudo bash labs/topology.sh dual cleanup` sau khi dừng process; lab router lnx-client/router/server vẫn độc lập.


<a id="week-8"></a>

## Chương 08 — Quy trình chẩn đoán và DNS resolver

### Biến “không kết nối được” thành các câu hỏi đo được

Một kết nối có nhiều điều kiện: interface hoạt động, nguồn có địa chỉ, route chọn được next hop, neighbor giải quyết được MAC, firewall cho qua, destination có listener, ứng dụng hiểu request. Hãy kiểm tra một giả thuyết mỗi lần; việc thay đồng thời route, DNS và firewall sẽ khiến nguyên nhân không còn rõ.

`Network is unreachable` thường xuất hiện khi chưa có đường phù hợp cho thao tác. `Connection refused` thường là TCP RST hoặc lỗi tương đương từ phía có thể tới; nó khác timeout, nơi không nhận kết quả trong thời hạn. Timeout không chỉ vị trí mất gói: request có thể bị chặn hoặc reply đi sai đường. Capture hai phía giúp phân biệt.

```text
Link → IP/source → neighbor → route hai chiều → firewall → listener → protocol/app
```

### Đường phân giải tên của ứng dụng

`getaddrinfo()` thường đi qua cấu hình Name Service Switch (NSS). `/etc/nsswitch.conf` có thể yêu cầu tra `/etc/hosts`, DNS hoặc dịch vụ khác theo thứ tự. `getent ahosts NAME` gần đường NSS của ứng dụng hơn `dig`, trong khi `dig @SERVER NAME` hỏi DNS server được chỉ định. Cả hai có thể đúng nhưng cho kết quả khác do hosts, cache hay câu hỏi A/AAAA khác nhau.

`/etc/resolv.conf` thường chỉ resolver hoặc local stub, ví dụ 127.0.0.53 trên một số hệ thống dùng systemd-resolved. Loopback stub đó thuộc namespace; copy nguyên file vào namespace mới có thể trỏ tới một dịch vụ không tồn tại trong namespace đó. Đừng suy rằng 127.0.0.53 trên host có nghĩa trong lnx-client.

### Lab DNS hoàn toàn nội bộ

Dựng lab sạch. Terminal A chạy DNS server ở lnx-server với bản ghi cố định, không truy vấn upstream. Chỉ tên sensor.lab của lab được cấu hình, vì thế bài này không cần Internet.

```bash
# Terminal A
sudo ip netns exec lnx-server dnsmasq --conf-file=/dev/null --no-daemon --no-resolv --no-hosts \
  --bind-interfaces --listen-address=10.10.2.2 \
  --address=/sensor.lab/10.10.2.2 --log-queries --log-facility=-
# Terminal B
sudo ip netns exec lnx-client dig @10.10.2.2 sensor.lab A
```

Phản hồi mong đợi có một A record 10.10.2.2. `status: NOERROR` cho biết xử lý câu hỏi thành công, không chứng minh có TCP service ở địa chỉ trả về. Nếu dnsmasq không bind được, kiểm tra `ss -lunp` trong lnx-server; host DNS port 53 không tự xung đột với namespace server.

Để thử đường phân giải của ứng dụng, cấu hình file resolver dành riêng cho namespace. Chỉ chạy các lệnh tạo dưới đây nếu file chưa có; không ghi đè file cũ. `ip netns exec` sẽ bind mount file này vào nơi chương trình đọc. Các thao tác `/etc/netns/lnx-client` là cấu hình lab ở VM, khác với sửa resolver chung của host.

```bash
sudo mkdir -p /etc/netns/lnx-client
# Nếu file đã tồn tại: dừng và đọc nó, không chạy tee ghi đè.
test ! -e /etc/netns/lnx-client/resolv.conf
printf 'nameserver 10.10.2.2\noptions timeout:1 attempts:1\n' | \
  sudo tee /etc/netns/lnx-client/resolv.conf
sudo ip netns exec lnx-client getent ahostsv4 sensor.lab
```

`test` cần trả thành công trước khi bạn chạy lệnh tiếp; khi chạy thủ công, một lệnh lỗi không tự chặn lần paste sau. Sau bài, dừng dnsmasq, xóa **file do bài này tạo** bằng `sudo rm /etc/netns/lnx-client/resolv.conf` và `sudo rmdir /etc/netns/lnx-client` nếu thư mục rỗng. Cleanup namespace không tự xóa các file resolver này.

### Lab listener và ma trận bằng chứng

```bash
# Terminal A: cố ý chỉ bind loopback của server namespace
sudo ip netns exec lnx-server python3 -m http.server 8000 --bind 127.0.0.1
# Terminal B
sudo ip netns exec lnx-server ss -lnt
sudo ip netns exec lnx-client curl --connect-timeout 2 http://10.10.2.2:8000/
```

Client không tới listener loopback đó. Dừng server, chạy lại `--bind 0.0.0.0`, rồi thử lại; dùng curl qua IP để loại DNS khỏi phép thử. Sau đó thử tên sensor.lab khi DNS lab còn chạy. Capture SYN/RST và đối chiếu listener trước khi kết luận firewall.

| Quan sát | Điều đã xác nhận | Việc cần kiểm tra tiếp |
|---|---|---|
| ARP gateway trả lời | Link và neighbor gần client | Route/forwarding/phía sau |
| Server thấy SYN | Request tới interface server | Listener, local firewall, reply |
| Client nhận SYN-ACK | TCP phản hồi đã quay về | ACK, protocol và ứng dụng |
| DNS trả đúng A | Phân giải theo câu hỏi đó | Kết nối IP/port/TLS |

### Bài tập

Tạo lần lượt link down, thiếu default route server và listener loopback. Với mỗi lỗi, ghi một phép đo đủ để bác bỏ ít nhất một giả thuyết khác. Vì sao `dig` thành công chưa bảo đảm `getaddrinfo` trong namespace thành công?

### Lời giải

Link down thấy ngay trong `ip -br link`; thiếu route về được chứng minh bằng request tới server và `ip route get 10.10.1.2` tại server; loopback listener hiện 127.0.0.1 trong ss, khác 10.10.2.2. Dig có thể hỏi một server chỉ định, trong khi NSS dùng cấu hình/resolver/cache khác. Báo cáo tốt ghi rõ tên namespace, địa chỉ/port, thời điểm và nơi bắt packet.


<a id="week-9"></a>

## Chương 09 — UDP và vòng đời socket bằng C

### Từ địa chỉ tới vòng đời socket

[Ôn byte order và FD ở chương 1](#week-1). Socket API bắt đầu bằng `socket(family, type, protocol)`: `AF_INET` cho IPv4, `AF_INET6` cho IPv6; `SOCK_DGRAM` thường đi với UDP. `bind()` chọn địa chỉ/port local; nếu client chưa bind, kernel có thể chọn địa chỉ và ephemeral port lúc gửi. `sendto()` nhận destination cho từng datagram; `recvfrom/recvmsg` trả thông tin peer để server phản hồi.

Không dùng một `struct sockaddr_in` cho mọi address family. `getaddrinfo()` trả danh sách candidate có family, kiểu socket, địa chỉ và chiều dài tương ứng. Lặp candidate để tạo/bind/connect đúng loại; `sockaddr_storage` là vùng chứa đủ rộng cho địa chỉ nhận. Kiểm tra return code: getaddrinfo trả mã riêng cho `gai_strerror`, trong khi syscall thường trả -1 và đặt errno.

UDP `connect()` không handshake; nó đặt peer mặc định để dùng send/recv và kernel lọc traffic phù hợp. Điều này hữu ích cho client đang chờ một server cụ thể. Với server nhiều peer, recvmsg + sendto cho từng địa chỉ thường trực quan hơn. [Socket API trên Linux](https://man7.org/linux/man-pages/man7/socket.7.html).

### Datagram, timeout và lỗi

Một UDP datagram là một đơn vị nhận. Nếu buffer 2048 byte nhưng datagram 3000 byte, lần nhận không để “1000 byte còn lại” cho recv kế tiếp như TCP. Ví dụ sử dụng recvmsg và kiểm tra `MSG_TRUNC` để bỏ message bị cắt. Datagram rỗng hợp lệ: recv có thể trả 0 byte nhưng không mang nghĩa TCP EOF.

Timeout là một quyết định ứng dụng. Client mẫu chờ phản hồi tối đa khoảng 2 giây sau send bằng poll. Readiness chỉ nói có sự kiện cần xử lý; lỗi ICMP cũng có thể làm socket thức, nên vẫn kiểm tra recv. UDP gửi thành công không xác nhận peer sống và không xác nhận datagram đến nơi. Nếu thiết kế retry, ứng dụng phải thêm request ID và xử lý duplicate.

Header dùng chung dưới đây cung cấp resolver/bind, đồng hồ monotonic, chờ readiness và helper TCP cho hai chương tiếp theo. Trong chương này tập trung `bound_socket`, `now_ms`, `wait_io`; các helper frame được giải thích ở [chương 10](#week-10). Lưu đúng tên `net_common.h` cùng thư mục với các file C.

**Tệp: `labs/net_common.h`**

```c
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
```

### UDP echo hoàn chỉnh

Server bind địa chỉ CLI, nhận cả payload lẫn peer, bỏ datagram bị cắt và gửi lại đúng số byte. Client resolve/bind peer mặc định, gửi chuỗi CLI, chờ, rồi kiểm tra độ dài và nội dung. Dữ liệu được in bằng fwrite; không giả định recv đã thêm `\0`.

**Tệp: `labs/udp_echo.c`**

```c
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
```

```bash
# Chạy từ thư mục dự án; Makefile được cung cấp ở phần Phòng lab
make -C labs
# Terminal A
sudo ip netns exec lnx-server ./labs/udp_echo server 0.0.0.0 9000
# Terminal B
sudo ip netns exec lnx-client ./labs/udp_echo client 10.10.2.2 9000 'temp=25'
sudo ip netns exec lnx-client ./labs/udp_echo client 10.10.2.2 9000 ''
```

Kết quả lần đầu là `echo 7 bytes: temp=25`, lần hai là `echo 0 bytes:`. Server bind `0.0.0.0` nhận trên các địa chỉ IPv4 local; nếu thay `127.0.0.1`, client ở namespace khác không tới được listener. Để thử IPv6 sau chương 5, server bind `::`, client dùng `fd10:2::2`; hỗ trợ dual-stack không nên được suy đoán mà hãy kiểm tra listener và cấu hình hệ thống.

### Phân tích chương trình theo từng bước

1. `bound_socket` lấy candidate rồi thử socket/setsockopt/bind. Mỗi candidate thất bại được close để không rò FD.
2. Server khởi tạo lại msghdr cho mỗi lần nhận, vì recvmsg cập nhật chiều dài địa chỉ và flags.
3. `MSG_TRUNC` dẫn tới drop có log; không phản hồi một message bị cắt như thể nó đầy đủ.
4. Client đợi POLLIN nhưng vẫn đọc và kiểm tra lỗi. Trong UDP connected, ICMP port-unreachable có thể trở thành `ECONNREFUSED`; môi trường lọc ICMP có thể chỉ tạo timeout.
5. Mọi nhánh kết thúc client đóng FD. `SO_REUSEADDR` trong helper hỗ trợ bind phù hợp, nhưng không phải lời hứa nhiều server sẽ cùng nhận một datagram.

### Bài tập

1. Tắt server rồi chạy client. Ghi kết quả và capture ICMP nếu có.
2. Dùng Python gửi datagram 3000 byte tới server, sau đó gửi `ok`. Server có echo 2048 byte đầu của message lớn không?
3. Vì sao buffer receive 2048 không có nghĩa mạng chỉ có thể mang UDP 2048 byte?

```bash
sudo ip netns exec lnx-client python3 - <<'PY'
import socket
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
s.settimeout(1)
s.sendto(b'x'*3000,('10.10.2.2',9000))
try: print(s.recvfrom(4096))
except TimeoutError: print('Không echo datagram bị cắt')
s.sendto(b'ok',('10.10.2.2',9000))
print(s.recvfrom(4096)[0])
PY
```

### Lời giải và giới hạn

Server mẫu chủ động drop message lớn, rồi vẫn xử lý `ok`; giới hạn 2048 là policy/buffer ứng dụng. Kích thước UDP thực tế còn bị giới hạn bởi IP, MTU, fragmentation và API. Bản mẫu chưa có xác thực, retry, deduplication hay rate limit; nó là chương trình để quan sát ngữ nghĩa datagram. Những tính năng nghiệp vụ phải được thiết kế rõ nếu chuyển thành sản phẩm.


<a id="week-10"></a>

## Chương 10 — TCP framing, partial I/O và đóng kết nối

### TCP không giữ ranh giới message

Giả sử ứng dụng gửi lần lượt `HELLO` và `ABC`. TCP có thể đưa cho receiver `HE`, rồi `LLOABC`, hoặc một chuỗi 8 byte. Cả hai đúng. TCP giữ thứ tự byte, không giữ ranh giới lời gọi send; packetization và số lần recv không phải API framing. [Ngữ nghĩa TCP Linux](https://man7.org/linux/man-pages/man7/tcp.7.html).

Giao thức mẫu dùng header 4 byte unsigned độ dài theo network byte order, tiếp theo đúng số byte payload. Payload tối đa 4096 byte, có thể rỗng. Receiver phải đọc đủ header, kiểm tra length, rồi đọc đủ payload. Nếu peer đóng giữa message, đó là truncated frame, khác với đóng sạch giữa hai message.

```text
00 00 00 05 48 45 4c 4c 4f 00 00 00 03 41 42 43
└─ length 5 ─┘ H  E  L  L  O └─ length 3 ─┘ A  B  C
```

Không cast một byte pointer bất kỳ sang uint32_t pointer rồi dereference: alignment và aliasing có thể sai. Mẫu dùng memcpy lấy header vào biến uint32_t rồi ntohl. Length do peer cung cấp phải kiểm tra trước cấp phát/copy; 0xffffffff không được trở thành yêu cầu cấp phát 4 GiB.

### Partial I/O, EOF và deadline

send/recv trả số byte đã xử lý, có thể nhỏ hơn yêu cầu. Offset được tăng theo số byte thực tế. EINTR thường được retry; EAGAIN trên nonblocking socket cần chờ readiness rồi thử lại. TCP recv với độ dài yêu cầu dương trả 0 khi hết dữ liệu do peer đóng chiều gửi, không phải “tạm chưa có dữ liệu”.

Trong header `net_common.h` của [chương 9](#week-9), `read_exact` trả 1 khi đủ, 0 khi EOF trước byte đầu, -1 khi lỗi hoặc EOF sau một phần. `recv_frame` chuyển EOF sau header nhưng trước payload thành EPROTO. `write_all` gửi tới khi hết, dùng MSG_NOSIGNAL để EPIPE được xử lý bằng return value thay vì SIGPIPE làm process chết.

Deadline dùng CLOCK_MONOTONIC và được truyền xuyên vòng lặp. Nếu mỗi lần nhận thêm một byte lại cấp timeout mới, peer rất chậm có thể giữ connection vô hạn. Mẫu đặt deadline tổng cho một lần đọc frame, không reset sau mỗi byte. Helper connect giới hạn bước kết nối sau khi resolve; getaddrinfo hiện vẫn đồng bộ, nên chưa bảo đảm deadline tổng gồm DNS.

### Chương trình TCP framing hoàn chỉnh

**Tệp: `labs/framed_echo.c`**

```c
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
```

```bash
make -C labs
# Terminal A
sudo ip netns exec lnx-server ./labs/framed_echo server 0.0.0.0 9001
# Terminal B
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.2.2 9001 HELLO
```

Output client `echo 5 bytes: HELLO`. Listener chỉ dùng accept để tạo connected FD; trao đổi dữ liệu diễn ra ở FD mới. Server đang phục vụ tuần tự: một client có thể giữ nó tới deadline trước khi accept client tiếp theo. Đây là hạn chế có chủ ý để tách framing khỏi concurrency; chương 11 thay vòng xử lý.

### Lab chia/gộp dữ liệu và half-close

Đoạn Python sau cố ý gửi header từng byte, rồi nối payload còn lại và frame thứ hai. Delay chỉ giúp dễ quan sát, không bảo đảm mỗi lần send tương ứng một packet trên dây. Client tự đọc đúng độ dài response thay vì mắc lại giả định recv một lần đủ.

```python
# Lưu thành split_client.py; chạy trong lnx-client khi server mẫu đang chạy.
import socket, struct, time
s=socket.create_connection(('10.10.2.2',9001),timeout=3)
def exact(n):
    out=b''
    while len(out)<n:
        part=s.recv(n-len(out))
        if not part: raise RuntimeError('EOF giữa frame')
        out+=part
    return out
for b in struct.pack('!I',5):
    s.sendall(bytes([b])); time.sleep(.05)
s.sendall(b'HELLO'+struct.pack('!I',3)+b'ABC')
s.shutdown(socket.SHUT_WR)
for _ in range(2):
    n=struct.unpack('!I',exact(4))[0]
    print(exact(n))
s.close()
```

Bạn phải nhận HELLO và ABC. `shutdown(SHUT_WR)` gửi FIN sau dữ liệu đã xếp hàng và cho phép vẫn đọc chiều ngược. Dùng ss để quan sát các trạng thái đóng khi có thể. TIME_WAIT giữ thông tin một connection đã đóng để xử lý segment trễ và đóng tin cậy; không nên sửa sysctl chỉ vì nhìn thấy nhiều TIME_WAIT.

### Bài tập

1. Gửi header length 10 rồi chỉ gửi 3 byte và đóng. Server nên log loại lỗi gì?
2. Gửi length 4097. Vì sao phải từ chối trước khi đọc hết payload?
3. send thành công và TCP ACK tới client đã chứng minh database phía server ghi xong chưa?

### Lời giải

Đây là frame bị cắt, không phải một message 3 byte hợp lệ. Length vượt policy phải bị từ chối để giữ giới hạn bộ nhớ và tránh chờ dữ liệu vô ích. TCP ACK xác nhận byte đã được TCP phía kia tiếp nhận theo giao thức, không xác nhận nghiệp vụ database; cần application response có định nghĩa rõ. Sau một transaction có lỗi protocol, mẫu đóng connection để không tiếp tục parse một stream không còn đồng bộ.


<a id="week-11"></a>

## Chương 11 — Nonblocking I/O, poll/epoll và backpressure

### Vì sao server tuần tự bị một client giữ lại?

[Chương 10](#week-10) gọi recv_frame cho một client trước khi phục vụ client khác. Timeout hạn chế thời gian chờ nhưng không tạo concurrency. Một thread per connection là một cách mở rộng, song cần tính stack, synchronization và giới hạn tài nguyên. Event loop cho phép một thread xử lý nhiều FD mà không chờ từng FD theo kiểu blocking.

`O_NONBLOCK` làm thao tác chưa thể hoàn thành trả EAGAIN/EWOULDBLOCK; nó không làm mọi recv nhận đủ message. Với connect, EINPROGRESS nghĩa là đang tiến hành; chờ writable rồi đọc SO_ERROR mới biết kết nối thành công hay thất bại. [Socket nonblocking](https://man7.org/linux/man-pages/man7/socket.7.html).

`poll()` nhận mảng FD cùng điều kiện quan tâm và đợi tới khi có sự kiện/timeout. `epoll` duy trì interest list trong kernel và trả ready list, thuận tiện cho nhiều FD. Level-triggered tiếp tục báo khi điều kiện còn tồn tại. Edge-triggered báo theo thay đổi và đòi hỏi quản lý việc drain tới EAGAIN cùng rearm đúng; chương này chọn level-triggered để tập trung state machine. [Cơ chế epoll](https://man7.org/linux/man-pages/man7/epoll.7.html).

### State machine và backpressure có giới hạn

Mỗi connection giữ input buffer, số byte hiện có, số byte cần, output buffer, offset đã gửi và thời điểm hoạt động. Các trạng thái chính là READ_HEADER → READ_PAYLOAD → WRITE_REPLY → READ_HEADER. recv/send chỉ cập nhật offset; không dùng biến toàn cục chung cho payload các client.

Ví dụ giữ tối đa một frame reply mỗi client. Khi reply chưa gửi xong, ngừng đăng ký EPOLLIN để không tạo hàng đợi ứng dụng không giới hạn. TCP receive buffer rồi sẽ tạo backpressure tới sender. Khi output hết, bỏ EPOLLOUT và bật đọc lại. Socket thường writable nên đăng ký EPOLLOUT liên tục khi không có output dễ làm event loop thức liên miên.

Bộ nhớ của 32 slot gồm hai buffer khoảng 4100 byte/slot, xấp xỉ 262 KiB cộng metadata. Đây là giới hạn tĩnh cho ví dụ, chưa tính socket buffer kernel. Chọn 32 connection không làm kernel socket memory biến mất; phải đo RSS và socket statistics riêng.

### Server epoll hoàn chỉnh

**Tệp: `labs/epoll_echo.c`**

```c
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
```

```bash
make -C labs
# Terminal A
sudo ip netns exec lnx-server ./labs/epoll_echo 0.0.0.0 9001
# Terminal B/C: chạy đồng thời hoặc dùng các client riêng
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.2.2 9001 one
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.2.2 9001 two
```

Listener nonblocking được accept tới EAGAIN. Mỗi callback xử lý tối đa một frame của client để giới hạn công việc một lượt. Deadline idle 30 giây được kiểm tra định kỳ. RDHUP không làm bỏ ngay phần dữ liệu còn nhận được; ví dụ xử lý stream trước, phản hồi pending rồi mới thấy EOF. Trong trạng thái chờ gửi, không đăng ký RDHUP liên tục để tránh wakeup lặp chỉ vì peer đã half-close.

### Lab slow peer và giới hạn thực tế

Mở một client kết nối nhưng gửi mỗi byte header cách nhau một giây; trong lúc đó chạy client bình thường. Với server tuần tự, client bình thường có thể phải đợi; với epoll, nó được phục vụ độc lập. Sau đó cho một client gửi nhiều frame nhưng không đọc reply, trong khi client khác vẫn trao đổi. Có thể cần lượng dữ liệu lớn hơn socket buffer mới thấy backpressure; “gửi một frame rồi không đọc” chưa tạo nghẽn tức thì.

Quan sát `ss -tin` để xem queue; không suy trực tiếp input/output queue của ứng dụng từ Recv-Q/Send-Q kernel. Test tự động ở Phòng lab kiểm tra nhiều connection, partial framing và slow reader. Idle timeout chỉ giới hạn thời gian không hoạt động: peer gửi nhỏ giọt có thể giữ slot lâu, nên sản phẩm còn cần deadline tổng cho frame/transaction, quota và chính sách tải phù hợp. Event loop mẫu giữ tối đa 32 slot, chưa có worker pool, TLS hoặc quota theo địa chỉ.

### TLS: bảo mật nằm ở đâu trong luồng I/O?

TLS cung cấp mã hóa, kiểm tra toàn vẹn và xác thực peer qua certificate theo cấu hình. TCP connection thành công không bảo đảm TLS handshake hoặc hostname verification thành công. Trên embedded cần quan tâm CA trust store, đồng hồ, RAM và certificate rotation. Không tự viết thuật toán TLS.

Thử TLS trên loopback VM bằng OpenSSL. Certificate tự ký ở đây được client tin cậy **rõ ràng** qua CAfile; hostname được kiểm tra riêng. Tạo file trong thư mục bài học rồi xóa sau khi dừng server.

```bash
mkdir -p tls-lab
openssl req -x509 -newkey rsa:2048 -nodes -days 1 \
  -keyout tls-lab/key.pem -out tls-lab/cert.pem \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost'
# Terminal A
openssl s_server -accept 127.0.0.1:9443 -cert tls-lab/cert.pem \
  -key tls-lab/key.pem -www
# Terminal B
printf 'GET / HTTP/1.0\r\nHost: localhost\r\n\r\n' | \
openssl s_client -ign_eof -connect 127.0.0.1:9443 -servername localhost \
  -verify_hostname localhost -verify_return_error -CAfile tls-lab/cert.pem
```

`-ign_eof` giữ client đọc phản hồi sau khi printf đã gửi hết request; server -www sẽ đóng sau phản hồi HTTP. Đổi verify_hostname sang một tên khác để thấy lỗi xác thực. Khi tích hợp TLS vào event loop C, thư viện có thể yêu cầu WANT_READ hoặc WANT_WRITE ngay trong một thao tác logic đọc/ghi; interest list phải theo trạng thái thư viện. Phần nhập môn này cung cấp thí nghiệm TLS CLI; server C mẫu vẫn là plain TCP để bạn quan sát framing.

### Bài tập

**Bài tập:** EAGAIN có cần close socket không? Vì sao send queue cần giới hạn? Một socket writable có luôn nghĩa connect đã thành công?

### Lời giải

EAGAIN thường là chưa sẵn sàng; giữ state và chờ sự kiện thích hợp. Queue không giới hạn cho phép slow peer giữ hết RAM. Sau nonblocking connect phải đọc SO_ERROR, vì completion có thể là kết nối thất bại. Khi sửa chương trình, giữ ba invariant: offset không vượt capacity, output không được ghi đè trước khi gửi hết, và mỗi FD được close đúng một lần.


<a id="week-12"></a>

## Chương 12 — Netfilter hooks và firewall có trạng thái

### Một packet không đi qua mọi chain

[Ôn local delivery và forwarding ở chương 4](#week-4). Netfilter đặt hook ở các điểm xử lý packet. Với đường IPv4/IPv6 thông thường, traffic từ mạng vào đi qua prerouting, sau quyết định routing sẽ rẽ tới input nếu đích local, hoặc forward nếu đi xuyên router. Traffic do process local tạo đi output; packet ra ngoài qua postrouting. Đây là sơ đồ logic; bridge, tunnel, offload và các hook khác có thể làm đường cụ thể phức tạp hơn.

```text
RX → PREROUTING → route → INPUT → local socket
                       ↘ FORWARD → POSTROUTING → TX
local socket → OUTPUT → routing/output processing → POSTROUTING → TX
```

Trong nftables, table là nơi chứa chain; base chain có type/hook/priority để được gọi bởi hook. Regular chain chỉ chạy khi được jump/goto từ rule khác. Family `inet` áp cho IPv4/IPv6, `ip` riêng IPv4, `ip6` riêng IPv6. Số priority nhỏ được xét sớm hơn; không nhầm priority với thứ tự rule trong một chain. [Khái niệm nftables](https://wiki.nftables.org/wiki-nftables/index.php/Quick_reference-nftables_in_10_minutes).

### Rule, verdict và conntrack

Một rule gồm điều kiện cùng biểu thức/hành động. `counter` tăng số packet/byte, không tự accept. `drop` chặn packet; `reject` trả lỗi thích hợp khi hỗ trợ. `accept` kết thúc xử lý chain theo semantics tương ứng nhưng không bảo đảm không có hook/base chain khác chặn sau đó. Policy của base chain áp khi packet tới cuối chain chưa có verdict kết thúc phù hợp.

Conntrack theo dõi flow và chiều đi/phản hồi. NEW không đồng nghĩa luôn chỉ packet SYN đầu tiên; UDP cũng có entry NEW/ESTABLISHED theo trao đổi. ESTABLISHED cho biết flow đã được theo dõi có trao đổi phù hợp, còn RELATED là liên hệ tới flow khác, ví dụ một số ICMP error. Trạng thái conntrack không phải TCP state từ ss, dù có liên hệ.

### Lab firewall có trạng thái

Dùng lab router sạch, chưa có NAT hoặc ruleset khác. Ruleset sau chỉ kiểm soát IP transit: cho phép phản hồi flow đã thiết lập và flow mới từ r0 sang r1; chiều mới ngược bị policy drop. Địa chỉ router local không chịu forward chain này.

```bash
sudo ip netns exec lnx-router nft -f - <<'NFT'
table inet study {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related counter accept
    iifname "r0" oifname "r1" ct state new counter accept
    counter
  }
}
NFT
sudo ip netns exec lnx-client ping -c 3 10.10.2.2
sudo ip netns exec lnx-server ping -c 3 10.10.1.2
sudo ip netns exec lnx-server ping -c 2 10.10.2.1
sudo ip netns exec lnx-router nft -a list ruleset
```

Client→server thành công; server→client khởi tạo mới bị drop; server→router local vẫn có thể thành công vì input chưa bị giới hạn. Counter cuối chain cho biết traffic đã tới cuối, không phải một rule drop tường minh. Ghi lại counter trước và sau từng phép thử, vì số tích lũy có thể bao gồm traffic ngoài phép thử hiện tại.

### Đọc một flow cụ thể

TCP SYN client→server đi forward, match NEW theo r0/r1 rồi accept. SYN-ACK quay lại match ESTABLISHED. Nếu chỉ accept SYN nhưng không cho reply, handshake sẽ treo. Với IPv6 muốn dùng đầy đủ, firewall còn phải cho phép các thông điệp ICMPv6 cần thiết ở input/output/forward theo vai trò router; không sao chép một ruleset IPv4 “chặn mọi ICMP” sang IPv6.

Khi debug, trước hết `nft list ruleset` trong **đúng namespace**. Một rule đặt trên host không cùng ruleset với router namespace. Trong lab sạch, `sudo ip netns exec lnx-router nft delete table inet study` xóa riêng table bài này. Không cần flush toàn bộ host firewall.

### Bài tập

1. Đặt rule chặn TCP port 9001 trong input ở router, rồi client truy cập server. Vì sao rule không tăng counter?
2. Client ping server, sau đó server ping client bằng một flow mới. ESTABLISHED có tự cho phép mọi traffic từ server không?
3. Vì sao dùng “counter không tăng” cần kiểm tra cả vị trí rule lẫn điều kiện match?

### Lời giải

Traffic transit đi forward, không input. Conntrack áp theo flow, không cấp quyền vĩnh viễn cho một host; flow mới chiều server→client vẫn bị chính sách chặn. Counter không tăng có thể vì packet chưa tới hook, rule ở chain không được gọi, điều kiện không khớp hoặc rule trước đã kết thúc xử lý. Chứng minh bằng route, capture, chain/hook và thứ tự rule trước khi chỉnh policy.


<a id="week-13"></a>

## Chương 13 — SNAT, masquerade và conntrack

### NAT biến đổi tuple của flow

[Chương 12](#week-12) kiểm soát quyền đi qua; NAT biến đổi địa chỉ/port. Với TCP/UDP, flow có source IP/port và destination IP/port cùng protocol. **SNAT** thay nguồn; **DNAT** thay đích. Khi nhiều client chia sẻ một địa chỉ ngoài, NAT có thể đổi source port để phân biệt mapping. Đây không phải cơ chế mã hóa hay xác thực.

Trong lab này, r0 là phía client và r1 là phía ngoài mô phỏng. Client 10.10.1.2 gửi tới server 10.10.2.2. SNAT đổi nguồn thành 10.10.2.1, khiến server trả về địa chỉ router trên link trực tiếp. Conntrack ghi mapping và áp biến đổi ngược cho reply để client nhìn thấy peer như dự kiến.

```text
Trước SNAT: 10.10.1.2:40000 → 10.10.2.2:9001
Sau SNAT:  10.10.2.1:40000 → 10.10.2.2:9001  (port có thể được đổi)
Reply ở r1:10.10.2.2:9001  → 10.10.2.1:40000
Reply ở r0:10.10.2.2:9001  → 10.10.1.2:40000
```

### Tại sao rule NAT không chạy lại như filter?

Stateful NAT thường tra rule ở packet đầu để thiết lập binding. Các packet sau dùng mapping đã lưu. Vì vậy sửa một NAT rule không bảo đảm connection đang tồn tại đổi mapping ngay; counter NAT chain cũng không phải counter tất cả packet của flow. [Cơ chế NAT của nftables](https://wiki.nftables.org/wiki-nftables/index.php/Performing_Network_Address_Translation_(NAT)).

`masquerade` là dạng SNAT chọn địa chỉ của interface đầu ra, tiện khi địa chỉ ngoài thay đổi. SNAT tường minh phù hợp khi địa chỉ nguồn ngoài cố định. Cả hai vẫn cần route, forwarding và firewall cho phép. Client vẫn phải biết gửi tới gateway trước khi gateway có cơ hội NAT.

### Lab so sánh trước và sau SNAT

Dựng lại lab sạch. Terminal A/B capture trên r0 và r1 bằng `tcpdump -ni r0 -nn tcp port 9001` và tương ứng r1. Terminal C chạy epoll server, D chạy client. Thêm NAT trong namespace router, không áp lên host.

```bash
sudo ip netns exec lnx-router nft -f - <<'NFT'
table ip study_nat {
  chain postrouting {
    type nat hook postrouting priority srcnat; policy accept;
    oifname "r1" ip saddr 10.10.1.0/24 counter masquerade
  }
}
NFT
# Terminal server
sudo ip netns exec lnx-server ./labs/epoll_echo 0.0.0.0 9001
# Terminal client
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.2.2 9001 HELLO
sudo ip netns exec lnx-router conntrack -L -p tcp
sudo ip netns exec lnx-router nft list table ip study_nat
```

Conntrack output có tuple original và reply. Dạng minh họa có `src=10.10.1.2 dst=10.10.2.2 sport=40000 dport=9001` và `src=10.10.2.2 dst=10.10.2.1 sport=9001 dport=40000`. Port thật do kernel chọn; flag/status có thể khác theo thời điểm. Hai tuple không phải hai connection độc lập.

### Bằng chứng NAT khác route chiều về

Trước NAT, server cần route tới mạng 10.10.1.0/24, thường qua default 10.10.2.1. Với SNAT đúng, server thấy nguồn cùng subnet là 10.10.2.1 nên reply được ngay cả khi không có default route. Thử xóa default route **chỉ trong server namespace** rồi chạy một connection mới:

```bash
sudo ip -n lnx-server route del default
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.2.2 9001 after-nat
```

Flow vẫn chạy nếu các điều kiện khác đúng. Kết luận là NAT đã thay yêu cầu route mà server nhìn thấy trong mô hình này; không kết luận NAT làm Internet “tự hoạt động”. Nếu xóa NAT table nhưng dùng flow cũ, mapping có thể còn; dùng connection mới, xem conntrack hoặc dựng lab mới để tách thí nghiệm.

### Bài tập

1. Tăng lượng dữ liệu trên cùng TCP flow. Vì sao byte counter NAT có thể không tăng tương ứng?
2. Đổi oifname thành r0. Route vẫn đúng nhưng SNAT có tác dụng ở chiều mong muốn không?
3. Có hai client dùng cùng source port tới cùng server. NAT phải giữ điều kiện gì ở phía ngoài?

### Lời giải

Rule NAT thiết lập binding cho flow, không xử lý rule lookup mọi packet như filter chain. Traffic client→server ra r1 nên điều kiện r0 không match; capture sẽ còn nguồn 10.10.1.2. Mapping phía ngoài phải phân biệt được reply, có thể đổi source port khi tuple xung đột. Lưu cả original/reply tuple, hai capture và một câu giải thích đường về. Cleanup/setup khôi phục default route và bỏ conntrack namespace cũ.


<a id="week-14"></a>

## Chương 14 — DNAT, port forwarding và truy vết rule

### Port forwarding là một chuỗi điều kiện

DNAT đổi địa chỉ/port destination để dịch vụ nội bộ được truy cập qua địa chỉ ngoài. Trong lab, client kết nối 10.10.1.1:15201 nhưng dịch vụ thật ở 10.10.2.2:9001. Destination được đổi ở prerouting trước quyết định forwarding; phản hồi qua conntrack được đổi source ngược để client vẫn thấy peer 10.10.1.1:15201.

Để chạy được cần đồng thời: packet tới router, rule DNAT match, route tới server tồn tại, forward policy cho phép, server có listener và reply quay lại router có mapping. Một rule counter tăng chỉ xác nhận một bước. NAT không khởi động ứng dụng và không sửa một route chiều về không đi qua NAT box.

### Ruleset đầy đủ cho bài này

Dựng lab sạch và chạy server như chương 13. File sau vừa DNAT vừa kiểm soát forward: cho phép luồng TCP tới dịch vụ 9001 và reply established/related. Nó còn cho phép DNS TCP/UDP 53 tới server để dự án chương 24 dùng DNS nội bộ. Sau DNAT, forward chain nhìn destination **đã đổi**, nên rule dịch vụ match 10.10.2.2:9001, không phải port ngoài 15201.

**Tệp: `labs/gateway.nft`**

```nft
# Apply only inside lnx-router on a fresh lab.
table inet study_gateway {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related counter accept
    iifname "r0" oifname "r1" ip daddr 10.10.2.2 tcp dport { 53, 9001 } counter accept
    # DNS server in chapter 8; both UDP and TCP queries cross the gateway.
    iifname "r0" oifname "r1" ip daddr 10.10.2.2 udp dport 53 counter accept
    iifname "r0" oifname "r1" ip protocol icmp counter accept
    # IPv6 path for the static lab; allow the telemetry TCP flow and ICMPv6.
    iifname "r0" oifname "r1" ip6 daddr fd10:2::2 tcp dport 9001 counter accept
    meta l4proto ipv6-icmp counter accept
    counter
  }
  chain prerouting {
    type nat hook prerouting priority dstnat; policy accept;
    iifname "r0" ip daddr 10.10.1.1 tcp dport 15201 counter dnat ip to 10.10.2.2:9001
  }
  chain postrouting {
    type nat hook postrouting priority srcnat; policy accept;
    oifname "r1" ip saddr 10.10.1.0/24 counter masquerade
  }
}
```

```bash
sudo ip netns exec lnx-router nft -c -f labs/gateway.nft
sudo ip netns exec lnx-router nft -f labs/gateway.nft
# Terminal server: ./labs/epoll_echo trong lnx-server
sudo ip netns exec lnx-client ./labs/framed_echo client 10.10.1.1 15201 forwarded
sudo ip netns exec lnx-router conntrack -L -p tcp
```

`-c` kiểm tra tính hợp lệ của ruleset mà chưa áp thay đổi; vẫn cần quyền và kernel hỗ trợ. File tạo table mới nên chạy từ baseline sạch; nếu table study_gateway đã có, xóa riêng table đó trước hoặc cleanup/setup. Ruleset cũng có SNAT cho client→server và cho phép ICMP lab để dùng ở dự án; đọc từng rule để nhận ra phần nào phục vụ DNAT, phần nào là chức năng khác.

### Trace rule bằng nftrace

Capture cho biết packet xuất hiện ở interface, còn nft trace cho biết nó đi qua rule/verdict nào khi tracing được bật. Trong một terminal chạy monitor, terminal khác tạo một flow mới. Bật nftrace sớm ở prerouting chỉ cho traffic port ngoài cần kiểm tra, tránh log mọi packet.

```bash
sudo ip netns exec lnx-router nft -f - <<'NFT'
table inet study_trace {
  chain pre {
    type filter hook prerouting priority -301; policy accept;
    iifname "r0" tcp dport 15201 meta nftrace set 1
  }
}
NFT
# Terminal A
sudo ip netns exec lnx-router nft monitor trace
# Terminal B: tạo kết nối mới như phía trên
# Dừng monitor bằng Ctrl+C rồi xóa riêng table trace:
sudo ip netns exec lnx-router nft delete table inet study_trace
```

Trace của flow sẽ thể hiện đổi destination và verdict các chain được đi qua. Packet tạo ngay trên router có thể đi output chứ không đi prerouting; vì thế chạy client trên router để “test cùng địa chỉ” chưa chắc tái hiện cùng đường của client ngoài.

### Hai lỗi có triệu chứng gần nhau

**Không có listener:** server nhận SYN ở 9001 rồi có thể gửi RST; client thấy refused. Kiểm tra ss ở server và capture RST. **Forward bị drop:** router thấy SYN ở r0 nhưng server không thấy SYN; counter/trace cho biết chain chặn. Nếu forward cho qua mà server không có route về, server vẫn thấy SYN nhưng SYN-ACK không quay về đúng chỗ. Ba trường hợp đều có thể được người dùng mô tả là “port forward hỏng”, nhưng cần cách sửa khác nhau.

### Bài tập

1. Tắt server, kết nối lại rồi mở server và thử lần nữa. Ghi khác biệt SYN/RST/SYN-ACK.
2. Đổi forward rule sang port 15201 ở destination server. Vì sao kết nối qua DNAT bị chặn?
3. Vì sao phải ghi cả vị trí capture và hook khi phân tích địa chỉ?

### Lời giải

Ở forward, destination port đã là 9001 nên 15201 không match. Địa chỉ trước DNAT, sau DNAT và sau reverse NAT khác nhau; thiếu vị trí quan sát sẽ khiến cùng flow trông như các flow không liên quan. Khi hoàn thành, bạn phải kể lại được tuple nhìn thấy ở client, r0, r1 và server, không chỉ chụp một dòng ruleset.


<a id="week-15"></a>

## Chương 15 — Đường TX: socket tới driver

### Lần theo một lần gửi UDP

Ta đã biết socket và route; giờ nối chúng thành đường TX. Từ user buffer, sendto đi qua socket layer để tới UDP. UDP xác định địa chỉ/port, thêm thông tin transport và checksum thích hợp. IP chọn route, địa chỉ nguồn và xử lý đầu ra. Neighbor subsystem giải quyết next hop lớp liên kết. Packet tới queue/interface rồi driver hoặc thiết bị ảo thực hiện truyền.

```text
User buffer
  → socket FD → socket/protocol state
  → UDP header + IP processing/route
  → netfilter output/postrouting theo đường cụ thể
  → neighbor + Ethernet header
  → qdisc / device transmit
  → driver → NIC hoặc veth peer
```

Đây là sơ đồ trách nhiệm, không phải một call graph bất biến: encapsulation, offload, route cache, protocol và kernel version có thể thay đổi thứ tự/chi tiết. Với veth không có một PHY thật ở cuối. Trong một lần gửi lỗi route, đường xử lý có thể kết thúc trước khi tạo Ethernet frame.

### Socket, sock, skb và net_device là những đối tượng khác nhau

FD là tay cầm userspace. Socket layer liên hệ với protocol state, thường được biểu diễn qua các cấu trúc như struct socket/struct sock. Một socket tồn tại qua nhiều packet. `sk_buff` là metadata phục vụ quản lý packet/buffer trong stack, không phải chính socket. `net_device` biểu diễn interface; một interface có nhiều socket sử dụng và nhiều skb đi qua.

Một skb tham chiếu vùng dữ liệu và metadata như device, protocol, checksum/offload state. Headroom dành chỗ thêm header ở đầu; tailroom là chỗ còn ở cuối vùng tuyến tính. Payload có thể gồm page fragments, nên không được mặc định toàn bộ packet liên tục từ một con trỏ. Clone có thể chia sẻ dữ liệu; thay đổi một buffer đang shared cần tuân thủ cơ chế ownership/copy-on-write. [Hình học skb](https://docs.kernel.org/networking/skbuff.html).

```text
metadata skb ───► [ headroom | header + linear data | tailroom ]
             └─► [ page fragment 0 ] [ page fragment 1 ] ...
```

Ví dụ tự viết để hiểu headroom: có mảng 128 byte, data bắt đầu ở offset 32, payload dài 10. Thêm header 8 byte bằng cách giảm data xuống 24 và tăng length lên 18; không cần dịch toàn bộ payload nếu còn headroom. Đây chỉ là phép minh họa, không phải API thay thế skb_push trong kernel.

### Route và neighbor xử lý hai điều kiện độc lập

Route có thể hợp lệ nhưng ARP chưa hoàn tất. Stack có thể tạm giữ packet chờ neighbor trong giới hạn, hoặc báo lỗi theo trạng thái. Ngược lại, neighbor có MAC gateway nhưng không có route tới đích thì biết MAC cũng không giúp chọn đường. Cần quan sát route get và neighbor state cùng nhau.

Queue thuộc nhiều tầng: send buffer socket, qdisc, driver ring và phần cứng. Độ trễ queue không chỉ có ở TCP. Với tải thấp một packet đi rất nhanh; với backlog, cùng đường logic có thể chờ ở nhiều điểm. `send()` hoàn tất chỉ cho biết dữ liệu được API chấp nhận theo ngữ nghĩa lúc đó, chưa bảo đảm frame ra dây hay peer xử lý.

### Lab TX không cần tải source kernel

Chạy UDP server chương 9. Terminal A capture c0, terminal B quan sát syscall; cả hai có thể dùng root trong VM. Gửi một message rồi chụp counter trước/sau. Counter của interface thường tính cả traffic khác như ARP, nên không đòi delta đúng một packet duy nhất.

```bash
sudo ip -n lnx-client -s link show c0
sudo ip netns exec lnx-client strace -e trace=network \
  ./labs/udp_echo client 10.10.2.2 9000 HELLO
sudo ip -n lnx-client route get 10.10.2.2
sudo ip -n lnx-client neigh show dev c0
sudo ip netns exec lnx-client tc -s qdisc show dev c0
sudo ip -n lnx-client -s link show c0
```

Sau đó xóa default route client, thử lại rồi khôi phục bằng setup mới. Bạn phải giải thích được “không thấy UDP ở c0” từ kết quả route và syscall, thay vì kết luận tcpdump bị lỗi. Để đọc source tùy chọn sau khi đã hiểu, tìm các điểm tên `udp_sendmsg`, `ip_local_out`, `dev_queue_xmit` trong source đúng kernel; tên và call chain cần đối chiếu phiên bản, không phải bài đọc bắt buộc để hiểu chương.

### Bài tập

**Bài tập:** một skb có linear length 100 byte nhưng total length 1500 byte. Có thể copy 1500 byte từ vị trí data như một vùng liên tục không? Một route đúng nhưng neighbor FAILED hướng bạn kiểm tra gì?

### Lời giải

không; cần API xử lý dữ liệu nonlinear thích hợp để truy cập phần fragment. Neighbor FAILED hướng tới next hop/link/ARP/ND, không tự chứng minh bảng route sai. Lưu sơ đồ TX và gắn từng phép quan sát vào tầng tương ứng: strace ở socket API, route get ở routing, neighbor ở lớp liên kết, tc ở qdisc, capture ở điểm quan sát packet.


<a id="week-16"></a>

## Chương 16 — Đường RX, NAPI và softirq

### Từ NIC tới receive queue của ứng dụng

Đường RX bắt đầu ở thiết bị: với NIC dùng DMA, phần cứng ghi dữ liệu vào buffer mà driver đã chuẩn bị rồi báo sự kiện. Driver xử lý completion, tạo/chuyển skb lên stack; IP quyết định local/forward, transport tìm socket và đưa dữ liệu vào receive queue. Ứng dụng đang chờ có thể được đánh thức để recv. Veth đi vào stack theo đường ảo, không có DMA RX vật lý.

```text
NIC RX ring → driver/NAPI → skb → Ethernet/IP → local UDP/TCP lookup
                                           ↘ forwarding → TX
local socket receive queue → wakeup → process recv()
```

Socket lookup không chỉ nhìn destination port. Address family, local address, peer tuple, namespace và các chính sách liên quan cũng tham gia. Hai server cùng port ở hai namespace không nhận nhầm packet chỉ vì số port giống nhau.

### Interrupt, softirq và NAPI

Hardware interrupt báo sự kiện cần xử lý. Làm mọi công việc của mỗi packet trong hard interrupt dễ gây overhead và kéo dài thời gian ngắt. NAPI cho phép driver schedule một poll để xử lý theo batch; thường chạy trong softirq context, nhưng có threaded/busy-poll variants. Budget giới hạn số packet RX xử lý trong một lượt; TX completion có quy tắc riêng. [NAPI và context](https://docs.kernel.org/networking/napi.html).

Ba context cần phân biệt: process context có thread đang thực hiện syscall; hard IRQ context phản ứng ngắt phần cứng; softirq xử lý công việc kernel theo cơ chế deferred. Kernel networking code không được tùy tiện sleep tại nơi yêu cầu non-sleeping context. Khi viết driver, phải biết context của callback trước khi dùng lock hoặc allocation flag.

Ví dụ tự mô phỏng: ring có 150 packet, poll budget 64. Các lượt RX có thể xử lý 64, 64 và 22, nhường cơ hội cho công việc khác giữa các lượt theo scheduler/NAPI mechanism. Nếu mỗi packet mất 2 microsecond thì riêng 64 packet cần khoảng 128 microsecond, chưa tính overhead. Batching giảm số lần đánh thức nhưng có thể tạo tradeoff latency; số liệu này chỉ minh họa phép tính.

### Drop có thể xảy ra trước hoặc sau interface

Ring thiếu buffer có thể drop tại NIC/driver. Backlog/stack có thể drop ở kernel. Socket receive buffer đầy có thể làm UDP drop sau khi interface đã đếm nhận. TCP còn có flow control để bên gửi giảm lượng outstanding, nhưng điều đó không loại bỏ mọi drop hay lỗi.

Vì thế “RX packets tăng” không chứng minh ứng dụng đã recv. Dùng counter theo tầng: ethtool -S cho driver/NIC khi hỗ trợ, ip -s link cho interface, `/proc/net/snmp` hoặc nstat cho protocol, ss cho socket và log ứng dụng cho dữ liệu đã xử lý. Counter là tích lũy và có phạm vi; đọc `/proc/net/...` từ namespace đúng khi nó là thống kê per-netns.

### Lab quan sát RX và UDP không đọc

```bash
# Counter CPU trên VM/board (không phải counter riêng của namespace)
cat /proc/softirqs
cat /proc/interrupts
# Counter mạng trong server namespace
sudo ip netns exec lnx-server nstat -az
sudo ip -n lnx-server -s link show s0
sudo ip netns exec lnx-server ss -uanm
```

Để tạo một receiver không đọc, terminal A chạy đoạn sau; terminal B gửi burst rồi đọc counter. Port 9010 dành riêng bài này.

```bash
# Terminal A
sudo ip netns exec lnx-server python3 - <<'PY'
import socket, time
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,8192)
s.bind(('0.0.0.0',9010))
print('Đã bind nhưng không recv trong 20 giây',flush=True)
time.sleep(20)
PY
# Terminal B, sau khi thấy thông báo bind
sudo ip netns exec lnx-client python3 - <<'PY'
import socket
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
for _ in range(10000): s.sendto(b'x'*512,('10.10.2.2',9010))
PY
sudo ip netns exec lnx-server nstat -az | rg 'Udp|IpIn'
```

UdpRcvbufErrors có thể tăng nếu socket queue đầy; kết quả phụ thuộc môi trường nên ghi delta thực. Softirq/IRQ host có traffic khác và batching nên không suy số packet bằng số interrupt. Không thấy hardware IRQ riêng khi thử veth là bình thường.

### Bài tập

**Bài tập:** Interface nhận tăng, UDP app không nhận và UdpRcvbufErrors tăng. Ưu tiên sửa cáp hay xem tốc độ đọc/buffer? NAPI budget 64 có nghĩa một interrupt luôn ứng với 64 packet không?

### Lời giải

xem ứng dụng không đọc kịp, receive queue và mức tải trước; chưa có bằng chứng lỗi cáp. Budget là giới hạn RX mỗi lần poll, không phải quan hệ cố định interrupt/packet. Lưu số liệu trước/sau và chỉ ra counter nào thuộc host CPU, counter nào thuộc mạng namespace.


<a id="week-17"></a>

## Chương 17 — qdisc, Netlink và các cấu trúc trung tâm

### Nối các cấu trúc thành một hệ thống

Socket giữ trạng thái giao tiếp, skb mang metadata/references cho packet, net_device biểu diễn interface, route chọn đường, neighbor giải quyết next-hop link và qdisc điều tiết truyền. Các đối tượng này liên hệ nhưng không có quan hệ một-một. Một skb có thể được clone; một net_device có nhiều queue; một socket có nhiều packet outstanding.

**Data path** xử lý traffic thật. **Control path** thay đổi cấu hình mà data path sử dụng, như thêm route hoặc bật interface. Lệnh ip gửi yêu cầu cấu hình qua Netlink; TCP payload của ứng dụng không được chương trình ip chuyển giúp mỗi lần send. Phân biệt hai đường giải thích vì sao ip có thể chạy xong rồi traffic tiếp tục mà không cần process ip sống.

### qdisc và nơi packet chờ

Queueing discipline, viết tắt qdisc, là cơ chế xếp hàng/lập lịch ở đường truyền interface. FIFO đơn giản xử lý theo thứ tự vào, còn các qdisc khác có shaping hoặc ưu tiên/fairness. `noqueue` trên một interface ảo không có nghĩa toàn bộ hệ thống không có buffer: socket, peer device và stack vẫn có queue ở các tầng khác.

```bash
sudo ip netns exec lnx-client tc -s qdisc show dev c0
sudo ip netns exec lnx-router tc -s qdisc show dev r1
```

Backlog biểu thị phần đang chờ ở qdisc được quan sát; drop/overlimit/requeue là những đại lượng khác nhau theo discipline. Chương 22–23 sẽ gắn netem/TBF để thấy delay/shaping; ở đây cần xác định đúng queue thay vì coi Send-Q của ss là queue của NIC.

### Netlink hoạt động ở mức message thế nào?

Netlink dùng socket family AF_NETLINK; NETLINK_ROUTE phục vụ nhiều đối tượng route/link/address. Message có header chứa length, type, flags, sequence và port ID; phần body gồm cấu trúc và attribute theo kiểu type-length-value. Độ dài và alignment phải được kiểm tra trước khi đọc, như khi parse frame C ở chương 10.

Dump một danh sách interface có thể gồm nhiều message và kết thúc bằng NLMSG_DONE. Sequence giúp ghép reply với request; NLMSG_ERROR có mã lỗi hoặc ACK 0. Đừng giả định một recv chứa đúng một message hoặc một dump kết thúc sau một recv. Cùng nguyên tắc “độ dài và ranh giới giao thức” xuất hiện lại dù đây là control plane.

### Chương trình Netlink chỉ đọc, chạy được ngay

**Tệp: `labs/netlink_links.py`**

```python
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
```

```bash
python3 labs/netlink_links.py
sudo ip netns exec lnx-client python3 labs/netlink_links.py
```

Lần đầu thấy interface của namespace hiện tại; lần hai thấy lo/c0 của client. Chương trình gửi RTM_GETLINK với REQUEST|DUMP, parse RTM_NEWLINK, đọc IFLA_IFNAME và in flags. Byte order `=` ở struct là native standard size cho giao diện local kernel này; đừng thay bằng network big-endian của TCP length header. Đây là hai giao thức khác nhau có quy ước khác nhau.

Ví dụ `flags=0x10043` là bitmask, không phải trạng thái một số duy nhất; chỉ phân tích những bit cần như IFF_UP=0x1, IFF_LOOPBACK=0x8, IFF_RUNNING=0x40 theo interface. Đừng đòi mọi kernel/interface có cùng flags mẫu. Trong Python, `attr_type & 0x3fff` bỏ flag attribute để lấy type cơ bản.

### Quan sát sự kiện thay đổi

```bash
# Terminal A
sudo ip netns exec lnx-client ip monitor link address route
# Terminal B
sudo ip -n lnx-client link set c0 down
sudo ip -n lnx-client link set c0 up
strace -e trace=network ip -br address
```

Monitor là dạng subscribe notification thay vì chỉ request/reply. Sự kiện của namespace khác không tự xuất hiện ở monitor client. Strace cho thấy socket Netlink của ip và message gửi/nhận; nội dung struct có thể được decoder của strace trình bày khác theo version.

### Bài tập

**Bài tập:** tại sao cần vòng lặp bên trong một recv và vòng lặp bên ngoài cho dump? Nếu interface có noqueue, payload có thể vẫn bị chậm ở đâu?

### Lời giải

một buffer recv có thể chứa nhiều message và dump có thể trải nhiều buffer; cả hai chiều đều phải parse length/terminator. Chậm có thể ở ứng dụng, socket buffer, peer stack, driver/hardware ở một interface khác hoặc đường truyền. Viết sơ đồ rồi gắn mỗi counter vào đúng đối tượng để tránh nhầm tầng.


<a id="week-18"></a>

## Chương 18 — Tracing một đường đi packet cụ thể

### Trace trả lời câu hỏi gì?

Packet capture cho biết dữ liệu tại một điểm quan sát; tracing kernel cho biết sự kiện xử lý bên trong. Khi client không nhận reply, capture hai phía router giúp xem packet có đi qua; trace có thể giúp biết packet đã tới device queue hoặc receive path chưa. Một công cụ không thay mọi bằng chứng của công cụ kia.

Tracepoint là điểm sự kiện kernel có tên và các field. Function tracer quan sát lời gọi hàm, phụ thuộc khả năng trace, compiler và version. Kprobe/eBPF có thể mở rộng quan sát nhưng không cần dùng ngay. Chọn một câu hỏi nhỏ trước: “Trong ba ping này, có thấy queue/receive event liên quan interface lab không?”.

### Timestamp, context và giới hạn diễn giải

Trace thường có task/PID, CPU, timestamp, event và field như device name/length. Task hiển thị có thể là process đang gọi send, softirq hoặc ksoftirqd; không suy mọi event mang tên process có nghĩa toàn bộ RX chạy ở userspace. IRQ/softirq flags và stack/call context cần được đọc theo format của kernel đó.

Số skb pointer nếu event có cung cấp chỉ là dấu vết trong thời gian ngắn; bộ nhớ có thể được tái sử dụng. GRO/GSO, clone và nhiều tầng device khiến không thể mặc định một trace event tương ứng một frame trên dây. Khi so timestamp giữa hai máy, cần đồng bộ clock và hiểu độ chính xác; trên cùng host vẫn phải biết clock mà từng công cụ dùng.

### Lab bằng tracefs instance riêng

Script tạo instance lnx-study để không xóa buffer của tracing session khác. Nó bật hai event ngắn trong lúc ping, dừng rồi lưu report và xóa instance. Instance không cô lập network namespace: report vẫn có thể chứa traffic khác của host, nên lọc device name và đối chiếu thời gian.

**Tệp: `labs/trace.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then echo "Chạy bằng sudo trong VM lab." >&2; exit 1; fi
base=/sys/kernel/tracing
inst=$base/instances/lnx-study
out=${1:-trace-report.txt}
if ! mountpoint -q "$base"; then
  echo "Tracefs chưa mount. Trong VM: sudo mount -t tracefs tracefs /sys/kernel/tracing" >&2
  exit 1
fi
if [ -e "$inst" ]; then echo "Instance lnx-study đã tồn tại; không ghi đè." >&2; exit 1; fi
mkdir "$inst"
cleanup() { echo 0 > "$inst/tracing_on" 2>/dev/null || true; rmdir "$inst" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
echo 0 > "$inst/tracing_on"
echo > "$inst/trace"
for event in net_dev_queue netif_receive_skb; do
  if [ ! -e "$inst/events/net/$event/enable" ]; then echo "Kernel thiếu event $event." >&2; exit 1; fi
  echo 1 > "$inst/events/net/$event/enable"
done
echo 1 > "$inst/tracing_on"
ip netns exec lnx-client ping -c 3 10.10.2.2
echo 0 > "$inst/tracing_on"
cat "$inst/trace" > "$out"
echo "Đã lưu $out; trace gồm cả traffic host trong thời gian ngắn này."
```

```bash
# Dựng topology chung trước. Chạy trong VM riêng có tracefs support.
sudo bash labs/trace.sh trace-report.txt
rg 'c0|r0|r1|s0' trace-report.txt
```

Nếu script báo tracefs chưa mount, lệnh mount được in ngay trong lỗi. Nếu kernel thiếu event hoặc không bật tracing config, bài phân tích mẫu bên dưới vẫn học được nhưng chưa đánh dấu đã thực hành tracing. Các event/hàm không có sẵn không phải bằng chứng packet không chạy.

### Phân tích một report minh họa

Ví dụ sau được giản lược để tập trung ý nghĩa, không phải output đo trên máy của bạn:

```text
time=1.000100 event=net_dev_queue       name=c0 len=98
time=1.000140 event=netif_receive_skb   name=r0 len=98
time=1.000210 event=net_dev_queue       name=r1 len=98
time=1.000250 event=netif_receive_skb   name=s0 len=98
```

Ta có giả thuyết request được xếp hàng c0, nhận r0, chuyển tiếp ra r1 rồi nhận s0. Chênh 40 microsecond giữa hai dòng không tự là “latency network” đầy đủ vì semantics event, overhead, scheduling và packet identity chưa được xác nhận. Kết hợp capture ICMP identifier/sequence và hướng để củng cố ghép cặp. Packet length còn tùy header đang được tính ở mỗi điểm; không cố ép mọi event phải cùng len.

### Khi không thấy sự kiện mong đợi

Kiểm tra lần lượt: event tồn tại chưa; instance có bật event không; tracing_on có bật khi traffic chạy không; ping có thực sự thành công/được tạo không; filter có loại interface cần tìm không; đường cụ thể có đi event đó không; buffer có bị overwrite/drop record không. Dùng thời gian ghi ngắn và một flow sẽ dễ giải thích hơn một bản trace khổng lồ.

Nếu cần function trace sau này, source đúng version giúp chọn tên hàm; inline và tối ưu compiler có thể làm hàm không xuất hiện. Chương này đã cung cấp mô hình đọc trace mà không yêu cầu tải toàn bộ kernel để hiểu.

### Bài tập

**Bài tập:** report thấy c0/r0 nhưng không thấy r1; nêu ba giả thuyết. Vì sao device name chưa đủ nhận diện duy nhất một packet?

### Lời giải

forwarding có thể bị tắt, route/firewall có thể kết thúc packet trước TX, hoặc event/filter/trace buffer không bao phủ đường đó. Một interface mang nhiều packet và tên có thể xuất hiện ở nhiều namespace; cần protocol fields, timestamp, namespace/device context và giới hạn công cụ. Lưu một report với chú thích rõ đâu là quan sát, đâu là suy luận.


<a id="week-19"></a>

## Chương 19 — MAC, PHY, MDIO và Device Tree

### Đường dữ liệu từ SoC ra cáp

Một hệ embedded Ethernet thường có MAC controller trong SoC, PHY rời hoặc tích hợp, magnetics và đầu nối. MAC làm việc với frame, địa chỉ MAC và DMA/queue phía hệ thống. PHY xử lý tín hiệu link và thương lượng tham số với link partner. Giữa MAC và PHY có interface dữ liệu như MII/RMII/RGMII/SGMII; MDIO/MDC là đường quản lý register, không mang payload Ethernet của ứng dụng.

```text
RAM ↔ DMA/MAC ↔ RGMII ↔ PHY ↔ magnetics ↔ cable ↔ link partner
SoC MDIO controller ── MDIO/MDC ──► PHY registers
clock / reset / regulator ────────► các khối tương ứng
```

RMII giảm số tín hiệu so với MII và thường gặp ở 10/100. RGMII mang dữ liệu gigabit qua số đường ít hơn GMII bằng kỹ thuật clocking khác. SGMII là giao tiếp serial theo khả năng MAC/PHY. Chọn phy-mode theo schematic và tính năng hai đầu; ghi RGMII trong DTS không biến một dây nối RMII thành RGMII.

### Device Tree liên kết driver với phần cứng

Device Tree mô tả phần cứng để kernel biết thiết bị và tài nguyên; nó không chứa thuật toán driver. `compatible` giúp tìm driver phù hợp; `reg` mô tả địa chỉ/register theo binding; `phy-handle` trỏ PHY của MAC; `phy-mode` mô tả interface. Clock, reset và regulator cần đúng binding của controller/board.

Fragment sau là **mô hình học**, không phải DTS dùng trực tiếp cho board bất kỳ. Giả định MAC đã được SoC khai báo bằng label ethernet0, có MDIO bus, PHY địa chỉ 1 và hỗ trợ delay nội bộ cả hai hướng. Các nhãn clock/reset, pinmux và nguồn phải do board thật khai báo; không tự đoán giá trị để nạp firmware.

```dts
&ethernet0 {
    status = "okay";
    phy-mode = "rgmii-id";
    phy-handle = <&phy1>;
    mdio {
        #address-cells = <1>;
        #size-cells = <0>;
        phy1: ethernet-phy@1 {
            reg = <1>;
        };
    };
};
```

Giải thích: MAC dùng PHY tại phandle phy1; unit address @1 khớp reg=1 trên bus MDIO này; `status=okay` cho phép probe theo mô tả. Probe thành công còn phụ thuộc driver/config, clock/reset, pinmux và PHY trả lời được management bus.

### RGMII timing và vì sao link up vẫn có lỗi

Clock và data cần quan hệ timing để receiver lấy mẫu đúng. Trên RGMII, delay thích hợp có thể được tạo ở PHY, MAC hoặc PCB theo thiết kế. `rgmii` thường giả định PHY không tự thêm delay; `rgmii-id` yêu cầu delay nội bộ PHY cho cả hai hướng, còn rxid/txid chọn từng hướng. Nếu hai nơi cùng thêm hoặc không nơi nào thêm, đường dữ liệu có thể lỗi dù link negotiation vẫn thành công. [Giải thích mode/delay của PHY library](https://docs.kernel.org/networking/phy.html).

Giả sử board minh họa có PHY hỗ trợ delay nội bộ, PCB không tạo delay có chủ ý và MAC được cấu hình không thêm delay. Khi đó mode có PHY thêm delay là một phương án phù hợp với các giả định này. Nếu PCB/MAC đã thêm, phải tính lại toàn bộ chuỗi; không dùng rgmii-id như một mẹo sửa mọi board.

### Lab đọc hardware map

Nếu có board, xác định tên interface trước rồi thay eth0 bên dưới. Các lệnh chỉ đọc; phần /sys/device/driver có thể khác với interface ảo. Nếu chưa có board, dùng fragment và giả định mô hình ở trên để hoàn thành bài phân tích, đồng thời giữ mục thực hành board chưa hoàn thành.

```bash
ip -br link
ethtool -i eth0
ethtool eth0
readlink /sys/class/net/eth0/device/driver
dmesg | rg -i 'ethernet|mdio|phy|link'
```

`ethtool -i` cho driver/firmware/bus-info nếu hỗ trợ. `ethtool eth0` cho link/speed/duplex/auto-negotiation. Dmesg có thể cho PHY ID/address hoặc lỗi attach. Không thấy PHY ở MDIO gợi ý kiểm tra nguồn/reset/clock/address/pinmux trước IP route. Đã có PHY nhưng không có IP là bước cấu hình cao hơn.

### Bài tập

**Bài tập:** firmware báo không tìm thấy PHY ở địa chỉ 1; route có giúp không? Trên mô hình cả PHY và MAC cùng thêm delay, sai cấu hình có thể xuất hiện ở tầng nào? phy-handle có phải địa chỉ IPv4 của PHY không?

### Lời giải

route không sửa được management hardware discovery. Delay sai tác động đường MAC–PHY và có thể xuất hiện thành CRC/error/throughput bất thường. phy-handle là tham chiếu node Device Tree; reg ở PHY là địa chỉ bus theo mô tả, không phải IP. Sản phẩm chương là bảng MAC/PHY/interface/MDIO/clock/reset/driver và phân biệt rõ dữ liệu thật của board với giả định minh họa.


<a id="week-20"></a>

## Chương 20 — Driver Ethernet: probe, DMA và RX/TX ring

### Probe, open và stop giải quyết các giai đoạn khác nhau

**Probe** xảy ra khi driver gắn với thiết bị: lấy tài nguyên MMIO, IRQ, clock/reset, thiết lập net_device, liên hệ PHY/phylink và đăng ký interface theo driver. **Open** thường được gọi khi interface được đưa lên hoạt động: chuẩn bị ring/buffer, bật DMA/NAPI/interrupt theo thứ tự phù hợp. **Stop** phải làm thiết bị ngừng dùng tài nguyên trước khi giải phóng chúng. Đăng ký interface thành công chưa chứng minh datapath đang chạy.

`net_device_ops` chứa callback như ndo_open, ndo_stop, ndo_start_xmit. Tên hàm implementation khác nhau theo driver. Mô hình bên dưới đủ để học trách nhiệm; nó là pseudocode tự viết, không phải kernel module có thể build hoặc patch áp vào mọi driver.

```text
probe:
  lấy MMIO/IRQ/clock/reset → tạo net_device → gắn ops → đăng ký interface
open:
  chuẩn bị RX/TX ring → cấp RX buffers → bật NAPI/IRQ/DMA → mở TX queue
TX:
  map buffer cho DMA → điền descriptor → hand ownership → báo thiết bị
completion:
  kiểm tra descriptor hoàn tất → unmap/recycle → giải phóng skb → wake queue
stop:
  dừng queue/new work → đồng bộ IRQ/NAPI/DMA → thu hồi buffer → giải phóng ring
```

### Ring và ownership của descriptor

Một descriptor thường chứa địa chỉ DMA, length và status/control. Ring là mảng descriptor dùng vòng; producer đặt work mới, consumer/completion thu work đã xong. Với ring 4 slot, counter producer=6 và consumer=4 nghĩa là có hai work outstanding nếu dùng counter đơn điệu; index thực là counter modulo 4. Driver phải tránh ghi đè slot mà thiết bị chưa trả ownership.

**TX:** CPU chuẩn bị skb/buffer, map cho DMA, điền descriptor, công bố cho NIC. NIC đọc data rồi đánh completion. Chỉ sau completion thích hợp, driver mới được unmap/free. **RX:** driver cung cấp buffer trống; NIC ghi packet và completion; CPU nhận ownership để đọc. Recycle buffer phải tuân thủ vòng đời và cache synchronization.

Nếu ring đầy, driver có thể stop TX queue; khi completion giải phóng đủ slot, wake queue để stack gửi tiếp. Quên wake có thể làm throughput về 0 dù link vẫn up. Giải phóng sớm buffer có thể gây corruption khó tái hiện, vì DMA diễn ra bất đồng bộ với CPU.

### CPU virtual, physical và DMA address

Con trỏ kernel là CPU virtual address. Thiết bị sử dụng DMA/bus address; IOMMU hoặc bridge có thể ánh xạ khác physical address. Không cast pointer sang số rồi ghi thẳng vào descriptor thay cho DMA API. `dma_map_single` trả địa chỉ phù hợp hoặc lỗi cần kiểm tra, và mapping phải được unmap theo đúng hướng/vòng đời. [Mô hình địa chỉ DMA](https://docs.kernel.org/core-api/dma-api-howto.html).

Coherent allocation giúp CPU/device nhìn vùng nhớ theo quy tắc coherency nền tảng, nhưng không loại bỏ yêu cầu memory ordering. Streaming mapping có quy tắc sync khi chuyển ownership/tái sử dụng. Memory barrier không thay cache maintenance, và cache maintenance không tự định nghĩa thứ tự công bố descriptor. Driver phải sử dụng DMA API/barrier phù hợp cho protocol thiết bị cụ thể.

Ví dụ lỗi: CPU đặt OWN trước khi các trường address/length được công bố theo thứ tự thiết bị yêu cầu; NIC có thể thấy ownership mới với nội dung chưa sẵn sàng. Đây là lỗi ordering, không sửa bằng route hoặc tăng socket buffer.

### Lab phân tích ring mà không cần viết driver mới

```bash
# Trên board/NIC vật lý của bạn; driver có thể báo không hỗ trợ một truy vấn
ethtool -i eth0
ethtool -g eth0
ethtool -S eth0
ip -s link show dev eth0
```

`-g` đọc ring parameter tối đa/hiện tại nếu driver hỗ trợ; nó không phải mọi queue trong hệ thống. `-S` là driver-specific counters, tên khác nhau; xem delta trong một phép đo có kiểm soát. Không hỗ trợ -g không có nghĩa thiết bị không có DMA ring.

Để tự thực hành ownership trên giấy, vẽ 4 descriptor FREE, submit hai work, complete work đầu, submit thêm ba work và chỉ ra bước nào phải dừng. Nếu giữ một slot trống để phân biệt full/empty, usable capacity chỉ là 3; nếu dùng counter/status thì quy tắc có thể khác. Viết rõ mô hình trước khi tính.

### Bài tập

**Bài tập:** dùng ring 4 slot, counter đơn điệu, usable capacity 4. P=6,C=4 có thể submit thêm mấy work trước khi full? Khi stop interface, tại sao disable IRQ rồi free buffer ngay có thể chưa đủ?

### Lời giải

có 2 outstanding nên còn 2 slot. IRQ bị disable không tự bảo đảm DMA đã ngừng hoặc NAPI poll đang chạy đã kết thúc; cần đồng bộ các nguồn truy cập tài nguyên theo driver/hardware. Đọc driver thật là bài mở rộng sau mô hình này; không cần chép nguyên source để hiểu vòng đời, nhưng mọi thay đổi thực tế phải dựa version và thiết bị cụ thể.


<a id="week-21"></a>

## Chương 21 — Bring-up, link và lỗi phần cứng

### Bring-up theo chuỗi phụ thuộc

Bring-up là đưa phần cứng cùng driver vào hoạt động có kiểm chứng. Đi theo thứ tự: nguồn/clock/reset → MDIO/PHY discovery → MAC/PHY attach → link negotiation → frame RX/TX → địa chỉ/route → transport/application. Một lỗi tầng dưới có thể tạo triệu chứng tầng trên, nhưng chỉnh tầng trên không làm điều kiện phần cứng biến mất.

Link up nghĩa là thiết bị xác định một liên kết theo cơ chế của PHY/link partner; nó chưa chứng minh DMA, MAC–PHY timing, RX path, firewall hoặc ứng dụng đúng. Auto-negotiation trao đổi capability để chọn tốc độ/duplex; forcing chỉ một phía có thể tạo mismatch trong một số trường hợp. Đọc cấu hình hai đầu trước khi thay, không dùng thao tác force speed làm baseline mà không ghi lại.

### Phylib, phylink và DSA ở đâu?

Phylib cung cấp hỗ trợ chung để quản lý PHY, giảm việc mỗi MAC driver tự viết lại logic PHY. Phylink phối hợp khả năng MAC/PCS/PHY và một số dạng kết nối như fixed-link/SFP tùy hệ thống. Khi debug, cần biết driver dùng framework nào để tìm đúng chỗ cập nhật link state. [Phylink](https://kernel.org/doc/html/latest/networking/sfp-phylink.html).

DSA hỗ trợ switch với các user port xuất hiện như net_device để sử dụng công cụ Linux quen thuộc. Một đường CPU/conduit nối switch với MAC host; frame có thể có tag nội bộ để phân biệt port. Bridge/VLAN có thể được offload xuống switch tùy driver và cấu hình, nên capture tại CPU port không nhất thiết thấy mọi frame chuyển giữa hai switch port. [Kiến trúc DSA](https://docs.kernel.org/networking/dsa/dsa.html).

### Đọc counter bằng delta, không bằng con số tích lũy

Ví dụ minh họa trước/sau bài tải 10 giây:

| Counter | Trước | Sau | Cách diễn giải ban đầu |
|---|---|---|---|
| rx_packets | 100000 | 110000 | Có thêm 10000 packet ở tầng counter này |
| rx_crc_errors | 12 | 112 | Có thêm 100 lỗi CRC; cần xét link/timing/cáp |
| rx_missed_errors | 0 | 400 | Có thể thiếu khả năng nhận/buffer theo semantics driver |
| tx_timeout | 0 | 1 | TX không tiến triển theo tiêu chí driver |

CRC tăng là bằng chứng để kiểm tra phần cứng/link path, không tự chỉ đúng cáp hay RGMII. Counter driver-specific có thể đếm khác nhau; không cộng mọi “drop/error” như thể độc lập. Ghi speed, duplex, offload, CPU và chiều traffic cùng phép đo để tránh so hai cấu hình khác nhau.

### Lab board và PC hai chiều

PC nối board qua mạng lab, có địa chỉ phù hợp; không cần Internet. Giả sử PC là 192.0.2.1/24 và board là 192.0.2.2/24 trên NIC lab riêng. Nếu địa chỉ thực khác, thay đúng cả hai và kiểm tra route. Chỉ gán các địa chỉ minh họa lên interface bạn dành cho lab.

```bash
# PC: chạy trong terminal riêng
iperf3 -s
# Board: thay 192.0.2.1 bằng IP PC thực
ip -s link show dev eth0
ethtool eth0
ethtool -S eth0
iperf3 -c 192.0.2.1 -t 10
iperf3 -c 192.0.2.1 -t 10 -R
ip -s link show dev eth0
ethtool -S eth0
```

Lần đầu board gửi bulk traffic, `-R` đảo chiều bulk data. TCP vẫn có ACK ngược nên không gọi một chiều là “không có traffic chiều kia”. Đo CPU ở board, ví dụ `top`, và lưu version iperf/kernel. Throughput TCP thấp hơn link bitrate do header/ACK/khả năng xử lý; một con số đơn lẻ chưa xác định bottleneck.

### Mất link và phục hồi ứng dụng

Chạy `ip monitor link` rồi rút/cắm lại cáp lab. Link state thay đổi có thể nhanh hơn thời gian TCP nhận ra connection chết. Sau khi cáp cắm lại, connection cũ có thể tiếp tục nếu chưa timeout hoặc cần reconnect nếu stack/peer đã đóng. DHCP và DNS cũng có thể thay đổi trong môi trường thật. Ứng dụng phải có timeout/reconnect ở cấp của nó; không coi link up là thông báo nghiệp vụ đã phục hồi.

Nếu chưa có board, phân tích bảng counter minh họa và chuỗi phụ thuộc là phần học được ngay. Các checkbox chứng minh đo phần cứng vẫn để trống; ghi hạn chế thay vì dùng veth benchmark thay cho số đo MAC/PHY.

### Bài tập

**Bài tập:** link 1 Gbit/s nhưng chỉ 100 Mbit/s một chiều, chiều kia bình thường: cần thêm dữ liệu gì? CPU thấp có loại trừ bottleneck ở một CPU/queue không?

### Lời giải

cần speed/duplex hai đầu, CRC/drop/timeout delta, CPU theo core, IRQ/queue, offload, packet size và điều kiện peer. CPU trung bình thấp có thể che một core bão hòa hoặc một queue bị nghẽn. Giữ giả thuyết link/timing, RX/TX path và workload riêng, rồi chọn phép đo phân biệt chúng.


<a id="week-22"></a>

## Chương 22 — Đo throughput, latency và packet loss

### Định nghĩa đại lượng trước khi đo

**Throughput** là lượng dữ liệu xử lý trên thời gian ở tầng được đo. **Goodput** thường chỉ phần hữu ích của ứng dụng. **Latency** là độ trễ theo định nghĩa điểm đầu/cuối; ping báo RTT hai chiều, không phải latency một chiều. **Jitter** mô tả biến thiên độ trễ theo một cách tính cụ thể. **Loss** là tỷ lệ mất theo đơn vị packet/message được đếm. Viết đơn vị và điểm đo trước khi so sánh.

10 Mbit/s là 10 triệu bit mỗi giây, khoảng 1.25 triệu byte/giây trước overhead. 10000 packet/giây payload 64 byte khác rất nhiều về chi phí CPU so với cùng bitrate bằng packet lớn: mỗi packet có fixed cost ở stack/driver. Vì thế bitrate bằng nhau không có nghĩa workload bằng nhau.

### Thiết kế phép đo có đối chứng

Ghi kernel, topology, direction, protocol, payload/MTU, offload, CPU và thời gian chạy. Đo baseline trước; chỉ đổi một yếu tố; chạy ít nhất ba lượt; giữ cả kết quả thay vì chọn lượt đẹp nhất. VM/veth đo tác động stack/scheduling trên host, không thể dùng số đó dự báo trực tiếp Ethernet SoC.

Ví dụ kết quả **tự tạo để phân tích**, không phải benchmark đã chạy:

| Cấu hình | RTT trung vị | Throughput TCP | Retransmission |
|---|---|---|---|
| Baseline | 0.3 ms | 900 Mbit/s | thấp |
| +30 ms một chiều | 30.4 ms | 820 Mbit/s | thấp |
| +1% loss | dao động | 120 Mbit/s | tăng |

Delay có thể giảm throughput nếu flight/window không đủ. Loss có thể kích hoạt retransmission và congestion response, dù CPU chưa bão hòa. Bảng minh họa quan hệ cần kiểm tra, không bảo đảm môi trường bạn sẽ ra các con số này.

### Netem tác động ở vị trí nào?

Gắn netem ở root qdisc r1 mặc định tác động packet egress r1: chiều router→server. Reply đi vào r1 rồi ra r0 không chịu cùng netem đó. Delay 30 ms ở một chiều thường tăng RTT khoảng 30 ms khi đường còn lại không đổi; delay cả hai chiều có thể tăng khoảng 60 ms. Queue, scheduling và timestamp làm phép đo thực có dao động.

Loss 1% là quá trình ngẫu nhiên theo cấu hình, không yêu cầu một lượt ping 100 packet mất đúng một. Netem limit/queue cũng có thể tạo drop khi đầy; đọc tc -s để biết điều kiện thay vì mặc định mọi drop từ phần trăm loss.

### Lab có baseline, delay và loss riêng

Khởi tạo lab sạch, chạy `iperf3 -s` trong server namespace ở terminal A. Terminal B đo; terminal C có thể theo dõi ss/TCP retransmission. Lưu JSON iperf để xử lý lại, và tạo thư mục reports trước.

```bash
mkdir -p reports
sudo ip netns exec lnx-client ping -c 20 10.10.2.2
sudo ip netns exec lnx-client iperf3 -c 10.10.2.2 -t 10 -J > reports/baseline.json
sudo ip netns exec lnx-router tc qdisc replace dev r1 root netem delay 30ms
sudo ip netns exec lnx-client ping -c 20 10.10.2.2
sudo ip netns exec lnx-client iperf3 -c 10.10.2.2 -t 10 -J > reports/delay.json
sudo ip netns exec lnx-router tc -s qdisc show dev r1
# replace thay cấu hình delay bằng loss; không cộng cả hai ở phép thử này
sudo ip netns exec lnx-router tc qdisc replace dev r1 root netem loss 1%
sudo ip netns exec lnx-client iperf3 -c 10.10.2.2 -t 10 -J > reports/loss.json
sudo ip netns exec lnx-router tc qdisc del dev r1 root
```

Lặp ba lần với tên file riêng như baseline-1.json. Không đặt lại cùng tên nếu muốn giữ dữ liệu gốc. Với UDP, iperf3 `-u -b 5M` tạo offered load cụ thể; đo receiver-side loss/jitter và phân biệt bitrate gửi với goodput nhận. Thử UDP sau TCP để thấy UDP không tự giảm offered load theo congestion control như TCP.

### Bài tập

**Bài tập:** trước 0.5 ms, sau 30.7 ms khi netem delay 30 ms trên r1. Có chứng minh latency một chiều client→server là 30.7 ms không? TCP 8 Mbit/s, UDP gửi 10 Mbit/s nhưng mất 40%: giao thức nào “nhanh hơn”?

### Lời giải

30.7 ms là RTT đo bằng ping, gồm hai hướng và xử lý. Chưa đủ dữ liệu để so “nhanh hơn”: UDP goodput có thể chỉ khoảng 6 Mbit/s ở tầng tương ứng, ngoài ra yêu cầu tin cậy/latency khác nhau. Viết rõ mục tiêu workload và metric rồi mới lựa chọn/tối ưu. Khi kết thúc, xác nhận tc -s không còn impairment root do bài tạo hoặc dựng lab mới.


<a id="week-23"></a>

## Chương 23 — Queueing, offload và tối ưu có bằng chứng

### Flow control, congestion control và BDP

TCP **flow control** dùng advertised receive window để không vượt khả năng receiver. **Congestion control** giới hạn lượng outstanding theo trạng thái đường mạng; congestion window không phải cùng biến với receive window. Throughput còn phụ thuộc ứng dụng, CPU, pacing và loss. Một cách ước lượng giới hạn khi window nhỏ là window/RTT, với nhiều giả định đơn giản hóa.

Bandwidth-delay product là bandwidth × RTT, biểu thị lượng dữ liệu cần đang bay để sử dụng một đường truyền theo mô hình steady-state. Với 10 Mbit/s và RTT 100 ms: 10,000,000 × 0.1 = 1,000,000 bit = 125,000 byte. BDP không phải công thức “đặt mọi buffer bằng con số này”; queue delay, autotuning và nhiều flow đều ảnh hưởng.

### Queueing và bufferbloat

Queue hấp thụ burst nhưng cũng tạo trễ. Tại 10 Mbit/s, backlog 250,000 byte mất khoảng 0.2 giây để truyền nếu chỉ xét tốc độ đó. Queue càng lớn không luôn càng tốt. Bufferbloat là hiện tượng buffer dài làm latency dưới tải cao; bulk throughput có thể vẫn nhìn đẹp trong khi telemetry/interactive bị chậm.

TBF dùng token bucket để giới hạn tốc độ egress. `rate` là mức cấp token, `burst` là khả năng burst theo cấu hình, `latency` giúp xác định giới hạn chờ/buffer tương ứng. Đây là shaper trong lab; không phải phép sửa universal cho mọi board.

```bash
# Server: iperf3 -s, terminal riêng
sudo ip netns exec lnx-router tc qdisc replace dev r1 root tbf \
  rate 10mbit burst 32kbit latency 50ms
sudo ip netns exec lnx-router tc -s qdisc show dev r1
# Terminal A: tạo bulk traffic
sudo ip netns exec lnx-client iperf3 -c 10.10.2.2 -t 20
# Terminal B: đo latency trong lúc bulk đang chạy
sudo ip netns exec lnx-client ping -c 20 10.10.2.2
sudo ip netns exec lnx-client ss -tin
# Dọn sau bài
sudo ip netns exec lnx-router tc qdisc del dev r1 root
```

So với ping idle, ping dưới tải cho thấy tác động queue. Thử thay một queue parameter rồi đo cả throughput và RTT. Sửa chỉ được giữ nếu cải thiện mục tiêu mà không tạo tradeoff ngoài mức chấp nhận; ghi luôn phương án đã bác bỏ và lý do.

### Offload làm capture khác frame trên dây

Checksum offload cho phép phần cứng hoàn thành checksum sau điểm capture TX; công cụ có thể báo checksum chưa đúng dù frame ra dây hợp lệ. TSO cho NIC chia dữ liệu TCP thành segment; GSO làm segmentation chung theo khả năng stack/device; GRO gộp dữ liệu nhận để giảm processing overhead. Capture trên host có thể thấy khối lớn hơn MTU ở một số điểm, không tự chứng minh đã phát jumbo frame không hợp lệ.

```bash
# NIC/board lab thật; thay eth0 theo máy
ethtool -k eth0
ethtool -l eth0
ethtool -x eth0
```

Chỉ đọc trước. Nếu thử tắt một offload, lưu trạng thái rồi khôi phục đúng giá trị cũ; không bật/tắt toàn bộ cùng lúc. Một số feature fixed hoặc không hỗ trợ. Capture phía nhận/link quan sát độc lập giúp kiểm chứng giả thuyết checksum, thay vì chỉ tin cảnh báo ở TX host.

### RSS, RPS và XPS giải quyết bài toán CPU nào?

RSS phân phối flow vào RX queue bằng phần cứng NIC; RPS chọn CPU xử lý nhận ở software; XPS hỗ trợ chọn TX queue theo mapping CPU. IRQ affinity ảnh hưởng CPU xử lý interrupt. Chúng có thể tăng parallelism nhưng cũng thêm cross-CPU traffic/cache cost. Một TCP flow thường bị giới hạn bởi tính nhất quán ordering/queue; thêm nhiều queue không bảo đảm một flow tăng tốc tương ứng. [Scaling trong Linux stack](https://docs.kernel.org/networking/scaling.html).

Trước khi chỉnh, đo CPU theo core, IRQ delta, queue load và packet size. CPU tổng 20% trên máy 8 core vẫn có thể có một core đạt 100%. Nếu bottleneck là link 10 Mbit/s do shaper, đổi IRQ affinity sẽ không vượt qua shaper. Đặt câu hỏi dựa vào số liệu, không áp một danh sách sysctl tối ưu chung.

### Bài tập

**Bài tập:** 100 Mbit/s, RTT 20 ms có BDP bao nhiêu byte? Capture TX báo checksum sai nhưng RX đúng, không retransmission đáng kể: giả thuyết hợp lý? Tăng buffer cải thiện throughput nhưng RTT dưới tải tăng gấp 10 có luôn là thành công?

### Lời giải

BDP = 100,000,000 × .02 / 8 = 250,000 byte. Kiểm tra checksum offload và vị trí capture. Kết quả buffer phụ thuộc yêu cầu; với telemetry cần latency có thể là thất bại. Báo cáo cuối phải có baseline, thay đổi duy nhất, số đo, tradeoff và cách khôi phục.


<a id="week-24"></a>

## Chương 24 — Dự án Linux gateway và telemetry

### Tích hợp kiến thức thành một hệ thống chạy lại được

Dự án cuối là gateway giữa client và server cùng ứng dụng telemetry. Client gửi message có sequence number, nhận echo làm acknowledgment của demo và reconnect khi lỗi. Gateway thực hiện routing/firewall/NAT; thêm luồng IPv6 tĩnh để kiểm chứng hai stack. Tất cả source và script cần dùng đã nằm trong giáo trình; bạn không phải tự tìm framework để hoàn thành bản lab.

Echo ACK chỉ xác nhận server demo đã nhận và gửi lại đúng payload; nó không phải xác nhận lưu database. Khi reply bị mất sau server nhận, client có thể gửi lại cùng sequence. Nếu chuyển thành dịch vụ nghiệp vụ cần định nghĩa deduplication/transaction và bảo mật. Đây là ví dụ quan trọng của khác biệt transport reliability và application semantics.

### Client telemetry hoàn chỉnh

Mỗi message dùng framing ở chương 10. Client giữ sequence tới khi ACK đúng, dùng timeout connect/I/O, reconnect với backoff 1/2/4/8 giây cộng jitter nhỏ. Backoff reset sau một exchange thành công thay vì chỉ sau connect, để tránh reconnect loop nhanh khi server nhận TCP rồi liên tục lỗi protocol. SIGINT/SIGTERM yêu cầu dừng; các deadline giới hạn phần chờ I/O, nhưng DNS đồng bộ vẫn có giới hạn đã nêu.

**Tệp: `labs/telemetry_client.c`**

```c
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
```

### Dựng và chạy từ đầu

Lưu đầy đủ net_common.h và bốn file C trong labs; dùng Makefile bên dưới. Khi chỉ mang một file HTML sang máy khác, mỗi khối source có nút tải đúng tên. Chọn Phòng lab để tải tất cả file cần dùng rồi tạo lại cấu trúc thư mục.

**Tệp: `labs/Makefile`**

```makefile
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
```

```bash
make -C labs
sudo bash labs/setup.sh
sudo ip netns exec lnx-router nft -f labs/gateway.nft
# Terminal A
sudo ip netns exec lnx-server ./labs/epoll_echo 0.0.0.0 9001
# Terminal B, 5 message qua port-forward
sudo ip netns exec lnx-client ./labs/telemetry_client 10.10.1.1 15201 5
```

Output mong đợi có ack seq=0 tới ack seq=4. COUNT=0 chạy liên tục cho các bài gây lỗi. Để thử IPv6, chạy các lệnh địa chỉ/route chương 5, mở một server riêng bind `::` port 9001 trong server namespace sau khi dừng IPv4 server nếu chúng xung đột dual-stack, rồi dùng `./labs/telemetry_client fd10:2::2 9001 5` trong client. Ruleset gateway cho phép luồng này; IPv6 không cần NAT trong mô hình.

### Năm kịch bản lỗi và cách đối chiếu

1. **Mất link:** `sudo ip -n lnx-client link set c0 down`, chờ timeout/retry rồi `... set c0 up`. Client phải quay lại mà không quay CPU bận; sequence chỉ tiến sau ACK đúng.
2. **Sai DNS:** dùng DNS nội bộ chương 8 và chạy client bằng sensor.lab tới port 9001. Thay resolver lab bằng địa chỉ không có dịch vụ DNS hoặc dừng dnsmasq, quan sát resolve/retry; khôi phục resolver và service. Tránh kết luận “DNS recovery” khi client vẫn dùng connection cũ chưa cần resolve lại.
3. **Packet loss:** thêm netem 1% ở r1 như chương 22; quan sát retransmission, delay và app deadline. TCP có thể tự phục hồi nên app không nhất thiết reconnect mọi lần loss.
4. **MTU mismatch:** lặp thí nghiệm ping lớn/DF chương 4 và gửi payload lớn bằng client framing. Telemetry demo payload nhỏ có thể không tái hiện lỗi MTU; ghi rõ vì sao cần probe/message lớn để kiểm tra.
5. **Server đọc chậm:** dùng slow peer experiment chương 11 hoặc receiver trì hoãn. Quan sát queue/deadline; client không được cấp phát RAM tăng vô hạn. Phân biệt server xử lý chậm với packet mất trên đường.

Mỗi bài chạy từ baseline hoặc ghi đầy đủ trạng thái trước đó. Sau bài dừng ứng dụng/capture, bỏ qdisc do bài tạo, dừng DNS rồi cleanup namespace. File resolver và lease file DHCP là tài nguyên ngoài namespace, cần xóa riêng các file do lab đã tạo.

### Kiểm tra chương trình không cần sudo

Test sau dùng loopback để kiểm tra protocol behavior, không cấu hình mạng host. Nó không thay kiểm thử namespace/hardware; mục tiêu là bắt lỗi framing, truncation, half-close, concurrency và reconnect trước khi ghép toàn hệ thống.

**Tệp: `labs/test_sockets.py`**

```python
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
```

```bash
make -C labs test
```

Kết quả thành công kết thúc bằng `All socket behavior checks passed`. Nếu fail, đọc tên case rồi tái hiện riêng; không che lỗi bằng cách tăng timeout toàn bộ. Các test có sử dụng port tạm nên không đòi cấu hình port cố định, nhưng cần host cho phép loopback TCP/UDP.

### Nghiệm thu và bài tập tổng hợp

Sản phẩm gồm topology, setup/cleanup, ruleset, source, capture, bảng baseline/performance và năm báo cáo lỗi. README phải đủ để một người mới chạy lại từ môi trường đã ghi. Với board, bổ sung MAC/PHY/driver/DTS và số đo hai chiều; nếu chưa có board, ghi phần chưa kiểm chứng.

**Câu hỏi:** gateway đã forward đúng nhưng client retry cùng sequence: có chắc server chưa nhận message không?

### Lời giải

không. Server có thể đã nhận nhưng reply bị mất hoặc tới sau deadline. Sequence/deduplication ở application là cách phân biệt retry với sự kiện mới; TCP ACK không định nghĩa việc lưu nghiệp vụ. Đây là kết luận bạn cần mang sang dự án embedded thực tế.


<a id="glossary"></a>

## Thuật ngữ tra nhanh

**ACK** — Acknowledgment. Trong TCP là thông tin xác nhận vị trí byte tiếp theo mong nhận; application ACK có ý nghĩa do giao thức ứng dụng định nghĩa. [Học ở chương 5](#week-5).

**ARP** — Giao thức phân giải địa chỉ IPv4 next hop sang MAC trên một link. ARP broadcast không được IP router thông thường chuyển qua subnet khác. [Học ở chương 3](#week-3).

**Backpressure** — Cơ chế làm bên tạo dữ liệu chậm lại khi phía tiêu thụ không theo kịp, thông qua giới hạn queue, ngừng đọc hoặc signaling thích hợp. [Học ở chương 11](#week-11).

**BDP** — Bandwidth-delay product: bandwidth nhân RTT, thống nhất đơn vị; 10 Mbit/s × 100 ms ≈ 125000 byte dữ liệu đang bay theo mô hình đơn giản. [Học ở chương 23](#week-23).

**Bind** — Gắn socket với địa chỉ/port cục bộ. Bind thành công không đồng nghĩa peer đã kết nối hoặc dịch vụ đã nhận dữ liệu. [Học ở chương 9](#week-9).

**Blocking** — Thao tác có thể làm thread chờ điều kiện, như chờ dữ liệu; thread ngủ không đồng nghĩa CPU quay vòng bận. [Học ở chương 1](#week-1).

**Bridge / FDB** — Bridge chuyển frame lớp 2. FDB lưu MAC và port để chọn nơi chuyển frame, khác bảng IP route và neighbor. [Học ở chương 6](#week-6).

**CIDR / prefix** — Ký hiệu IP/k thể hiện k bit đầu của prefix, ví dụ /24. Prefix tham gia quyết định subnet và longest-prefix-match. [Học ở chương 3](#week-3).

**Conntrack** — Subsystem theo dõi flow và các chiều original/reply để phục vụ stateful filtering, NAT và xử lý liên quan. [Học ở chương 12](#week-12).

**Control path / data path** — Control path cấu hình/quan sát trạng thái hệ thống; data path xử lý traffic thực dùng trạng thái đó. [Học ở chương 17](#week-17).

**Deadline** — Mốc thời gian kết thúc chờ một thao tác tổng, thường dùng monotonic clock; không tự reset sau mỗi byte nhỏ nhận được. [Học ở chương 10](#week-10).

**Device Tree** — Mô tả phần cứng và quan hệ tài nguyên để driver/kernel nhận biết thiết bị. Nó không thay mã driver hoặc schematic. [Học ở chương 19](#week-19).

**DHCP** — Giao thức cấp cấu hình IP theo lease; DHCPv4 có các trao đổi như Discover, Offer, Request, ACK và cơ chế gia hạn. [Học ở chương 5](#week-5).

**DMA** — Thiết bị truy cập bộ nhớ theo cơ chế DMA; địa chỉ DMA không được mặc định bằng CPU virtual/physical address. Ownership và synchronization cần đúng. [Học ở chương 20](#week-20).

**DNAT / SNAT** — DNAT đổi đích, SNAT đổi nguồn của packet/flow theo mapping; cả hai không thay thế routing, firewall hay xác thực. [Học ở chương 13](#week-13).

**DNS / NSS** — DNS tra bản ghi tên. NSS là cơ chế chọn nguồn tra cứu của nhiều ứng dụng Linux, có thể gồm hosts, DNS và dịch vụ khác. [Học ở chương 8](#week-8).

**DSA** — Distributed Switch Architecture: framework Linux cho switch, với user ports và đường CPU/conduit; forwarding có thể được offload xuống switch. [Học ở chương 21](#week-21).

**EAGAIN / EINTR** — EAGAIN thường là chưa thể thực hiện ngay trên nonblocking FD; EINTR là thao tác bị ngắt bởi signal theo semantics của syscall. [Học ở chương 10](#week-10).

**Endian / network byte order** — Thứ tự byte biểu diễn số nguyên. Network order dùng byte cao trước; htons/htonl và chiều ngược chuyển theo quy ước độ rộng. [Học ở chương 1](#week-1).

**EOF / half-close** — TCP recv với độ dài yêu cầu dương trả 0 khi hết dữ liệu chiều nhận. Half-close đóng một chiều nhưng có thể còn đọc/ghi chiều kia. [Học ở chương 10](#week-10).

**epoll / readiness** — Cơ chế đợi nhiều FD có sự kiện. Readiness không bảo đảm một lần đọc nhận đủ message hoặc connect đã thành công; vẫn kiểm tra return/error. [Học ở chương 11](#week-11).

**FD / socket** — File descriptor là tay cầm số nguyên của process tới đối tượng kernel. Socket là endpoint giao tiếp; FD không phải port transport. [Học ở chương 1](#week-1).

**Framing** — Quy tắc tìm ranh giới message trên byte stream, ví dụ header length 4 byte rồi payload. TCP không làm thay quy tắc ứng dụng này. [Học ở chương 10](#week-10).

**GRO / GSO / TSO** — Các cơ chế gộp hoặc chia dữ liệu theo khả năng stack/NIC để giảm overhead; có thể làm capture ở host khác kích thước frame thực trên dây. [Học ở chương 23](#week-23).

**ICMP / ICMPv6** — Thông điệp điều khiển/lỗi như Echo, Time Exceeded và MTU-related errors. ICMPv6 còn phục vụ Neighbor Discovery và nhiều chức năng IPv6. [Học ở chương 4](#week-4).

**IRQ / softirq / NAPI** — Hardware interrupt báo sự kiện; softirq xử lý công việc deferred; NAPI tổ chức polling/batching networking theo budget và context cấu hình. [Học ở chương 16](#week-16).

**MAC / PHY** — MAC là khối xử lý Ethernet phía controller; PHY xử lý link vật lý/negotiation. Đường data giữa hai khối khác đường quản lý MDIO. [Học ở chương 19](#week-19).

**Masquerade** — Một dạng SNAT chọn địa chỉ nguồn theo interface đầu ra; hữu ích khi địa chỉ ngoài thay đổi. [Học ở chương 13](#week-13).

**MDIO / MDC** — Đường dữ liệu/clock quản lý register PHY, không phải đường payload Ethernet của ứng dụng. [Học ở chương 19](#week-19).

**MTU / MSS / PMTU** — MTU giới hạn packet lớp mạng trên link; MSS giới hạn payload TCP quảng bá; PMTU là MTU nhỏ nhất theo đường, có thể thay đổi. [Học ở chương 4](#week-4).

**Namespace / veth** — Network namespace cô lập tài nguyên mạng trên cùng kernel. Cặp veth nối hai đầu interface ảo để liên kết namespace. [Học ở chương 2](#week-2).

**Neighbor / next hop** — Next hop là nơi chuyển tiếp kế tiếp theo route. Neighbor table giữ thông tin lớp liên kết để tới next hop trên link. [Học ở chương 3](#week-3).

**Netlink** — Socket family phục vụ trao đổi userspace–kernel. Rtnetlink dùng cho các đối tượng như link/address/route với message và attribute có độ dài. [Học ở chương 17](#week-17).

**Nonblocking connect** — Connect có thể trả EINPROGRESS; đợi writable rồi đọc SO_ERROR để biết completion là thành công hay lỗi. [Học ở chương 11](#week-11).

**Offload / checksum** — Một phần xử lý được chuyển xuống NIC hoặc cơ chế tối ưu khác. TX capture có thể diễn ra trước lúc NIC hoàn thiện checksum. [Học ở chương 23](#week-23).

**Ownership / descriptor ring** — Quyền CPU hay thiết bị được phép truy cập/tái sử dụng buffer. Ring giữ các descriptor theo vòng và cần bảo vệ slot còn outstanding. [Học ở chương 20](#week-20).

**Phylib / phylink** — Các framework phối hợp PHY/link với MAC theo loại phần cứng. Vai trò/đường callback phụ thuộc driver cụ thể. [Học ở chương 21](#week-21).

**Policy routing / rp_filter** — Rule chọn bảng route theo điều kiện như source. Reverse path filter kiểm tra source nhận và có thể ảnh hưởng đường bất đối xứng. [Học ở chương 7](#week-7).

**PVID / tagged / untagged** — PVID phân loại frame ingress không tag; egress untagged bỏ tag VLAN tương ứng. Trunk thường mang nhiều VLAN bằng tag. [Học ở chương 6](#week-6).

**qdisc / shaper** — Queueing discipline xếp hàng/lập lịch ở interface; shaper giới hạn tốc độ phát theo chính sách và có thể tạo queueing delay. [Học ở chương 17](#week-17).

**RGMII delay** — Quan hệ timing clock/data giữa MAC và PHY cần được thiết kế đúng. PHY/MAC/PCB có thể tạo delay; không thêm lặp hoặc bỏ sót theo giả định. [Học ở chương 19](#week-19).

**Route / gateway** — Route chọn đường/interface/next hop. Gateway là next hop router trong một route; default route là prefix /0 dùng khi không có route cụ thể hơn phù hợp. [Học ở chương 4](#week-4).

**RSS / RPS / XPS** — Các cơ chế phân phối xử lý networking theo queue/CPU; RSS ở NIC RX, RPS ở software RX, XPS hỗ trợ chọn TX queue. [Học ở chương 23](#week-23).

**RTT / jitter / loss** — RTT là thời gian đi-về; jitter là biến thiên trễ theo cách tính xác định; loss phải nêu rõ packet/message và điểm đếm. [Học ở chương 22](#week-22).

**Sequence number** — Trong TCP đánh vị trí byte stream, khác sequence nghiệp vụ do ứng dụng định nghĩa cho telemetry hoặc deduplication. [Học ở chương 5](#week-5).

**sk_buff / net_device** — skb quản lý metadata/references của packet trong stack; net_device biểu diễn interface. Socket, skb và interface có vòng đời khác nhau. [Học ở chương 15](#week-15).

**TCP flow/congestion control** — Flow control bảo vệ khả năng receiver; congestion control điều chỉnh outstanding theo điều kiện mạng. Hai cửa sổ có vai trò riêng. [Học ở chương 23](#week-23).

**TIME_WAIT** — Trạng thái giữ thông tin TCP connection đã đóng theo cơ chế đóng tin cậy và xử lý segment trễ; không tự là dấu hiệu lỗi. [Học ở chương 10](#week-10).

**TLS** — Lớp bảo vệ dữ liệu với mã hóa/toàn vẹn và xác thực theo cấu hình. Connect TCP, TLS handshake và hostname verification là các bước khác nhau. [Học ở chương 11](#week-11).

**Tracepoint** — Sự kiện có cấu trúc trong kernel. Trace cần phạm vi/thời gian rõ; không thấy event chưa chứng minh đường xử lý không chạy. [Học ở chương 18](#week-18).

**TTL** — Giới hạn hop của IPv4 trong hoạt động thông thường; router giảm khi forwarding. Khác DNS TTL là thời hạn cache bản ghi. [Học ở chương 4](#week-4).

**UDP truncation** — Datagram lớn hơn buffer nhận có thể bị cắt; phần đuôi không được giữ làm message recv kế tiếp. Ví dụ kiểm tra MSG_TRUNC rồi drop. [Học ở chương 9](#week-9).

## Nguồn kiểm chứng và đọc thêm (không bắt buộc)

- [Bootlin · Embedded Linux Networking](https://bootlin.com/training/networking/)
- [Linux man-pages · Network namespaces](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)
- [Linux man-pages · TCP](https://man7.org/linux/man-pages/man7/tcp.7.html)
- [Linux kernel · Networking documentation](https://www.kernel.org/doc/html/latest/networking/)
- [Linux kernel · NAPI](https://docs.kernel.org/networking/napi.html)
- [Linux kernel · PHY Abstraction Layer](https://docs.kernel.org/networking/phy.html)
- [nftables · Quick reference](https://wiki.nftables.org/wiki-nftables/index.php/Quick_reference-nftables_in_10_minutes)
- [Linux man-pages · Socket API](https://man7.org/linux/man-pages/man7/socket.7.html)
- [Linux man-pages · epoll](https://man7.org/linux/man-pages/man7/epoll.7.html)
- [RFC 9293 · TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 8200 · IPv6](https://www.rfc-editor.org/rfc/rfc8200.html)
- [RFC 2131 · DHCPv4](https://www.rfc-editor.org/rfc/rfc2131.html)
- [RFC 1035 · DNS](https://www.rfc-editor.org/rfc/rfc1035.html)
- [Linux kernel · sk_buff](https://docs.kernel.org/networking/skbuff.html)
- [Linux kernel · DMA API](https://docs.kernel.org/core-api/dma-api-howto.html)
- [Linux kernel · Networking scaling](https://docs.kernel.org/networking/scaling.html)
- [Linux kernel · phylink](https://kernel.org/doc/html/latest/networking/sfp-phylink.html)
- [Linux kernel · DSA](https://docs.kernel.org/networking/dsa/dsa.html)
