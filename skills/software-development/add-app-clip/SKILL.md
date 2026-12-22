---
name: add-app-clip
description: 'Use when adding an iOS App Clip target to an Expo app.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [expo, ios, app-clip, aasa, associated-domains, eas]
triggers: ["add app clip", "expo app clip target", "apple-app-site-association", "appclips associated domains", "smart app banner"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Add an App Clip to an Expo App

Menambahkan target iOS App Clip ke proyek Expo. Clip hidup di `targets/clip/`, ikut terkirim bersama
aplikasi induk, dan dipanggil dari URL domain lewat Apple App Site Association (AASA).

## When to use

- Pengguna menyebut App Clip, AASA, `apple-app-site-association`, `appclips:`, atau Smart App Banner.
- Ingin mengirim Clip ringan yang dipanggil dari URL di samping aplikasi induk Expo.
- Perlu menyambungkan Associated Domains untuk parent dan Clip, lalu TestFlight.

- Bukan untuk: aplikasi React Native/Expo murni Android atau web; mengganti bundle ID aplikasi yang sudah
  terdaftar; membuat App Clip tanpa target Expo (`expo-apple-targets`); publish ke App Store tanpa izin.

## Aturan inti

1. **Pertahankan bundle ID induk yang sudah ada**; jangan rename hanya agar cocok contoh. Clip = `<parent>.clip`.
2. `bundleIdentifier` dan `appleTeamId` wajib ada di `app.json` sebelum `bun create target clip`.
3. Dua entitlement Associated Domains: `applinks:` (induk) dan `appclips:` (Clip).
4. AASA di `https://<domain>/.well-known/apple-app-site-association`, **tanpa ekstensi**, `application/json`,
   HTTPS, tanpa redirect. Tambahkan blok `appclips` (output `setup-safari` hanya menutup aplikasi induk).
5. Smart App Banner `<meta name="apple-itunes-app">` di setiap rute web.
6. Izin Clip = mirror hanya yang benar-benar didukung/dibutuhkan; izin aplikasi penuh tidak otomatis tersedia.
7. Perintah pihak ketiga (`bun create target`, `setup-safari`, testflight) mengeksekusi kode/mengubah akun
   Apple — periksa versi, pin, dan minta izin sebelum menjalankan.

## Langkah kerja

1. Set `expo.ios.bundleIdentifier` + `appleTeamId` di `app.json`.
2. Jalankan `bun create target clip` (memasang `@bacons/apple-targets`, menulis `targets/clip/`).
3. Tambah `associatedDomains` (`applinks:` + `appclips:`) di `app.json`; deklarasikan entitlement di
   `targets/clip/expo-target.config.js`.
4. `bunx setup-safari` → registrasi bundle ID, entri App Store Connect, cetak AASA + meta banner.
5. Host AASA di `public/.well-known/apple-app-site-association`, tambahkan blok `appclips`.
6. Tambah meta banner di layout web; validasi domain (hak akses file).
7. Mirror izin Clip; siapkan EAS/credentials untuk dua target; build & TestFlight.

## Perintah nyata

```bash
bunx expo config --json | grep -i icon
bun create target clip
bunx setup-safari
bunx expo prebuild --platform ios
mkdir -p public/.well-known && touch public/.well-known/apple-app-site-association
bunx eas build --platform ios
```

```json
{
  "expo": {
    "ios": {
      "bundleIdentifier": "com.<username>.<app-name>",
      "appleTeamId": "XX57RJ5UTD",
      "associatedDomains": ["applinks:may20.expo.app", "appclips:may20.expo.app"]
    }
  }
}
```

```json
{
  "applinks": {"details": [{"appIDs": ["XX57RJ5UTD.com.bacon.may20"], "components": [{"/": "*"}]}]},
  "appclips": {"apps": ["XX57RJ5UTD.com.bacon.may20.clip"]}
}
```

## Jebakan

- **Lupa entitlement Clip** → `expo prebuild` mencetak `Apple App Clip may require the associated domains
  entitlement but none were found`.
- **AASA tanpa blok `appclips`** → URL tidak membuka Clip; hanya membuka app induk.
- **Ekstensi/redirect di AASA** → iOS menolak; sajikan verbatim dari `public/`.
- **Mengganti bundle ID** aplikasi terdaftar → rusak provisioning & App Store; jangan.
- **Vue/Vue 2.6 analog tidak relevan** — di sini: `targets/clip/expo-target.config.js` wajib berisi
  `type: "clip"` dan entitlement `com.apple.developer.associated-domains: ["appclips:<domain>"]`.
- **Icon**: Clip butuh ikon; cek `icon`/`ios.icon` via `bunx expo config` sebelum generate.
- **Izin berlebih** — menyalin semua izin aplikasi induk ke Clip bisa ditolak/berbahaya.
- **Ukuran/invocation** App Clip dibatasi Apple; periksa batas terbaru sebelum memilih target deploy.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Verifikasi

- `bunx expo config --json` menampilkan bundleIdentifier, team ID, associatedDomains.
- `ls targets/clip` ada `expo-target.config.js`, `Info.plist`, `AppDelegate.swift`.
- `curl -sSI https://<domain>/.well-known/apple-app-site-association` → 200, `application/json`, tanpa redirect;
  isi memuat `appclips.apps` dengan `<TeamID>.<ClipBundleID>`.
- `bunx expo prebuild --platform ios` tanpa peringatan entitlement hilang.
- Uji link di perangkat/TestFlight; jalankan build 2× hasil sama.

## Sumber

- https://github.com/EvanBacon/expo-apple-targets
- https://developer.apple.com/documentation/appclip/configuring-the-launch-experience-of-your-app-clip
- https://developer.apple.com/documentation/appclip
- https://sosumi.ai/documentation/xcode/supporting-associated-domains
