---
name: impeccable
description: 'Use when running impeccable detect on a UI.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, impeccable, detector, audit, cli]
triggers: ["impeccable", "cek anti-pattern desain", "audit UI otomatis", "design lint"]
dependencies: ["node >= 18", "npx"]
metadata:
  hermes:
    category: creative
---

# Impeccable — disiplin desain yang bisa dijalankan

Impeccable adalah design language untuk coding agent: satu skill dengan 23 sub-command
(`init`, `craft`, `shape`, `critique`, `audit`, `polish`, `bolder`, `quieter`, `distill`,
`harden`, `onboard`, `animate`, `colorize`, `typeset`, `layout`, `delight`, `overdrive`,
`clarify`, `adapt`, `optimize`, `extract`, `document`, `live`) plus detector deterministik
61 aturan yang tidak butuh LLM/API key. Direktori ini adalah katalog; bundel aslinya di
[github.com/pbakaus/impeccable](https://github.com/pbakaus/impeccable).

## When to use

- Ada UI yang harus diaudit cepat: kontras rendah, teks meluap, pola "AI design" (font dipakai
  semua orang, gradient ungu, kartu bersarang, easing bounce).
- Mau memoles/mengarahkan ulang desain sebelum rilis, atau menulis aturan desain proyek.
- Brief minta "cek dengan impeccable" atau "jalankan /impeccable".

Bukan untuk: menggenerasi aset gambar (`image-edit-arsenal`), membangun komponen React baru
(`frontend-patterns`), atau sebagai pengganti uji aksesibilitas manual.

## Pasang

```bash
# skill untuk coding agent (Claude Code, Codex, dll.)
hermes skills install impeccable        # bundel Hermes-native dari repo upstream
# atau CLI global:
npx impeccable@latest install
npx impeccable@latest check             # ada versi baru?
npx impeccable@latest context           # cetak konteks desain proyek untuk agent
```

Di Claude Code panggil `/impeccable`, di Codex `$impeccable`. Tanpa akun.

## Langkah kerja

1. **Scan dulu, jangan menebak.** Dari folder proyek:
   ```bash
   npx impeccable@latest detect src/
   npx impeccable@latest detect src/components/Card.tsx
   npx impeccable@latest detect http://localhost:3000
   ```
   Scan source memeriksa kode+CSS; scan URL membuka halaman di browser (butuh layout ter-render)
   untuk masalah yang hanya muncul setelah render.
2. **Baca temuan sebagai rule + lokasi + alasan**, mis. `gradient-text` di baris 3
   (`background-clip: text + gradient`) menyarankan warna teks solid. Tentukan apakah gradient
   punya fungsi; kalau tidak, perbaiki.
3. **Perbaiki terarah** dengan sub-command yang cocok: `critique` (diagnosis), `polish` (detail),
   `typeset`/`colorize`/`layout` (dimensi tertentu), `harden` (a11y), `distill`/`quieter`
   (kurangi), `bolder`/`delight` (tambah karakter), `document` (catat keputusan).
4. **Kelola ignore dengan sadar**: `npx impeccable@latest ignores` — hanya untuk rule yang
   memang tidak berlaku, bukan untuk membungkam temuan.
5. **Ulangi scan** sampai temuan yang tersisa adalah keputusan yang bisa dijelaskan, bukan
   kelalaian. Bandingkan hasil sebelum/sesudah.
6. **Uji di browser** untuk temuan layout (overflow, kontras di latar nyata) karena scanner
   source tidak melihat hasil render.

## Edge cases

- **`npx` tidak bisa jaringan** (sandbox/offline): pakai bin lokal hasil `install`, atau
  lewati dan catat "detector tidak dijalankan" — jangan mengklaim sudah diaudit.
- **Monorepo**: scan folder paket spesifik; scan root bisa memakan waktu dan mencampur konteks.
- **URL butuh login**: detector tidak bisa melewati auth; scan source atau tambahkan rule ignore
  untuk route privat, bukan mematikan seluruh aturan.
- **Proyek non-web** (React Native/desktop): sebagian aturan CSS tidak relevan; batasi target.
- **Versi upstream berubah**: jumlah aturan/sub-command bisa bertambah; cek `npx impeccable help`
  alih-alih mengandalkan angka di dokumen ini.

## Guardrail

- Jangan menganggap 0 temuan = desain bagus; detector hanya menangkap pola yang bisa diukur.
- Jangan mengabaikan temuan dengan `ignores` massal agar skor bersih.
- Jangan menyunting kode produksi langsung dari saran tanpa membaca diff dan menjalankan tes.
- Jangan mengklaim "impeccable-passed" tanpa menempelkan perintah + keluaran nyata.

## Kriteria selesai

- [ ] `detect` dijalankan pada target yang relevan (source dan/atau URL), keluaran disimpan.
- [ ] Temuan yang tersisa punya alasan eksplisit (diperbaiki / di-ignore dengan alasan).
- [ ] Perubahan UI diuji di browser (kontras, overflow, fokus keyboard), bukan hanya di kode.
- [ ] Versi/perintah yang dipakai tercatat.

## Sumber

Dibuka 21 Des 2026 (query dork: "pbakaus impeccable skill github",
"impeccable.style design language CLI detect", "impeccable design skill anti-patterns fonts"):

- Impeccable — The impeccable command (install/update/check/context/status/detect/ignores):
  https://impeccable.style/docs/cli
- Impeccable — Run a detector scan (source vs URL, contoh temuan `gradient-text`):
  https://impeccable.style/docs/detector/
- Upstream repo: https://github.com/PBakaus/impeccable
