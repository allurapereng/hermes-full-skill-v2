# Nama host yang tidak resolve (contoh: `argus-core-sipgn.bgn.go.id`)

## Nama host yang tidak resolve (contoh: `argus-core-sipgn.bgn.go.id`)

Gejala: `tailscale status` aktif dan `ping -c 4 10.128.0.3` balas — tapi `ping <nama>.bgn.go.id`
menjawab *"Name or service not known"*.

Yang benar: **verifikasi VPN pada panduan v4.0.0 memakai IP `10.128.0.3`, bukan nama host.** Jadi tunnel
dinyatakan SEHAT dari dua bukti itu; kegagalan resolve nama adalah masalah terpisah.

Fakta terukur (dicek dari VPS, DNS publik Cloudflare + Google): `argus-core-sipgn.bgn.go.id` =
**NXDOMAIN (status 3)** di kedua resolver → nama itu tidak ada di DNS publik (salah ketik, atau nama
internal BGN yang hanya hidup di DNS dalam tailnet). Nama yang MEMANG resolve: `bgn.go.id`,
`cctv-sipgn.bgn.go.id`, `sipgn.bgn.go.id`, `vpn-cctv.bgn.go.id`, `derp1.vpn-cctv.bgn.go.id`. Nama
`argus` tidak ada sama sekali di panduan v4.0.0.

Cara memastikan sumbernya (jalankan di Mini PC):

```bash
getent hosts google.com                 # DNS dasar hidup?
getent hosts cctv-sipgn.bgn.go.id       # nama BGN yang memang publik — ini harus resolve
getent hosts argus-core-sipgn.bgn.go.id # kalau hanya ini gagal -> namanya yang salah
resolvectl status 2>/dev/null | head -20 ; cat /etc/resolv.conf | grep -v '^#'
```

- `google.com` GAGAL juga → DNS Mini PC rusak: set nameserver `1.1.1.1 8.8.8.8`
  (`sudo resolvectl dns <iface> 1.1.1.1 8.8.8.8`, atau permanen di `/etc/netplan/*.yaml` → `netplan apply`).
- Hanya nama `argus…` yang gagal → **jangan lanjut mengejar nama itu**; minta ke BGN/teknisi nama atau IP
tailnet yang benar, lalu pakai IP-nya. Tailscale tidak membagikan DNS internal kecuali klien memakai
`--accept-dns`.

