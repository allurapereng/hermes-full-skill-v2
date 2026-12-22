---
name: tailnet-remote-access
description: 'Use when mesin tailnet 100.x tidak terjangkau.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [devops, tailscale, tailnet, remote-access, ssh]
triggers:
  - tailscale status
  - BackendState NeedsLogin
  - tailscale ping
  - remote ke 100.x
dependencies:
  - tailscale
  - bash
metadata:
  hermes:
    category: devops
---

# Remote ke mesin tailnet (Tailscale) — status, login, probe

## When to use

- Operator menunjuk mesin tailnet (`100.x.y.z`) dan minta "remote ke sana" / "pastikan bisa akses".
- Perintah ke mesin lain (Muse, kantor, CCTV) tidak berbalas padahal sebelumnya tersambung.
- `tailscale ping` gagal, atau `tailscale status` tidak menampilkan peer.

Bukan untuk: membangun tunnel baru dari nol atau VPN site-to-site (pakai `tailscale` untuk setup
connector), atau kasus di mana mesin tujuan memang tidak punya port masuk — untuk itu lompat ke
bagian "tanpa pintu" dan `agent-bridge-queue`.

## Urutan diagnosis (jangan lompat ke SSH)

```bash
tailscale status 2>&1 | head            # "Logged out." / peer list
tailscale status --json | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('BackendState'), d.get('AuthURL'))"
```

- `BackendState: NeedsLogin` (atau stdout `Logged out.`) = kunci node hilang/kadaluwarsa. TIDAK ada
  perintah non-interaktif yang memulihkannya tanpa auth key milik operator; jangan coba-coba
  `tailscale up --authkey` dengan kunci karangan.
- Ambil URL login: jalankan `tailscale up --accept-routes` di latar, URL tercetak di log/`AuthURL`:
  `https://login.tailscale.com/a/…` (berlaku ~15–30 menit). Kirim URL itu ke operator — hanya
  pemilik akun yang bisa mengklik. Siapkan `tailscale up` yang masih menunggu agar klik langsung
  menyambungkan.
- Setelah klik, verifikasi `BackendState == Running` DAN `tailscale ip -4` mengembalikan `100.x`;
  baru lanjut probe. `tailscale up --force-reauth` memaksa login ulang bila state lama macet.

## Probe mesin tujuan (setelah tailnet hidup)

```bash
tailscale ping <100.x>                   # 'pong from …' = jalur tailnet hidup
ping -c 3 -W 3 <100.x>
for p in 22 80 443 3389 8080 8000 11434 5000; do timeout 3 bash -c "echo > /dev/tcp/<100.x>/$p" 2>/dev/null && echo open $p; done
ssh -o BatchMode=yes -o ConnectTimeout=8 root@<100.x> 'uname -a; id'
```

- Port `11434` = Ollama, `8080` = panel web, `3389` = RDP Windows — laporkan yang terbuka, jangan
  menebak OS.
- `ssh` tanpa kunci terdaftar = butuh kunci/otorisasi tambahan; jangan lampirkan sandi di chat.

## Penjaga otomatis (agar operator tak perlu bilang "sudah klik")

Jalankan `scripts/jaga_tailnet.sh <ip-tujuan> [port,port,…]` di latar (`persist_on_release`): skrip
menunggu sampai `BackendState == Running`, lalu ping, pindai port, coba SSH, dan mencetak ringkasan
ke stdout — antrekan hasilnya ke chat dengan notifier yang sudah ada (jangan menanam token bot di
dalam skrip skill; pemindai keamanan menolak skrip yang membaca token lalu memanggil URL).

## Bila tujuan tidak membuka port apa pun (mesin "tanpa pintu")

Gejala khas: peer `Online: True`, ICMP `ping` tembus (TTL 64 → keluarga Linux/Unix/HP), tetapi
pindai TCP penuh kosong. Jangan mengulang `ssh` atau menawarkan baris `systemctl enable ssh`
berkali-kali; itu bukan bug VPS.

1. **Pastikan pindaian menyeluruh sekali**, bukan hanya daftar port umum: `python3` socket +
   `ThreadPoolExecutor(400)`, timeout 0,7 dtk, rentang 1–20000. Laporkan "0 port terbuka di
   1..20000" sebagai fakta, bukan dugaan.
2. **`tailscale ping` timeout BUKAN berarti jalur mati** — kalau `ping` biasa ke IP tailnet tembus,
   jalur data hidup; `tailscale ping` bisa gagal karena peer tidak menjawab disco. Jangan
   menyimpulkan "tidak tersambung" dari satu perintah itu.
3. **`OS` kosong di JSON peer** = indikasi klien non-desktop (HP) atau klien lama; jangan menebak
   Windows dari ketiadaan port 3389. Laporkan ketidakpastiannya.
4. **Solusi tanpa membuka mesin: agen seberang menarik keluar (outbound).** Pasang peti surat HTTPS
   di VPS yang bisa diakses agen itu — resep lengkapnya di `agent-bridge-queue` bagian "Agen
   seberang TANPA port masuk — peti surat HTTPS (tarik keluar)": nginx `/bridge/` di blok 443 +
   endpoint `inbox/klaim/jawab` + skrip penarik yang dijadwalkan cron di sisinya. Ini menggantikan
   SSH sepenuhnya untuk kelas tugas "kirim perintah, terima jawaban".
5. **Penjaga port 22 tidak perlu diulang berkali-kali** bila operator sudah menyatakan tidak ada
   pintu yang terbuka: hentikan atau turunkan ke cek jarang, dan pindahkan tenaga ke jalur outbound.

## Pitfalls

- **`tailscale status` bisa bilang "Logged out" sementara daemon tetap active** — yang salah state
  node, bukan service; restart daemon tidak menolong, butuh login ulang.
- **Jangan mengklaim bisa remote sebelum `BackendState: Running` + ping berhasil.** Melaporkan
  "sudah tersambung" dari config lama membuat operator menunggu perintah yang tak pernah sampai.
- **Satu akun tailnet bisa punya banyak mesin; IP 100.x tetap, nama bisa berubah** — cocokkan
  dengan IP yang disebut operator, bukan nama host.
- **Kunci node hilang tanpa sebab jelas setelah upgrade/reboot** (state file menyusut jadi beberapa
  byte). Sarankan operator menyimpan auth key sekali-pakai (reusable=false) atau mendaftarkan ulang
  lewat URL yang kau kirim.
- **`tailscale up` tanpa flag bisa mengubah setelan sebelumnya** (accept-routes, exit-node): catat
  `tailscale debug prefs` sebelum mengubah bila operator memakai setelan khusus.

## Verifikasi

- `tailscale status --json` menunjukkan `BackendState` `Running` (bukan `NeedsLogin`).
- `tailscale ip -4` mengembalikan `100.x` yang sama dengan yang disebut operator.
- `tailscale ping <100.x>` sekurangnya satu kali "pong", atau `ping` biasa tembus — sebut metode
  yang berhasil, jangan menggeneralisasi.
- Satu kasus salah: IP yang tidak ada di tailnet harus gagal jelas, bukan ditunggu tanpa batas.

## Kriteria selesai

- [ ] Status node dan IP diverifikasi lewat perintah, bukan dari ingatan.
- [ ] Bila login diperlukan: URL dikirim ke operator dan `Running` dicek setelah diklik.
- [ ] Port/SSH yang dilaporkan berasal dari probe nyata.
- [ ] Tidak ada klaim "tersambung" tanpa `BackendState: Running`.

## Sumber

- https://tailscale.com/docs/reference/tailscale-cli/up — `tailscale up`, `--login-server`, `--force-reauth`, `--accept-routes`.
- https://tailscale.com/docs/reference/tailscale-cli — status/ping/ip dan flag-nya.
- https://tailscale.com/docs/features/tailscale-ssh — SSH lewat tailnet.
- https://github.com/tailscale/tailscale/blob/v1.106.7/cmd/tailscale/cli/status.go — sumber field JSON `BackendState`/`AuthURL` (dibuka 2026-12-21).

## Referensi

- `scripts/jaga_tailnet.sh` — penjaga latar: tunggu Running → ping → pindai port → SSH.
- `agent-bridge-queue` — pola peti surat HTTPS untuk mesin tanpa port masuk.
