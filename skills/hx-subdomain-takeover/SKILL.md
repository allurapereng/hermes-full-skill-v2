---
name: hx-subdomain-takeover
description: 'Use when CNAME menggantung bisa diambil alih (takeover).'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [subdomain-takeover, dns, cname, dangling-dns, recon]
triggers: [cname menggantung, takeover subdomain, dangling dns]
dependencies: [dig, curl, getent]
metadata:
  hermes:
    category: security
    tags: [subdomain-takeover, dns, cname, dangling-dns, recon]
    related_skills: [hx-dork-mesin-banyak, hx-peta-permukaan-target]
---

# Deteksi subdomain takeover (CNAME menggantung)

Takeover terjadi bila sebuah CNAME menunjuk layanan yang **sudah dilepas** (GitHub Pages, S3, Heroku,
Surge, Netlify, Vercel) sehingga siapa pun bisa mendaftar nama itu dan menyajikan isi sendiri di domain
korban. Bukti sah = NXDOMAIN pada CNAME target **dan** respons layanan yang khas.
Dampaknya luas: cookie berlingkup `.domain` induk ikut terkirim ke subdomain yang diambil alih, CSP wildcard
`*.domain` tertembus, OAuth/SSO yang memakai subdomain sebagai redirect URI sah bisa dibajak, dan penerbitan
sertifikat TLS lewat validasi HTTP/email bisa disalahgunakan.

Sifat scan: **pasif dulu (DNS saja)**, aktif hanya bila membuka URL untuk memastikan respons. Rate limit:
DNS 1 query/detik, HTTP 1 request/2 detik.

## When to use

- Recon subdomain menghasilkan CNAME ke layanan pihak ketiga.
- Perlu memastikan domain milik organisasi bisa dibajak tanpa menyentuh server korban.
- Membedakan takeover nyata dari CNAME sehat (target masih diklaim).

Bukan untuk: menemukan subdomain dari nol (itu enum), atau menembak payload injeksi.

## Prasyarat

- Daftar host dari recon pasif (`crt.sh`, `hackertarget`) — jangan pindai paksa.
- `dig`/`host` dan `curl` tersedia (`dig -v` untuk versi; `apt install dnsutils curl` bila belum).

## Prosedur

1. Ambil kandidat host, lalu periksa CNAME-nya satu per satu:
```bash
for h in www blog status cdn; do echo "== $h.$D"; dig +short CNAME "$h.$D"; sleep 1; done
```
2. Kirim setiap CNAME ke daftar sidik layanan (siapa pemiliknya):
```bash
dig +short CNAME "$H.$D" | tee /tmp/cname.txt
grep -Ei 'github\.io|s3|amazonaws|herokuapp|surge\.sh|netlify\.app|vercel\.app|azurewebsites' /tmp/cname.txt
```
3. Uji klaim: CNAME target harus **NXDOMAIN** atau respons "tidak ada aplikasi di sini":
```bash
getent hosts "$(cat /tmp/cname.txt)" || echo "NXDOMAIN"
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" -m 15 "https://$H.$D"; sleep 2
```
4. Cocokkan halaman dengan pesan khas per layanan (lihat `references/sidik-layanan.md`). 404 berisi
   `There isn't a GitHub Pages site here` = kandidat kuat.
4b. Cek juga delegasi NS yang menggantung (jenis dangling lain, lebih jarang):
```bash
dig +short NS "$H.$D"; dig +short NS "$H.$D" | while read ns; do getent hosts "$ns" >/dev/null || echo "NS mati: $ns"; done
```
5. Untuk kandidat kuat, buktikan dengan mengambil nama di layanan (cukup daftar, jangan unggah isi):
```bash
# GitHub Pages: buat repo <user>.github.io atau klaim lewat pengaturan Pages
curl -s -o /dev/null -w "%{http_code}\n" "https://github.com/$(cat /tmp/cname.txt | cut -d. -f1)" 
```
6. Catat pasangan `host → CNAME → layanan → status klaim` dalam tabel; tandai hijau hanya bila NXDOMAIN
   dan pesan khas keduanya terlihat.

## Kriteria bukti

- CNAME target `getent hosts` kosong (NXDOMAIN) tercetak di log.
- Respons HTTP memuat kalimat khas layanan (bukan halaman normal).
- Setelah diklaim: `curl` halaman itu menampilkan isi milik kita, `dig` tetap sama.
- Host yang CNAME-nya masih diklaim layanan = **bukan** takeover, jangan dilaporkan.

## Jebakan

- `dig` mengembalikan CNAME ganda (rantai) — resolusi sampai ujung, jangan berhenti di hop pertama.
- Halaman 403/503 dari CDN bukan tanda takeover; yang menentukan adalah pernyataan "tidak ada situs".
- Wildcard `*.domain` membuat semua subdomain tampak hidup — cek `dig +short CNAME acak.domain`.
- Cloudflare "proxied" menyembunyikan CNAME nyata; baca lewat `dig @1.1.1.1` atau riwayat DNS.
- Mengklaim lebih dari satu layanan sekaligus menyulitkan pembuktian — satu kandidat, satu klaim.

## Guardrail

- Pasif dulu (DNS); HTTP hanya untuk memastikan respons, 1 request/2 detik, hanya ke host dalam scope.
- Klaim nama hanya sebatas membuktikan kepemilikan (halaman penanda), tidak mengunggah konten berbahaya atau meniru brand.
- Tidak mengambil alih lalu menahan aset; setelah bukti, serahkan ke pemilik dan lepaskan klaim.
- Wildcard DNS diuji dengan nama acak sebelum menyimpulkan ada takeover.

## Verifikasi

- Ulangi `dig` dua kali; CNAME harus sama, bukan fluktuatif.
- Uji kasus salah: pakai subdomain dengan CNAME sehat (mis. ke `github.io` aktif) — harus tidak ditandai.
- Bandingkan `getent hosts` sebelum dan sesudah klaim; harus berubah dari kosong ke terisi.
- Simpan 3 baris bukti (CNAME, status NXDOMAIN, kalimat khas) di laporan.

## Rujukan

- `references/sidik-layanan.md` — kalimat khas per layanan.
- `references/dorks.md` — dork enum + CNAME yang relevan (≤25 baris).
- `provenance.md` — sumber dan perubahan.

## Sumber diperiksa

- `https://cheatsheetseries.owasp.org/cheatsheets/Subdomain_Takeover_Prevention_Cheat_Sheet.html` — mekanisme CNAME menggantung dan dampak: cookie domain induk, CSP wildcard, OAuth redirect URI, sertifikat TLS (dibuka 2026-12-21).
- `https://raw.githubusercontent.com/EdOverflow/can-i-take-over-xyz/master/README.md` — daftar layanan yang dapat diambil alih + pesan khasnya; peringatan bahwa laporan dangling DNS bisa diterima tanpa kompromi (dibuka 2026-12-21).
