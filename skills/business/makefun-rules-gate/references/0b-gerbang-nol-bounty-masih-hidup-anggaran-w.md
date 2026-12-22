# 0b. Gerbang nol: bounty masih hidup + anggaran waktu

## 0b. Gerbang nol: bounty masih hidup + anggaran waktu

Dijalankan **sebelum satu baris karya dibuat**. Dua kegagalan yang paling mahal bukan gate teknis,
melainkan membangun karya untuk bounty yang sudah mati atau yang waktunya tidak cukup.

**A. Bounty masih hidup**

```bash
curl -sS "https://make.fun/api/competitions/<slug>" | python3 -c "import json,sys;c=json.load(sys.stdin);print(c.get('status'),c.get('deadline'))"
curl -sS -o /dev/null -w '%{http_code}\n' "https://make.fun/c/<slug>/kit"     # 404 = mati/dicabut
```

Tanda mati: `status` bukan `open` · endpoint membalas `no competition` · `/c/<slug>/kit` 404 ·
`/bounty/<slug>` 404 · submit membalas **409 "Competition is not taking entries"** (house mencabutnya,
bukan gate kita yang gagal). Bounty yang dicabut tetap tampil di feed/notifikasi lama — **cek per slug,
jangan percaya daftar**. Kalau sudah 409: hentikan, jangan menulis laporan bahwa karya "siap"; simpan
asetnya sebagai senjata untuk bounty sejenis dan sebut angkanya.

**B. Anggaran waktu**

Bandingkan sisa waktu (UTC sekarang → `deadline`) dengan waktu kerja nyata per kelas: satu-baris ±5 mnt ·
gambar 1 file (5 varian + pilih + gate + submit) ±20–30 mnt · berita-gambar (panen + 13 ilustrasi +
render + gate) ±45–60 mnt · game/situs/dashboard ±60 mnt ke atas · code bounty (baca spec, program, uji
reference, gate) ±30–60 mnt.

Aturan: **sisa < anggaran = jangan mulai** (atau mulai sambil menyatakan risikonya). Deadline lewat =
karya senilai apa pun tidak terkirim — dua entri hangus karena ini, bukan karena gate. Untuk bounty yang
sisa <30 menit, pilih kelas satu-baris/teks, bukan code bounty atau berita-gambar.

**C. Biaya entri dibaca SEBELUM membangun.** `GET /api/competitions/<slug>` memuat
`entry_fee_usd` (juga terlihat di `feed.json`). Fee $1–1,5 tersebar di banyak bounty kecil,
dan wallet Solana akun kita bisa 0 SOL/0 USDC: membangun dulu lalu ditolak submit dengan
`charges an entry fee of $X, not paid by this account` = seluruh sesi kerja hangus tanpa
nilai. Urutan gerbang nol: `entry_fee_usd == 0` → kuota bounty (`status --competition`) →
baru mulai membangun.

