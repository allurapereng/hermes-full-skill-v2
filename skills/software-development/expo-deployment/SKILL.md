---
name: expo-deployment
description: "Ship Expo apps to stores and web with EAS."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [expo, eas, build, submit, app-store, play-store, testflight]
triggers:
  - menyiapkan build produksi Expo untuk iOS/Android dengan EAS Build
  - mengirim build ke App Store, TestFlight, atau Google Play lewat eas submit
  - mempublikasikan aplikasi web Expo (Expo Hosting/Router)
dependencies:
  - Node.js dan eas-cli (npm install -g eas-cli atau npx eas-cli@latest)
  - akun Expo (eas login) dan kredensial Apple/Google Play
  - proyek dengan eas.json dan app.json/app.config.js
metadata:
  hermes:
    category: software-development
    tags: [expo, eas, build, submit, app-store, play-store]
    related_skills: [expo-cicd-workflows, eas-workflows, upgrading-expo]
---

# Expo deployment — build, submit, dan hosting web

Alur rilis Expo dengan EAS: inisialisasi, build profil produksi, submit ke
toko, dan deploy web. iOS dapat di-build/submit dari Linux/Windows lewat EAS;
tidak perlu Mac.

## When to use

- Aplikasi Expo siap dirilis dan perlu build produksi iOS/Android.
- Build sudah ada dan perlu dikirim ke App Store/TestFlight atau Play Store (termasuk track internal → closed → open → production).
- Perlu menerbitkan versi web dari proyek Expo Router (Expo Hosting).
- Kredensial Apple/Google belum diatur dan perlu langkah `eas credentials`/service account.

**Bukan untuk:** menulis workflow CI YAML EAS (pakai `expo-cicd-workflows`);
menaikkan SDK Expo (pakai `upgrading-expo`); mengurus App Store metadata/ASO
(pakai referensi `app-store-metadata.md`, tapi bukan fokus skill ini).

## Langkah kerja

1. Pasang/login: `npm install -g eas-cli` lalu `eas login`; cek `eas whoami`.
2. Inisialisasi: `eas init` (atau `npx eas-cli@latest init`) dan pastikan `eas.json` punya profil `production`.
3. Atur kredensial: `eas credentials` untuk iOS (distribution certificate, provisioning profile) dan Android (keystore). Untuk Play, siapkan service account JSON.
4. Build: `eas build -p ios --profile production` / `-p android` / keduanya. Periksa build ID, status, dan artefak.
5. Submit: `eas submit -p ios --latest` atau `eas submit -p android --latest`; alternatif cepat `--auto-submit` saat build iOS untuk TestFlight.
6. Web: set `expo.web.output` = `static` atau `server`, lalu deploy ke Expo Hosting (`eas hosting`/`npx expo deploy`) sesuai dokumen.
7. Verifikasi hasil di App Store Connect/Play Console dan URL web; catat build ID + versi.

## Contoh

```bash
npm install -g eas-cli
eas login
eas init

# Build produksi
npx eas-cli@latest build -p ios --profile production
npx eas-cli@latest build -p android --profile production
npx eas-cli@latest build --profile production

# Build iOS lalu langsung submit ke TestFlight
npx eas-cli@latest build -p ios --profile production --auto-submit

# Submit build terbaru
npx eas-cli@latest submit -p ios --latest
npx eas-cli@latest submit -p android --latest

# Web (app.json: expo.web.output = "static" | "server")
npx expo export -p web
```

## Edge case

- **Kredensial Apple**: `eas credentials` dapat membuat/mengunggah sertifikat dan profile; jangan menebak App Store Connect API key.
- **Google Play track**: mulai `internal`, lalu `closed`/`open`/`production`; build number (`versionCode`) harus naik.
- **Web output belum diset**: `expo.web.output` bukan `static`/`server` → perbaiki `app.json` sebelum export/deploy.
- **Build profile tidak ada**: `eas.json` tanpa `production` → tambah profil dulu; jangan mengandalkan default.
- **Submit tanpa build**: `--latest` gagal bila belum ada build yang cocok; cek daftar `eas build:list`.
- **Versi/bundle mismatch**: `version`/`buildNumber`/`versionCode` harus konsisten dengan yang diterima toko.
- **Tanpa Mac**: tetap bisa untuk iOS; jangan mengklaim perlu Xcode lokal.
- **Biaya/kuota**: build/submit memakai kuota akun Expo; cek sebelum mengulang berkali-kali.

## Guardrail

- Jangan menaruh service account JSON, `.p8`, atau keystore ke repo; gunakan secret EAS/CI.
- Verifikasi perintah, kredensial, kuota, dan efek deploy terhadap dokumen resmi sebelum mengubah konfigurasi produksi.
- Jangan mengklaim build/submit berhasil tanpa status build dan konfirmasi toko.
- Jangan menjalankan submit ke produksi tanpa persetujuan pemilik rilis.

## Kriteria selesai

- Build berstatus selesai dengan ID dan artefak tercatat; submit diterima toko (status unggah terlihat).
- URL web dapat diakses (bila relevan) dan `expo.web.output` sesuai.
- Kredensial tersimpan aman; langkah persis dan versi aplikasi dilaporkan.

## Sumber

- https://docs.expo.dev/submit/android/
- https://docs.expo.dev/submit/ios/
- https://docs.expo.dev/deploy/web/

## Referensi lokal

`references/testflight.md`, `references/ios-app-store.md`, `references/play-store.md`,
`references/app-store-metadata.md`, `references/workflows.md`, `references/asli.md`.
