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
