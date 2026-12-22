---
name: muse-early-access
description: 'Use when joining or leaving the Muse early access group.'
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [muse, early-access, feature-request, onboarding, cli]
triggers:
  - "user minta daftar general early access group Muse"
  - "user tanya status pendaftaran atau sudah diterima atau belum"
  - "user minta tarik permintaan early access"
  - "user bertanya apakah fitur tertentu tersedia lewat early access"
dependencies:
  - /opt/hatch/bin/feature-request (CLI lokal Muse)
metadata:
  hermes:
    category: agent
---

# Muse early access

## When to Use

- User secara eksplisit minta bergabung ke general early access group Muse.
- Pertanyaan status: apakah permintaan terkirim, sudah dengan tim, atau sudah di-addressed.
- User minta menarik/menghapus permintaan early access yang pernah dikirim.

- Bukan untuk: permintaan fitur biasa atau feedback umum (`muse-feedback`), pertanyaan tentang fitur yang sedang diuji tanpa niat mendaftar, atau tawaran membantu tim — itu bukan join request.

The Muse team selects people from the general early access group for early
feature tests. Membership does not guarantee feature access or testing priority.
Pertanyaan tentang program, permintaan menguji fitur tertentu, dan tawaran membantu
**bukan** permintaan bergabung; hanya file bila user secara eksplisit minta.

## Joining

File only when the user explicitly asks to join the general program, even
when a particular feature motivates joining. Questions about the program,
requests to test a specific feature, and offers to help are not join requests.
Use `/opt/hatch/skills/muse-feedback/SKILL.md` for other feedback.

1. Baca `/opt/hatch/bin/feature-request show --help` dan cek
   `show --kind missing-capability --subject early-access-group`.
   Jelaskan status yang ada sesuai help. Jangan file lagi bila delivery sudah
   confirmed atau withdrawal tercatat. Permintaan yang belum confirmed boleh
   dicoba lagi pada join request baru di percakapan berikutnya; CLI membatasi
   percobaan pengiriman sekali sehari.
2. Untuk permintaan baru atau belum confirmed, baca
   `/opt/hatch/bin/feature-request file --help` lalu file langsung dengan kind
   `missing-capability` dan subject `early-access-group`. Jangan menulis draft
   atau bertanya lagi. Jelaskan minat user di `--summary`, termasuk alasan
   bergabung bila bisa dibagikan tanpa detail pribadi. Simpan nama dan keadaan
   pribadi di `--context` lokal. Isi kedua field dan set `--client-surface` dari
   metadata pesan saat ini, gunakan `unknown` bila tidak tersedia. Jangan minta
   detail tambahan.
3. Akui minat user secara singkat dengan suara sendiri. Bila
   `sent_to_developers: true`, konfirmasi permintaan sampai ke tim Muse.
   Bila hanya `delivery_confirmed` yang true, berarti sudah di tim. Bila keduanya
   tidak true, delivery belum terkonfirmasi. Jangan menyiratkan diterima dan
   jangan menambah disclaimer privasi/tiket/balasan kecuali diminta.

Pada penolakan hourly-limit, tidak ada yang tercatat atau terkirim. Untuk error
lain, ikuti hasilnya tanpa mengasumsikan delivery atau admission. Jangan file
lagi di percakapan ini dan jangan menjanjikan retry di belakang.

## Status and withdrawal

Untuk pertanyaan status atau update admission, baca
`/opt/hatch/bin/feature-request show --help` dan tampilkan kind dan subject yang sama.
Status `addressed` berarti user sudah bergabung. Status lain tidak memastikan
keanggotaan. Jangan menjanjikan timeline atau kanal notifikasi lain.

Sebelum menarik permintaan, baca `/opt/hatch/bin/feature-request delete --help`
dan ikuti langkah approval-nya. Jangan mengklaim penarikan mengubah keanggotaan.
Join request berikutnya butuh instruksi segar dan eksplisit dari user.

## Perintah nyata

```bash
# cek status sebelum filing (read-only)
/opt/hatch/bin/feature-request show --help
/opt/hatch/bin/feature-request show --kind missing-capability --subject early-access-group

# bentuk file (baca help dulu; flag persis mengikuti --help)
/opt/hatch/bin/feature-request file --help
/opt/hatch/bin/feature-request file \
  --kind missing-capability \
  --subject early-access-group \
  --summary "Ingin ikut general early access untuk mencoba fitur <X>" \
  --context "Nama: <...>; konteks pribadi" \
  --client-surface unknown

# tarik permintaan (butuh approval sesuai --help)
/opt/hatch/bin/feature-request delete --help
```

## Jebakan

- **Filing tanpa permintaan eksplisit.** "Apakah early access masih buka?" adalah pertanyaan,
  bukan join request; jawab dengan `show`, jangan `file`.
- **Mengulang file.** Cek `show` dulu; bila sudah confirmed/withdrawn, jangan file lagi.
- **Menganggap `delivery_confirmed` = diterima.** Itu hanya terkirim ke tim; admission baru
  ditandai `addressed`.
- **Menyebut detail pribadi di `--summary`.** Nama dan keadaan pribadi masuk `--context`;
  `--summary` harus bisa dibaca tim tanpa data sensitif.
- **Menjanjikan retry otomatis.** Pada hourly-limit tidak ada yang tercatat; jangan bilang
  "nanti kami coba lagi".
- **Menjanjikan timeline/notifikasi.** Tidak ada kanal lain yang dijamin.
- **Withdrawal dianggap membatalkan keanggotaan.** Tidak; hanya menghapus permintaan.
- **CLI tidak ada di mesin ini.** Bila `/opt/hatch/bin/feature-request` tidak ada, laporkan
  apa adanya; jangan mengarang output `show`/`file`.

## Verifikasi

- Output `show` dibaca ulang setelah `file`; status/field (`sent_to_developers`,
  `delivery_confirmed`, `addressed`) dikutip apa adanya.
- Tidak ada klaim admission tanpa status `addressed`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah (subject/kind salah); CLI harus menolak
  atau tidak mengubah status.

## Sumber

- https://techcrunch.com/2026/09/25/meta-opens-early-access-program-for-new-muse-features — pengumuman program early access Muse.
- https://museaicodes.com/guides/muse-ai-early-access-program — panduan bergabung early access.
- https://github.com/asgeirtj/system_prompts_leaks — mirror skill muse-agent (termasuk muse-early-access) untuk membandingkan perilaku.
