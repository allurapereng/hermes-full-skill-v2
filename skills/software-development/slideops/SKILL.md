---
name: slideops
description: "Use when repo-backed slides must stay cited to code."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# SlideOps

SlideOps membangun deck HTML dari sebuah repository dan — ini intinya — memberi tahu saat deck
mulai berbohong. Setiap kutipan kode menyimpan file, rentang baris, dan hash; deck menyimpan
commit build. "Apakah slide ini masih akurat?" menjadi perintah `check.py` yang melaporkan
`CURRENT`, `MOVED`, `CHANGED`, atau `MISSING` tanpa model, jaringan, atau token.

## When to Use

- Use when user minta slide/deck/presentasi **tentang sebuah codebase** (arsitektur, fitur,
  perubahan terbaru), bukan topik umum.
- Use when deck yang sudah ada perlu dicek masih cocok dengan kode, atau di-refresh.
- Use when freshness check ingin dipasang di CI, pull request, atau agent hook.
- Use when hanya sebagian slide yang berubah dan cukup diperbaiki, bukan dibangun ulang.
- Bukan untuk: deck penjualan/kuliah yang tidak bersumber dari repo, PDF hasil export (sitasi
  tidak ada di PDF), atau menggantikan review manusia untuk klaim prosa.

## Alur kerja

1. **Periksa aset yang dibundel**: template HTML, `scripts/cite.py`, `scripts/check.py`, dan
   `references/` ada di skill-relative path. Tidak perlu clone upstream untuk melihatnya.
2. **Scan repo dan intake**: topik, audiens, panjang, tema, cakupan, ekstra. Buat outline dan
   konfirmasi sebelum menulis HTML.
3. **Bangun slide**: tulis HTML dari template; setiap kutipan kode diberi atribut sitasi dari
   `cite.py` (jangan dihitung tangan), lalu `cite.py --stamp` menandai commit build.
4. **Cek drift**: jalankan `check.py` pada folder deck; hanya slide `CHANGED/MOVED/MISSING`
   yang diperbaiki — `--suggest` mencetak sumber terbaru.
5. **Integrasi**: PR check report-only (`--exit-zero`), CI keras hanya untuk deck evergreen
   (onboarding, arsitektur); deck snapshot tidak diblokir.
6. **Verifikasi**: pastikan hasil `check.py` konsisten dan commit build tercatat.

## Perintah nyata

```bash
SKILL=~/.hermes/skills/software-development/slideops

# argumen nyata (cek sebelum menjalankan)
python3 "$SKILL/scripts/check.py" --help
python3 "$SKILL/scripts/cite.py" --help

# buat atribut sitasi untuk app/main.py baris 40-58
python3 "$SKILL/scripts/cite.py" app/main.py:40-58 --repo . --snippet

# tandai commit build di deck
python3 "$SKILL/scripts/cite.py" --stamp docs/slides/skill-demo.html --repo .

# cek drift seluruh deck di folder
python3 "$SKILL/scripts/check.py" docs/slides/ --repo .
python3 "$SKILL/scripts/check.py" docs/slides/ --repo . --suggest
python3 "$SKILL/scripts/check.py" docs/slides/ --repo . --json
python3 "$SKILL/scripts/check.py" docs/slides/ --repo . --exit-zero   # report-only untuk PR
```

Contoh keluaran `check.py` (format laporan):

```
Deck: skill-demo.html
Built: commit=179bbdb date=2026-08-28 repo=slideops

  slide   9  THEMING        skills/slideops/assets/template.html:22-45    CURRENT
  slide  14  MERMAID        skills/slideops/references/diagrams.md:55-59  CURRENT

2 current, 0 stale, 2 cited in total.
```

Keluaran nyata saat target tidak ada: `python3 scripts/check.py /nonexistent/deck.html --repo .`
→ `/nonexistent/deck.html: not found`, exit code 2. Jadi exit 1 = ada drift, exit 2 = error
(berkas/argumen), exit 0 = bersih.

Integrasi CI (report-only dulu; jangan blokir semua PR):

```yaml
# .github/workflows/slides.yml — asumsi skill di-vendor ke .agents/skills/slideops
- name: Check slides against code
  run: |
    python3 .agents/skills/slideops/scripts/check.py docs/slides/ --repo . --exit-zero
```

## Jebakan

- **Cite with `cite.py`, never by hand**: hash yang dihitung manual akan lapor `CHANGED` palsu.
- **`check.py` pada PDF tidak berguna**: sitasi hidup di HTML; PDF tidak membawa `data-src`/
  `data-sha256`. Export PDF bukan target check.
- **Deck yang baru dibangun bisa langsung `CHANGED`** bila rentang baris bergeser atau sumber
  diedit setelah sitasi dibuat; ulangi `cite.py` untuk baris itu, jangan hapus sitasi.
- **Chrome tidak ditemukan** saat verifikasi: butuh headless Chrome/Chromium (Playwright cache
  atau system install). Tanpa itu, langkah render tidak bisa dibuktikan.
- **Jangan blokir semua commit** dengan `check.py`; mulai report-only (`--exit-zero`) di PR.
- **`--exit-zero` mengubah exit status**, bukan hasil: laporan tetap menunjukkan stale.
- **`check.py` tidak memverifikasi klaim prosa** — hanya kutipan kode; klaim naratif tetap
  butuh review.
- **Drift detection mengasumsikan deck dan kode di repo git yang sama**; deck lintas repo tidak
  akan punya konteks commit yang benar.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
  penulisan dibatasi ke folder output deck.
- **Rahasia di slide**: kutipan kode bisa membawa token; periksa agar tidak ada rahasia yang
  masuk deck atau commit.

## Verifikasi

- `check.py` dijalankan pada deck contoh: exit 0 dan ringkasan `N current, 0 stale`.
- Uji negatif: ubah satu baris kode yang dikutip → `check.py` harus melaporkan `CHANGED`
  (exit 1); kembalikan → `CURRENT` (exit 0).
- Uji path salah → exit 2, bukan 0.
- `check.py --json` menghasilkan JSON yang bisa diparse dan cocok dengan ringkasan teks.
- Setiap slide yang dikutip punya `data-src` + `data-sha256`; commit build ada di deck.
- Ulangi perintah 2×; keluaran identik.

## Rujukan

- `references/asli.md`
- `references/automation.md`
- `references/diagrams.md`
- `references/verification.md`
- `scripts/check.py`
- `scripts/cite.py`

## Sumber

- https://github.com/glukicov/slideops — repositori asal (template, skrip sitasi, companion skill).
- https://github.com/glukicov/slideops/blob/main/README.md — alur build dan freshness check.
- https://github.com/glukicov/slideops/releases — riwayat rilis dan changelog.
