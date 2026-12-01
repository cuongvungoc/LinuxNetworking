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
