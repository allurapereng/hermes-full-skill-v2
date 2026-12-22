---
name: semantic-versioning
description: 'Use when bumping versions or automating changelogs.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [semver, versioning, changelog, release, git, npm]
triggers:
  - memutuskan apakah perubahan ini MAJOR, MINOR, atau PATCH
  - menulis pesan commit konvensional yang memicu rilis otomatis
  - menyiapkan changelog, tag, atau pipeline rilis
dependencies:
  - git
  - node >= 20 (untuk semantic-release / standard-version / semver CLI)
  - riwayat commit konvensional (disarankan commitlint)
metadata:
  hermes:
    category: software-development
    tags: [semver, versioning, changelog, release, git, npm]
---

# Semantic versioning — angka versi yang membawa arti

`MAJOR.MINOR.PATCH`: MAJOR untuk perubahan API yang tidak kompatibel,
MINOR untuk fitur yang tetap kompatibel (backward compatible), PATCH untuk
perbaikan bug yang kompatibel. Prasyarat semver adalah **API publik yang
dideklarasikan** (di kode atau dokumen) — tanpa itu, bump versi jadi tebakan.
Nomor versi yang sudah dirilis tidak boleh diubah isinya; perubahan apa pun
harus jadi versi baru.

## When to use

- Perlu memutuskan bump versi (MAJOR/MINOR/PATCH) untuk sebuah rilis.
- Menulis commit type `feat`/`fix`/`!`/`BREAKING CHANGE` yang akan
  diterjemahkan jadi nomor versi oleh semantic-release.
- Menyiapkan changelog otomatis, tag git, dan pipeline rilis (CI).
- Memeriksa apakah versi prerelease/build metadata diurutkan benar.

**Bukan untuk:** memilih nomor versi internal produk non-API (mis. build
number CI); mengganti strategi branching; merilis paket tanpa API publik yang
jelas (tentukan dulu API-nya); menegakkan aturan commit di repo yang tidak
memakai Conventional Commits.

## Langkah kerja

1. Tetapkan API publik dan apakah perubahan ini breaking. Pecah perubahan
   breaking menjadi catatan migrasi; jangan sembunyikan di commit `chore`.
2. Tulis commit sesuai Conventional Commits 1.0.0:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

   - `fix:` → PATCH, `feat:` → MINOR, `!` setelah type/scope atau footer
     `BREAKING CHANGE:` → MAJOR. Tipe lain (`docs:`, `refactor:`, `perf:`,
     `test:`, `chore:`) tidak diwajibkan mengubah versi; tool bisa
     mengaturnya sebagai PATCH atau tanpa rilis.
   - `feat(api)!: drop support for Node 6` dan footer terpisah sama-sama sah.

3. Bump manual (tanpa tool rilis) dengan npm:

```bash
npm version patch                  # 1.2.3 -> 1.2.4, commit + tag v1.2.4
npm version minor                  # 1.2.4 -> 1.3.0
npm version prerelease --preid=rc  # 1.3.0 -> 1.3.1-rc.0
npm version patch --no-git-tag-version   # hanya ubah package.json
```

   `npm version` menolak working tree kotor secara default; commit dulu atau
   pakai `--no-git-tag-version` lalu commit/tag sendiri.

4. Bump otomatis dengan semantic-release. Konfigurasi bisa di `.releaserc`
   (YAML/JSON), `release.config.(js|ts|cjs|mjs)`, atau key `release` di
   `package.json`:

```json
{
  "branches": ["main", { "name": "beta", "prerelease": true }],
  "plugins": [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    "@semantic-release/changelog",
    "@semantic-release/npm",
    "@semantic-release/github"
  ]
}
```

   Uji tanpa menerbitkan apa pun: `npx semantic-release --dry-run`
   (tambahkan `--branches next` untuk mencoba branch lain). Semantic-release
   menurunkan versi dari commit sejak tag terakhir; branch maintenance
   (`1.2.x`) memakai jalur rilis terpisah.

5. Alternatif yang lebih sederhana: `npx standard-version` (bump + changelog
   lokal + tag). Jangan mencampur dua tool rilis dalam satu repo karena
   keduanya menulis tag dan changelog.

6. Verifikasi hasil:

```bash
git tag --sort=-v:refname | head -5
git show --stat v1.2.4            # pastikan tag menunjuk commit yang benar
npx semver 1.2.3 1.10.0           # validasi & bandingkan (paket semver)
npx commitlint --from v1.2.3 --to v1.2.4
```

## Contoh

Urutan precedence prerelease:

```
1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-alpha.beta
< 1.0.0-beta < 1.0.0-beta.2 < 1.0.0-beta.11
< 1.0.0-rc.1 < 1.0.0 < 2.0.0
```

`1.2.3` → `1.2.4` untuk `fix:`; → `1.3.0` untuk `feat:`; → `2.0.0` untuk
`BREAKING CHANGE:` meskipun tipenya `fix:`.

## Edge case

- `0.y.z` adalah pengembangan awal: apa pun bisa berubah. Jangan mengklaim
  jaminan kompatibilitas sebelum `1.0.0`.
- Build metadata (`+build.123`) tidak memengaruhi precedence; `1.0.0+a` dan
  `1.0.0+b` dianggap setara.
- Format spec tidak memakai awalan `v` (`v1.0.0` hanya boleh di tag git),
  dan tidak boleh ada leading zero (`01.2.3` salah).
- Semantic-release butuh repo git penuh dan akses token CI; clone dangkal
  (`--depth 1`) membuat analisis commit gagal.
- Commit non-konvensional bisa diabaikan tool, tetapi BREAKING CHANGE yang
  ditulis berantakan tidak terdeteksi.
- Prerelease harus dinaikkan bertahap; melompati `rc.1` ke final bisa
  menyembunyikan `rc.2` yang dipublikasikan.

## Guardrail

- Jangan mengubah isi versi yang sudah dirilis; rilis perbaikan sebagai versi
  baru.
- Jangan menandai rilis MAJOR tanpa daftar perubahan breaking yang eksplisit.
- Jangan mengandalkan changelog otomatis untuk menjelaskan migrasi; tulis
  catatan migrasi manual untuk perubahan breaking.
- Uji dry-run dulu sebelum `npm publish` atau `semantic-release` sungguhan;
  pipeline bisa menerbitkan banyak paket sekaligus.
- Jangan memakai `--no-verify` untuk melewati commitlint/hook yang menjaga
  aturan ini.

## Kriteria selesai

- Nomor versi baru konsisten dengan jenis perubahan (dan API publik jelas).
- Commit mengikuti Conventional Commits; changelog/tag dibuat di commit yang
  benar dan terverifikasi (`git show`, `npx semver`, commitlint).
- Rilis dry-run lulus; tidak ada perubahan breaking yang tersembunyi.
- Versi prerelease/`0.x` diberi catatan ketidakstabilan bila dipakai.

## Sumber

- https://semver.org/spec/v2.0.0.html — spec SemVer 2.0.0
- https://conventionalcommits.org/en/v1.0.0 — Conventional Commits 1.0.0
- https://semantic-release.org/usage/configuration — konfigurasi, branches, CLI
