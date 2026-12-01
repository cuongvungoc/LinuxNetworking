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
