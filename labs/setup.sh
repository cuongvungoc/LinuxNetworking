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
