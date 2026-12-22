---
name: pinggy-tunnel
description: 'Use when exposing a local port publicly via SSH.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, tunnel, ssh, pinggy, webhook]
triggers:
  - pinggy
  - public URL for localhost
  - expose local port
  - webhook callback
dependencies:
  - openssh-client
  - curl
metadata:
  hermes:
    category: devops
---

# Pinggy tunnel — URL publik tanpa daemon

Meneruskan port lokal ke internet lewat SSH reverse tunnel. Tidak ada binary yang
diinstal: klien `ssh` standar terhubung ke `a.pinggy.io:443` (HTTP) atau
`tcp@free.pinggy.io` (TCP), lalu Pinggy memberi URL `*.pinggy.link`.
Free tier: tunnel 60 menit, subdomain acak, tanpa daftar. Pro: token di username.

## When to use

- Perlu URL publik untuk dev server, dashboard, MCP server, atau Ollama/vLLM lokal.
- Menerima webhook callback (Stripe, GitHub, Discord) saat mengerjakan tugas lokal.
- Host punya `ssh` tetapi tidak ada `cloudflared`/`ngrok` dan menambahkannya berlebihan.
- Butuh tunnel TCP ke port non-HTTP (SSH 22, database lab, game server).

Bukan untuk: tunnel permanen produksi (pakai reverse proxy + TLS + domain sendiri),
expose layanan tanpa autentikasi ke internet, atau melewati kebijakan jaringan target.

## Langkah kerja

1. Pastikan layanan lokal sudah hidup: `curl -sI http://127.0.0.1:8000 | head -1`.
2. Jalankan tunnel HTTP: `ssh -p 443 -R0:localhost:8000 a.pinggy.io`
   atau TCP: `ssh -p 443 -R0:localhost:22 tcp@free.pinggy.io`.
3. Ambil URL dari output (`https://xxxxx.a.pinggy.io` / `tcp://xxx.pinggy.link:11223`).
4. Tambahkan kontrol akses lewat keyword di username (dipisah `+`, kutip seluruh argumen):
   `"b:user:pass+co+x:https+a.pinggy.io"`.
5. Untuk Pro: `ssh -p 443 -R0:localhost:8000 <token>+http@pro.pinggy.io`.
6. Uji dari luar: `curl -sI "$URL/" | head -1` harus 200 (bukan 502).
7. Saat selesai: matikan ssh tunnel; URL mati. Free URL berubah setiap reconnect.

Tabel keyword akses:

| Keyword | Efek |
|---|---|
| `b:user:pass` | HTTP Basic auth |
| `k:token` | `Authorization: Bearer <token>` |
| `w:CIDR` | whitelist IP (bisa diulang) |
| `co` | tambah `Access-Control-Allow-Origin: *` |
| `x:https` | paksa redirect HTTP→HTTPS |
| `a:Name:Value` / `u:Name:Value` / `r:Name` | tambah/ubah/hapus header |
| `qr` | cetak QR URL |

Web debugger (mirror traffic ke localhost:4300):

```bash
ssh -p 443 -L4300:localhost:4300 -R0:localhost:8000 a.pinggy.io
# lalu buka http://localhost:4300
```

Verifikasi end-to-end:

```bash
python -m http.server 18000 --bind 127.0.0.1 >/tmp/origin.log 2>&1 & ORIGIN_PID=$!
nohup ssh -p 443 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -R0:localhost:18000 a.pinggy.io >/tmp/pinggy-verify.log 2>&1 & SSH_PID=$!
sleep 5
URL=$(grep -oE 'https://[a-z0-9-]+\.pinggy\.link' /tmp/pinggy-verify.log | head -1)
echo "$URL"; curl -sI "$URL/" | head -1
kill "$SSH_PID" "$ORIGIN_PID"
```

## Edge case

- **502 setelah URL muncul**: origin belum listening atau bind ke `::1` sementara tunnel ke `127.0.0.1`.
- **Tunnel putus di menit 60**: batas free tier; pakai token Pro atau `autossh`/loop dengan URL baru.
- **URL berubah tiap reconnect**: jangan hardcode di webhook; ambil dari log tiap kali.
- **Host key prompt**: `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null` untuk skrip non-interaktif.
- **`Permission denied` / kena rate**: terlalu banyak tunnel dari satu IP; tunggu, atau pakai token.
- **HTTPS ke origin HTTP**: minta `x:https`; untuk origin HTTPS pakai opsi `tls` sesuai dokumentasi.
- **Profil SSH `ProxyCommand`** dihost: `ssh -F /dev/null -p 443 ...` untuk melewati config yang mengganggu.

## Guardrail

- Jangan expose panel admin/dashboard tanpa `b:` atau `k:` — URL publik bisa dipindai bot dalam menit.
- Jangan kirim kredensial lewat URL; keyword auth terlihat di proses lokal dan log.
- Jangan pakai tunnel untuk memindahkan data pribadi; trafik melewati pihak ketiga.
- Jangan biarkan tunnel hidup setelah tugas selesai; cek `pgrep -af pinggy` dan matikan.

## Kriteria selesai

- [ ] Origin lokal merespons sebelum tunnel dimulai.
- [ ] URL publik didapat dari output, bukan ditebak.
- [ ] `curl -sI` dari luar memberi status yang diharapkan (200/401 sesuai gate).
- [ ] Tunnel dimatikan dan URL tidak lagi merespons.

## Sumber

- https://pinggy.io/docs/http_tunnels/
- https://pinggy.io/docs/guides/ssh_linux
- https://pinggy.io/docs/tcp_tunnels/index.md
- https://pinggy.io/help

Referensi lokal: `references/procedure-start-a-tunnel-and-get-the-url.md`, `references/pitfalls.md`,
`references/recipes.md`, `references/quick-reference.md`.
