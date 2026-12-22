---
name: email-security
description: "Use when analyzing phishing mail and DMARC failures."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, email, phishing, dmarc, spf, dkim, bec]
triggers:
  - "analisa email phishing"
  - "cek spf dkim dmarc"
  - "review kebijakan email tenant"
dependencies: [dig, python3, oletools, tshark]
metadata:
  hermes:
    category: security
    tags: [email, phishing, authentication, tenant-hardening]
    related_skills: [malware-analysis, threat-hunting, identity-federation]
---

# Email Security & Phishing Analysis

Membedah sampel email (header, URL, lampiran) dan menilai konfigurasi autentikasi domain serta
kebijakan anti-phishing tenant. Output yang diharapkan: IOC yang bisa dipakai deteksi, kesimpulan
SPF/DKIM/DMARC yang benar, dan rekomendasi yang bisa dieksekusi admin.

## When to use

- Ada laporan phishing dari pengguna dan perlu triase: spoof atau bukan, payload apa, siapa targetnya.
- Perlu audit SPF/DKIM/DMARC sebuah domain atau subdomain (sendiri atau klien berizin).
- Review kebijakan Microsoft 365 / Google Workspace: preset anti-phishing, impersonation, safe links.
- Bukan untuk: mengirim phishing uji ke pengguna nyata tanpa persetujuan (itu program security awareness
  terpisah); reverse engineering malware lampiran (pakai `malware-analysis`); audit kode aplikasi webmail.

## Pagar & batas

- Hanya buka URL/lampiran di sandbox atau mesin analisis terisolasi; jangan pernah dari workstation
  pribadi. Redaksi data pribadi sebelum sampel diunggah ke layanan publik.
- Jangan menyebarkan ulang sampel ke pengguna lain (aturan "no re-delivery").
- Saat menguji DMARC/SPF domain klien: kirim hanya dari server uji yang diizinkan dan ke alamat uji milik
  klien, bukan ke pelanggan.
- Redaksi alamat penerima dan token/URL unik sebelum berbagi laporan.

## Langkah kerja

1. **Ambil header asli.** Dari klien: "View source"/"Show original". Simpan `.eml`; jangan menyalin
   tampilan ringkas yang membuang header.
2. **Baca Received dari bawah ke atas.** Hop paling bawah = server pengirim pertama. Cocokkan
   `From`, `Return-Path`, `Reply-To`, dan `Received` SPF. Selisih domain adalah sinyal spoof/BEC.
3. **Verifikasi autentikasi.** Cek header `Authentication-Results` (pastikan `authserv-id` adalah tepi
   email milikmu/klien, bukan header kiriman penyerang). Periksa `spf=`, `dkim=`, `dmarc=`; lalu
   verifikasi independen dengan `dig`.
4. **Periksa DMARC domain pengirim.** `_dmarc.<domain>` → `v=DMARC1; p=...; sp=...; rua=...; pct=...`.
   `p=none` hanya monitoring; alignment strict/relaxed menentukan apakah subdomain party lolos.
5. **Bedah isi.** Ekstrak URL (rendah ke `href` sebenarnya), periksa punycode/homoglyph, redirect
   berlapis, dan `reply-to` berbeda. Untuk lampiran: hash → `olevba`/`pdfid`/`yara` di sandbox.
6. **Tenant control plane.** Bandingkan dengan rekomendasi Microsoft (preset Standard/Strict):
   anti-phishing threshold, impersonation protection untuk domain/ nama eksekutif, Safe Links/Attachment,
   DMARC enforcement, external sender tag, MFA dan persetujuan aplikasi OAuth.
7. **Hasilkan artefak.** IOC (domain, IP, hash, URL, pola subject), kesimpulan (confirmed phishing /
   legitimate / inconclusive), deteksi (Sigma/YARA/query), dan daftar perbaikan.

## Contoh

```bash
# 1) cek DMARC, SPF, DKIM (pilih selector dari header DKIM-Signature: s=...)
dig +short TXT _dmarc.example.com
dig +short TXT example.com
dig +short TXT selector1._domainkey.example.com

# 2) ringkas hop Received (bawah ke atas) dari .eml
python3 - <<'PY'
import email, sys
m = email.message_from_file(open("/tmp/sample.eml"))
hops = m.get_all("Received") or []
for i, h in enumerate(reversed(hops), 1):
    print(i, " ".join(h.split()))
print("From:", m["From"], "| Return-Path:", m["Return-Path"])
print("Auth:", (m.get("Authentication-Results") or "")[:300])
PY

# 3) lampiran: hash + deteksi statis
sha256sum /tmp/attach.bin
olevba --decode /tmp/attach.bin | head -40
```

## Edge case

- **Mailing list / forwarder:** SPF gagal karena pengirim asli tidak di route; DMARC bisa tetap lolos
  lewat DKIM (jika tidak dimodifikasi). Jangan langsung label spoof; cek ARC.
- **Header `Authentication-Results` palsu:** penyerang bisa menambahkan header itu sendiri. Hanya percaya
  nilai dari `authserv-id` tepi yang dikenal.
- **DMARC di subdomain:** `sp=` mengatur subdomain; tanpa `sp=`, untuk `p=reject` default subdomain
  mewarisi reject. Pastikan juga tidak ada `pct=0`.
- **CNAME di `_dmarc`:** tidak sah menurut spesifikasi; resolver bisa mengembalikan data tapi penerima
  bisa mengabaikannya. Sarankan TXT langsung.
- **Lookalike domain:** IDN/punycode dan karakter mirip (rn vs m). Periksa juga `Message-ID` dan
  infrastruktur (ASN, MX) yang sama dengan kampanye lain.
- **Preset M365 vs kebijakan kustom:** preset bisa menimpa aturan kustom; catat aturan mana yang aktif
  dan tanggal perubahan.

## Kriteria selesai

- [ ] `.eml` asli tersimpan; hop Received dibaca dari bawah ke atas dan konsisten.
- [ ] SPF/DKIM/DMARC diverifikasi dengan `dig`, bukan hanya dari klaim header.
- [ ] IOC terdaftar (domain/URL/hash/IP) dan dapat dipakai aturan deteksi.
- [ ] Lampiran dianalisis di sandbox; tidak ada eksekusi di host analis.
- [ ] Rekomendasi tenant konkret (preset, impersonation, DMARC `p=reject`, MFA).
- [ ] Data pribadi diredaksi.

## Sumber

- DMARC.org — Overview: https://dmarc.org/overview/ (dibuka 2026-12-21) — alasan SPF/DKIM saja tidak
  cukup, kebutuhan alignment dan pelaporan.
- Microsoft Learn — Recommended settings for EOP/Defender for Office 365:
  https://learn.microsoft.com/en-us/defender-office-365/recommended-settings-for-eop-and-office365
  (dibuka 2026-12-21) — level Standard/Strict dan Preset security policies.
- SudoSecurity — Read Received: Bottom-Up: https://sudosecurity.org/learn/email-security-infrastructure/received-chain-analysis
  (dicari 2026-12-21).
- Checklist internal: `references/email-auth-checklist.md`.
