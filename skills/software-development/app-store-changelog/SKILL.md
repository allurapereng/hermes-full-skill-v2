---
name: app-store-changelog
description: "Use when drafting App Store What's New notes."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [app-store, changelog, release-notes, git, ios]
triggers:
  - "write App Store What's New text"
  - "generate release notes from git history"
  - "turn commits into user-facing changelog"
dependencies: [git, bash]
metadata:
  hermes:
    category: software-development
---

# App store changelog

## When to use

- Pengguna meminta teks "What's New" App Store atau release notes dari riwayat git.
- Perlu mengubah commit mentah menjadi poin rilis yang ringkas dan berorientasi pengguna.
- Menyiapkan catatan rilis antar-tag untuk versi aplikasi berikutnya.

**Bukan untuk:** changelog internal engineering, release notes API/SDK, atau penggantian versi/semver (pakai `semantic-versioning`).

## Langkah kerja

1. Kumpulkan perubahan dari root repo:
   `bash "<skill-root>/scripts/collect_release_changes.sh"` atau dengan rentang eksplisit
   `bash "<skill-root>/scripts/collect_release_changes.sh" v1.2.3 HEAD`.
   Jika tidak ada tag, skrip jatuh ke seluruh riwayat — batasi rentang manual bila perlu (`git log --oneline --no-merges -50`).
2. Triage dampak pengguna: masukkan fitur baru, perubahan UI/perilaku, perbaikan yang terlihat, peningkatan performa nyata. Buang chore, refactor, bump dependensi, CI, logging internal, perubahan analitik.
3. Kelompokkan per tema (New, Improved, Fixed) dan deduplikasi tumpang tindih.
4. Tulis 5–10 poin (kecuali diminta lain): satu kalimat per poin, kata kerja jelas, bahasa pengguna, tanpa jargon/tiket/path berkas.
5. Validasi: setiap poin memetakan ke perubahan nyata di rentang; tidak ada duplikat; tidak ada istilah internal; minta klarifikasi bila ada perubahan ambigu atau mungkin internal.

## Contoh

```text
What's New in Version 3.4

• Search your library hands-free with the new voice input option.
• Scrolling through your timeline is now smoother and faster.
• Fixed a login issue that could leave some users unexpectedly signed out.
• Added dark-mode support to the settings screen.
• Improved load times when opening large photo albums.
```

| Commit mentah | Poin App Store |
|---|---|
| `fix(auth): resolve token refresh race condition on iOS 17` | Fixed a login issue that could leave some users unexpectedly signed out. |
| `feat(search): add voice input to search bar` | Search your library hands-free with the new voice input option. |
| `perf(timeline): lazy-load images to reduce scroll jank` | Scrolling through your timeline is now smoother and faster. |

Dibuang: `chore: upgrade fastlane to 2.219`, `refactor(network): extract URLSession wrapper into module`, `ci: add nightly build job`.

## Edge case

- Tanpa tag: riwayat penuh bisa memuat perubahan lama; potong ke rentang rilis yang benar.
- Rentang kosong (tidak ada commit): laporkan tidak ada perubahan pengguna, jangan mengarang poin.
- Perubahan ambigu (mungkin internal): tanyakan ke pengguna sebelum memasukkannya.
- Perubahan yang hanya berlaku di sebagian pengguna/OS: sebutkan kondisinya bila penting.
- Rilis beta vs produksi: jangan mencampur catatan internal beta ke teks publik.

## Guardrail

- Jangan mengklaim fitur yang tidak ada di rentang commit.
- Jangan memakai jargon internal, nomor tiket, atau path berkas di teks pengguna.
- Jangan menambah poin pengisi demi mencapai jumlah tertentu.

## Kriteria selesai

- Setiap poin dapat dilacak ke commit/perubahan di rentang.
- Jumlah 5–10 (atau sesuai permintaan), tanpa duplikat, bahasa konsisten.
- Draft siap tempel ke App Store Connect.

## Sumber

- https://github.com/Dimillian/Skills/blob/main/app-store-changelog/SKILL.md — alur 4 langkah, contoh pemetaan commit, format output.
- https://patrickserrano.github.io/lacquer/skills/ios/release-app-store-changelog/ — perintah `git describe`/`git log`, panduan bahasa.
- https://appranker.net/blog/app-release-notes — praktik release notes App Store.
- Skrip lokal: `scripts/collect_release_changes.sh`.
