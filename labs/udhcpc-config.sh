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
