---
name: pasang-proxy-systemd-uji-curl
description: 'Use when memasang proxy systemd dan menguji jalur curl.'
version: 1.1.0
author: Hermes Agent
license: MIT
category: _loop
tags: [proxy, systemd, socks5, gost, curl, verifikasi]
triggers: [pasang proxy systemd, unit gost socks5, uji curl lewat proxy, daemon proxy permanen]
dependencies: [systemd, curl, gost, ss]
metadata:
  hermes:
    category: _loop
    tags: [proxy, systemd, socks5, gost, curl, verifikasi]
    related_skills: [egress, hma]
---
# Pasang Proxy systemd dan Uji Lewat curl

## When to use

- Operator minta daemon proxy (gost/socks5/http) permanen di server.
- Perlu membuktikan jalur proxy benar-benar bekerja, bukan sekadar service `active`.

- Bukan untuk: memilih atau memutar IP keluar komersial (pakai `egress` atau `hma`); skill ini hanya daemon proxy lokal + bukti jalurnya.

## Langkah

> gost mencari `gost.yml`/`gost.json` di cwd, `/etc/gost/`, lalu `$HOME/gost/` bila `-C`/`-L` tidak diberi; unit yang rapi memanggil `gost -C /etc/gost/gost.yml`.
1. Unduh binary gost sesuai arsitektur, taruh di /usr/local/bin, chmod 755.
2. Buat user sistem tanpa home: useradd --system --no-create-home gost.
3. Tulis unit /etc/systemd/system/gost.service dengan ExecStart berisi skema dan port eksplisit, User=gost, Restart=on-failure.
4. systemctl daemon-reload lalu systemctl enable --now gost.
5. Cek status: systemctl status gost --no-pager dan journalctl -u gost -n 50.
6. Pastikan port benar-benar listen: ss -lntp | grep <port>.
7. Buka firewall hanya bila perlu: ufw allow <port>/tcp.
8. Uji lokal: curl -sS -m 10 -x socks5://127.0.0.1:<port> https://ifconfig.me.
9. Uji dari host lain bila proxy untuk publik, bandingkan IP keluar dengan IP asli.
10. Catat port, skema, dan hasil uji; jangan tinggalkan listener terbuka tanpa auth.

## Gagal
| Gejala | Fix |
|---|---|
| start gagal, exit 203 | Path ExecStart salah atau binary tidak executable; perbaiki path dan chmod |
| curl connection refused | Service mati atau port beda; cocokkan dengan output ss -lntp |
| curl timeout | Bind ke 127.0.0.1 padahal diakses luar; ubah ke 0.0.0.0 |
| Balasan terpotong | Tambah -sS -m, baca journalctl untuk error asli |
| Proxy hidup tapi IP keluar sama | Skema curl salah (http vs socks5); sesuaikan dengan tipe listener |

## Verifikasi

- `systemctl cat gost` menampilkan `ExecStart` dengan skema dan port eksplisit, `User=` non-root, dan `systemctl is-active gost` = `active`.
- `ss -lntp | grep -w <port>` menunjukkan satu listener milik `gost`, bukan proses lain.
- `curl -sS -m 10 -x socks5h://127.0.0.1:<port> https://ifconfig.me` mengembalikan IP; bandingkan dengan `curl -sS https://ifconfig.me` tanpa proxy — keduanya harus beda.
- Kontrol negatif: `systemctl stop gost` lalu ulangi curl → wajib gagal (`exit 7`), bukan diam-diam lewat IP asli.
- `journalctl -u gost -n 50` memuat baris listen dan tidak mencetak kredensial.

## Sumber diperiksa

- `https://v3.gost.run/en/getting-started/configuration-overview` — gost.yml/gost.json dicari di cwd, `/etc/gost/`, `$HOME/gost/`; `-C`/`-L` memilih mode konfigurasi (dibuka 2026-12-21).
- `https://github.com/go-gost/gost` — repositori resmi, lisensi MIT (dibuka 2026-12-21).
