---
name: domain-intel
description: "Use when passive recon of DNS, certs, WHOIS, subdomains."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, osint, dns, whois, tls, subdomains, passive-recon]
triggers: ["find subdomains of", "who registered this domain", "when does the SSL cert expire", "check DNS records", "is this domain available"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Domain Intelligence — Passive OSINT

Rekon domain pasif memakai Python stdlib saja. Tanpa dependensi, tanpa API key.
Skrip: `scripts/domain_intel.py` (keluaran JSON).

## When to use

- "Find subdomains of X" / "Who registered this domain?" / "When does the SSL cert expire?"
- "Check DNS records (A/AAAA/MX/NS/TXT/CNAME)" atau "is this domain available?"
- Butuh data infrastruktur domain (bukan konten halaman) untuk riset/OSINT.

**Bukan untuk:** "apa isi situs ini" (`web_extract`); "apakah situs ini aman"
(`web_search` untuk reputasi); cek URL hidup-mati sederhana (`curl -I`); port
scanning atau uji kerentanan (di luar cakupan, dan aktif).

## Langkah kerja

1. Jalankan perintah yang sesuai (semua pasif kecuali `ssl` yang membuka TCP 443):
   ```bash
   python SKILL_DIR/scripts/domain_intel.py subdomains example.com   # crt.sh CT logs
   python SKILL_DIR/scripts/domain_intel.py ssl example.com          # expiry, SAN, issuer
   python SKILL_DIR/scripts/domain_intel.py whois example.com        # registrar, tanggal
   python SKILL_DIR/scripts/domain_intel.py dns example.com          # A/AAAA/MX/NS/TXT/CNAME
   python SKILL_DIR/scripts/domain_intel.py available coolstartup.io
   python SKILL_DIR/scripts/domain_intel.py bulk a.com b.com --checks ssl,dns
   ```
   `SKILL_DIR` = direktori berisi SKILL.md ini.
2. Jika butuh subdomain lebih cepat atau arah IP→domain, pakai `crt.name` dan
   reverse-IP (PTR + hackertarget + OTX + RapidDNS) sesuai
   `references/passive-recon-sources.md`.
3. Untuk CNAME + status dangling (bahan takeover):
   `python scripts/doh_cname.py <berkas-host> [--fingerprint]` (DoH JSON Cloudflare).
4. Baca keluaran JSON; laporkan sumber data dan waktu Query bila relevan.

## Contoh

| Command | Isi | Sumber |
|---|---|---|
| `subdomains` | subdomain dari log CT | crt.sh (HTTPS) |
| `ssl` | detail sertifikat TLS | TCP:443 ke target |
| `whois` | registrar, tanggal, nameserver | WHOIS TCP:43 |
| `dns` | record DNS | System DNS + Google DoH |
| `available` | status registrasi (heuristik) | DNS + WHOIS + SSL |
| `bulk` | banyak domain, banyak cek | gabungan di atas |

## Edge case

- **crt.sh lambat** untuk domain populer (ribuan sertifikat) → batasi waktu atau pakai
  `crt.name`.
- **WHOIS TCP:43 diblokir** → jelaskan; jangan pindah ke port scanning.
- **Redaksi GDPR** → data registrant kosong adalah normal, bukan kegagalan.
- **`ssl.getpeercert()` mengembalikan `{}`** saat `CERT_NONE` → decode DER via
  `ssl._ssl._test_decode_cert` (lihat `references/passive-recon-sources.md`).
- **Reverse-IP untuk alamat privat/loopback** → buang, hasilnya sampah.
- **Cek ketersediaan** hanya heuristik 3 sinyal, bukan otoritas registrar.

## Guardrail

- Hanya pasif; JANGAN port scan, brute-force, atau uji exploit.
- Hormati target: ini untuk riset/OSINT sah, bukan penyerangan.
- JANGAN menyimpulkan "domain tersedia" sebagai fakta tanpa verifikasi registrar.
- JANGAN menyimpan data pribadi registrant melebihi kebutuhan laporan.

## Kriteria selesai

- Setiap jawaban menyebut sumber data (crt.sh/WHOIS/DoH/TLS) dan nilai mentah.
- Untuk subdomain: jumlah dan contoh; untuk SSL: tanggal kedaluwarsa.
- Tidak ada operasi aktif selain koneksi TLS yang diminta.

## Sumber

- https://www.rfc-editor.org/rfc/rfc9082.html (RDAP query format)
- https://hackertarget.com/find-dns-host-records/ (host search)
- https://api.hackertarget.com/hostsearch/?q=google.com
- https://crt.sh/ (Certificate Transparency)

## Rujukan

- `references/passive-recon-sources.md`
- `scripts/domain_intel.py`, `scripts/doh_cname.py`
