## `tailscale ping <ip-pusat>` = "no matching peer" ⇒ node pusat tidak ada di netmap (eskalasi BGN)

Ini pembeda terakhir setelah rute diperiksa. Urutan diagnosa yang benar:

1. `ip route get 10.128.0.3` → kalau **`via <gateway-LAN>`** (bukan `dev tailscale0`): rute tailnet belum ada.
2. `tailscale ping 10.128.0.3` → **"no matching peer"** = IP itu **tidak ada di netmap klien**, jadi sebesar apa pun
   usaha lokal (`set --accept-routes`, `ip route add ... dev tailscale0`) **tidak akan pernah berhasil**.
3. Uji peer yang benar-benar terlihat (mis. dari `tailscale status`): `tailscale ping <nama-peer>`. Kalau peer ini
   `pong`, **tunnel intra-tailnet sehat** ⇒ masalahnya murni sisi pusat.

Penyebab di sisi pusat yang paling sering: node pusat dihapus/diganti (migrasi atau ganti nama — mis. muncul
nama baru `argus-core-sipgn…`), kunci node expired, atau ACL/tag (`tagged-devices`) tidak memberi visibilitas
ke node pusat.

Yang diminta ke BGN: alamat/IP core yang BENAR saat ini, status node pusat (aktif/expired), dan apakah ada
subnet yang perlu di-advertise ke tag kami. Sertakan: `tailscale ping <core>` = no matching peer,
`tailscale status` lengkap, dan hasil uji ke peer yang `pong`.

