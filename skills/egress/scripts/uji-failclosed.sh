#!/usr/bin/env bash
# uji-failclosed.sh — buktikan paket egress GAGAL-CLOSED di namespace TERBUANG.
# Host tidak disentuh: namespace/interface sendiri (egress-probe/veth-probe/wg-probe) + teardown otomatis.
# Pakai: bash scripts/uji-failclosed.sh        (butuh root, wireguard-tools, curl; BASE=/opt/us-egress)
set -uo pipefail
BASE=${BASE:-/opt/us-egress}
NS=egress-probe; VH=veth-probe; VN=veth-probe-ns; WG=wg-probe
CONF=/tmp/egress-probe.conf; KEY=/tmp/egress-probe.key
lulus=0; gagal=0
cek(){ if eval "$2"; then echo "PASS  $1"; lulus=$((lulus+1)); else echo "FAIL  $1"; gagal=$((gagal+1)); fi; }
bersih(){
  NS=$NS VETH_H=$VH WG_IF=$WG bash "$BASE/lib/prep.sh" --teardown >/dev/null 2>&1
  rm -rf "/etc/netns/$NS" "$CONF" "$KEY" 2>/dev/null
}
trap bersih EXIT
[[ $EUID -eq 0 ]] || { echo "perlu root"; exit 2; }
[[ -f $BASE/lib/prep.sh ]] || { echo "prep.sh tidak ada di $BASE"; exit 2; }
bersih

RUTE_SEBELUM=$(ip route show default)

umask 077
wg genkey > "$KEY"
# conf SENGAJA bergaya wg-quick (Address/MTU/Table/DNS) + peer MATI -> menguji dua hal sekaligus:
# penyaringan conf, dan fail-closed saat tunnel tak pernah hidup.
cat > "$CONF" <<EOF
[Interface]
PrivateKey = $(cat "$KEY")
Address = 10.99.0.99/32
MTU = 1380
Table = off
DNS = 1.1.1.1

[Peer]
PublicKey = e0d0ZVEUenWlTv8VQ8mHTyFhksVFpEPk9GKJ7MSNwlY=
Endpoint = 203.0.113.1:51820
AllowedIPs = 0.0.0.0/0
PersistentKeepalive = 25
EOF
chmod 600 "$CONF"

NS=$NS VETH_H=$VH VETH_N=$VN WG_IF=$WG WG_CONF=$CONF bash "$BASE/lib/prep.sh" >/tmp/egress-probe.log 2>&1
rc=$?
cek "prep.sh selesai tanpa galat (conf gaya wg-quick diterima)" "[[ $rc -eq 0 ]]"
cek "namespace terbentuk" "ip netns list | awk '{print \$1}' | grep -qx '$NS'"
n_def=$(ip netns exec "$NS" ip route show default 2>/dev/null | grep -c '^default')
cek "tepat SATU default route" "[[ ${n_def:-0} -eq 1 ]]"
cek "default lewat $WG" "ip netns exec $NS ip route show default | grep -q \"dev $WG\""
cek "tidak ada rute blackhole (tidak menelan trafik)" "! ip netns exec $NS ip route show | grep -q '^blackhole'"
cek "resolver ada di namespace" "[[ -s /etc/netns/$NS/resolv.conf ]]"

timeout 30 ip netns exec "$NS" curl -s -o /dev/null -m 10 https://example.com
cek "trafik GAGAL saat peer mati (exit != 0)" "[[ $? -ne 0 ]]"
ipx=$(timeout 20 ip netns exec "$NS" curl -s -m 8 https://ipinfo.io/ip 2>/dev/null || true)
cek "exit IP kosong (tidak bocor ke IP asli)" "[[ -z \"${ipx:-}\" ]]"
cek "wg hanya kirim keepalive (0 B received)" "ip netns exec $NS wg show $WG | grep -q '0 B received'"

RUTE_SESUDAH=$(ip route show default)
cek "rute default HOST tidak berubah" "[[ \"$RUTE_SEBELUM\" == \"$RUTE_SESUDAH\" ]]"
bersih
cek "teardown bersih (namespace & interface hilang)" "! ip netns list | awk '{print \$1}' | grep -qx '$NS' && [[ \$(ip -o link show 2>/dev/null | grep -c -e '$VH' -e '$WG') -eq 0 ]]"

echo
echo "HASIL: $lulus lulus / $gagal gagal"
[[ $gagal -eq 0 ]]
