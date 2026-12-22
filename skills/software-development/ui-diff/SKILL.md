---
name: ui-diff
description: "Use when comparing UI screenshots across two revisions."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# ui-diff

Skill + CLI TypeScript untuk membandingkan UI sebelum/sesudah pada pull request: screenshot,
pixel diff tersorot, delta aksesibilitas, dan ringkasan UX — lalu (opsional) satu komentar
sticky di PR. Gambar disimpan di branch orphan `ui-diff-assets` milik repo yang sama, jadi hanya
orang yang bisa membaca repo yang bisa melihatnya.

## When to Use

- Use when sebuah PR mengubah UI dan perlu bukti visual sebelum/sesudah per route/viewport.
- Use when memeriksa perubahan state interaksi (hover/focus/open) atau delta axe a11y.
- Use when membandingkan deployed preview (base-url/head-url) atau working tree vs merge base.
- Use when perlu komentar PR yang merangkum diff tanpa meng-upload screenshot ke host pihak ketiga.
- Bukan untuk: review kode umum tanpa perubahan UI, screenshot pemasaran, atau menguji aplikasi
  yang tidak bisa dijalankan lokal/Preview tepercaya.

## Alur kerja

1. **Pastikan tool siap**: Node >= 20.10 (Windows: WSL2), `git`, `gh auth login` hanya untuk
   `publish`. Jalankan `doctor` untuk cek git/gh/Playwright/config. Wrapper akan memasang
   dependency dan build saat pertama kali dijalankan (terlihat sebagai
   `[ui-diff] installing ui-diff dependencies`).
2. **Tentukan route dan viewport**: route yang disebut user (`/` bila tidak ada), plus viewports
   yang relevan. Untuk dynamic route (`/blog/[slug]`) cari id nyata dan lewatkan `--routes`.
3. **Tentukan state**: baca komponen untuk menemukan pemicu; pakai selector stabil
   (`data-testid`, role, label). Tambahkan `"hover"`/`"focus"` bila perubahan tentang interaksi.
4. **Deteksi**: `detect --pr <n>` (atau `--base/--head`) untuk daftar file UI dan route terdampak.
5. **Capture & diff**: `run` (tulis `.ui-diff/report.json`) atau `check` untuk working tree.
6. **Review**: periksa `publishable`, `problems`, `unmatched`, `needsExample`; jangan publish
   bila repo publik atau masalah belum selesai.
7. **Terbitkan (opsional)**: `publish --pr <n>`; gambar ke branch orphan, komentar diperbarui.

## Perintah nyata

```bash
SKILL=~/.hermes/skills/software-development/ui-diff

# di repo target: siapkan config dan cek prasyarat
node "$SKILL/bin/ui-diff.mjs" init
node "$SKILL/bin/ui-diff.mjs" doctor

# lihat file UI yang berubah dan route-nya (butuh gh untuk --pr)
git status --short
gh pr view <n> --json number,url,baseRefName,headRefName,headRefOid
node "$SKILL/bin/ui-diff.mjs" detect --pr <n>

# capture + diff; hasil di .ui-diff/report.json
node "$SKILL/bin/ui-diff.mjs" run --pr <n> --viewports desktop,mobile --themes light,dark
node "$SKILL/bin/ui-diff.mjs" check                 # exit 0 bersih / 1 ada perubahan / 2 error

# variasi: a11y, motion, token audit, preview URL, paksa base baru
node "$SKILL/bin/ui-diff.mjs" run --pr <n> --a11y --tokens auto
node "$SKILL/bin/ui-diff.mjs" run --base-url https://preview-base --head-url https://preview-head
node "$SKILL/bin/ui-diff.mjs" run --pr <n> --no-cache --routes /pricing,/checkout

# render komentar lokal tanpa upload, lalu publish
node "$SKILL/bin/ui-diff.mjs" render --pr <n>
node "$SKILL/bin/ui-diff.mjs" publish --pr <n>
```

```bash
# baca report lokal sebelum memutuskan publish
jq 'keys' .ui-diff/report.json
jq '.publishable, .problems' .ui-diff/report.json
```

```json
// ui-diff.config.json (contoh inti; jalankan `init` untuk versi lengkap)
{
  "routes": ["/", "/pricing"],
  "viewports": ["desktop", "mobile"],
  "themes": ["light", "dark"],
  "focus": ["main"],
  "ignore": [".cookie-banner"]
}
```

## Jebakan

- **Screenshot tidak pernah ke host publik/pihak ketiga** (imgur, gist, Slack, CDN, pastebin).
  `publish` menolak repo publik kecuali user eksplisit memberi `--allow-public-repo`.
- **Jangan buat link share Vercel/bypass/token**; preview terlindungi butuh otorisasi eksplisit
  dan kredensial preview tidak boleh dipakai di fork/runner tak dipercaya.
- **Jangan mencetak nilai rahasia** ke komentar, laporan, atau log; review screenshot/log dulu.
- **`check` exit 1 bukan error**: itu berarti ada perubahan visual; exit 2 baru error.
- **`unmatched` berarti file UI tak terpetakan**: cari route-nya (grep import) dan beri `--routes`;
  jangan abaikan begitu saja.
- **Dynamic route butuh contoh nyata** (`needsExample`): `/blog/[slug]` tanpa slug tidak akan
  ter-capture.
- **Base cache**: screenshot base di-cache di `.ui-diff/cache`; bila base berubah atau hasil
  aneh, pakai `--no-cache`.
- **`--pr` membaca PR dari GitHub**; tanpa `gh` dan jaringan, bandingkan working tree dengan
  `check`/`--base`.
- **Runner bisa mengeksekusi install/build/start** aplikasi dan mengunduh Chromium; jalankan di
  environment terpisah tanpa kredensial pada revisi yang dipercaya.
- **Config `focus`/`ignore`** perlu untuk halaman berisik (iklan, live feed) supaya diff terbaca.
- **Repositori asal `imuratalpay/ui-diff` sudah tidak tersedia (404)**; distribusi kini lewat
  `uidecisions.dev` (`npx uidecisions install ui-diff`). Bundel ini versi 2.1.0 sementara situs
  menyebut 2.1.2 — jangan mengklaim versi terbaru atau memakai perintah installer tanpa cek.

## Verifikasi

- `doctor` melaporkan git/gh/Playwright/config siap (atau kekurangan spesifik).
- `detect --pr <n>` mendaftar file UI dan route yang diharapkan; route dinamis punya contoh.
- `check` pada working tree tanpa perubahan UI → exit 0; setelah mengubah padding → exit 1 dan
  `report.json` memuat diff + ringkasan.
- Uji negatif: route dinamis tanpa slug (`/blog/[slug]`) harus muncul sebagai `needsExample`,
  bukan diam-diam ter-capture kosong.
- `.ui-diff/report.json` bisa diparse; `publishable` benar dan `problems` kosong sebelum publish.
- Tidak ada URL gambar di luar repo/branch assets; komentar PR menyebut angka/metric yang sama
  dengan laporan.
- Jalankan dua kali pada input sama: diff stabil (kecuali konten dinamis yang di-ignore).

## Rujukan

- `references/asli.md`
- `references/config.md`
- `references/extras.md`
- `references/privacy.md`
- `references/troubleshooting.md`
- `scripts/build-schema.ts`

## Sumber

- https://uidecisions.dev/skills/ui-diff — halaman resmi skill (versi, contoh, install).
- https://uidecisions.dev/ — situs distribusi saat ini (menggantikan repo lama).
- https://skills.muratalpay.me/ui-diff — URL lama yang redirect ke halaman resmi.
