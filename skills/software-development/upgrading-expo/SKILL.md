---
name: upgrading-expo
description: Use when moving an Expo project to a newer SDK.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [expo, sdk-upgrade, react-native, expo-router, expo-audio, expo-video]
triggers:
  - "upgrade an Expo project to a newer SDK version"
  - "expo-doctor reports issues or expo-av must be migrated"
  - "breaking changes checklist, prebuild, or stale cache after upgrade"
dependencies: [node, npm, expo, gh]
metadata:
  hermes:
    category: software-development
    tags: [expo, react-native, upgrade]
    related_skills: [expo-deployment, expo-cicd-workflows]
---

# Upgrading expo

Naikkan SDK Expo bertahap: baca changelog target, `expo install --fix`,
`expo-doctor`, prebuild untuk perubahan native, migrasi API yang dihapus, lalu
uji build dev (bukan Expo Go).

## When to use

- User wants to **upgrade an Expo project to a newer SDK** (mis. 54 → 55 → 56).
- **`npx expo-doctor`** melaporkan versi tidak cocok, atau perlu `expo install --fix`.
- Perlu **Breaking Changes Checklist** untuk target SDK: expo-av dihapus, New Architecture wajib, import path pindah.
- Setelah upgrade: **prebuild**, clear cache, uji native build.

Bukan untuk: setup CI/CD EAS workflow (pakai `expo-cicd-workflows`); build/submit ke store (pakai `expo-deployment`); bug fitur Expo selain upgrade.

## Alur

1. **Baca changelog SDK target** (`https://expo.dev/changelog` + `expo upgrade` notes) sebelum menyentuh kode; catat breaking changes.
2. **Branch terpisah** (`git checkout -b upgrade/sdk-<TARGET>`) + commit bersih sebelum mulai.
3. **Upgrade Expo** — `npx expo install expo@<TARGET>` lalu `npx expo install --fix` (TARGET eksplisit, bukan `latest`/`next`).
4. **Diagnostik** — `npx expo-doctor`; perbaiki paket yang tidak cocok dengan `npx expo install --check`.
5. **Prebuild untuk perubahan native** — `npx expo prebuild --clean` (bare/CNG) atau `npx expo run:ios` / `run:android`.
6. **Breaking Changes Checklist** — SDK 54+: React 19 (`useContext` → `use`, `Context.Provider` → `Context`, `forwardRef`), React Compiler; SDK 53+: New Architecture; SDK 55: `expo-av` dihapus → `expo-audio` / `expo-video`, `newArchEnabled` dihapus dari app.json, Native Tabs (`NativeTabs.Trigger.*`); SDK 56: `@react-navigation/*` → `expo-router` entry points.
7. **Clear caches** (hanya bila diagnostik menunjukkan cache basi) — `npx expo start --clear`, `npx expo export -p ios --clear`, atau langkah native di bawah.
8. **Uji fitur native** — kamera, audio, video, navigasi; build dev baru tiap platform.
9. **Housekeeping** — hapus paket deprecated, cek `expo.install.exclude`, update README/CI.

SDK 55 specifics (dari changelog resmi):

- React Native **0.83**, React **19.2**; SDK 56 → RN 0.85 (Q2).
- **Legacy Architecture berakhir**: `newArchEnabled` dihapus dari app.json; SDK 55 hanya New Architecture.
- `expo-av` **dihapus**; pakai `expo-audio` dan `expo-video`.
- Hermes v1 opt-in lewat `expo-build-properties` (`useHermesV1`, `buildReactNativeFromSource: true`) — build native jauh lebih lama; override `hermes-compiler` di `overrides`/`resolutions`.
- Template baru: `npx create-expo-app@latest --template default@sdk-55`; kode di `/src/app`.
- Expo Go masih SDK 54 saat transisi; gunakan development build.

## Perintah kunci

```bash
# beta / next (hanya untuk kanari)
npx expo install expo@next --fix

# upgrade normal: TARGET eksplisit
npx expo install expo@TARGET
npx expo install --fix
npx expo-doctor
npx expo install --check
```

```bash
npx expo prebuild --clean
npx expo run:ios
npx expo run:android
```

```bash
npx expo export -p ios --clear
npx expo start --clear
```

```bash
# cache native (hanya bila perlu)
cd ios && pod install --repo-update && cd ..
npx expo run:ios --no-build-cache
cd android && ./gradlew clean && cd ..
```

```bash
# verifikasi versi terpasang
node -e "const p=require('./package.json');console.log(p.dependencies.expo, p.dependencies['react-native'], p.dependencies.react)"
```

## Jebakan

- **Upgrade SDK dan New Architecture sekaligus** → dua sumber error; upgrade arsitektur dulu di SDK 54, baru SDK.
- **`expo-av` masih diimpor di SDK 55** → modul hilang; migrasi ke `expo-audio`/`expo-video` (lihat reference).
- **`newArchEnabled` di app.json SDK 55** → opsi tidak dikenal; hapus.
- **`expo@next`/`latest` di produksi** → versi melompat; pin TARGET.
- **Prebuild tanpa `--clean`** setelah ubah config plugin → native project basi.
- **Cache global Watchman dihapus** → hanya project-local cache bila diagnostik menunjuk; jangan reset global.
- **Expo Go setelah rilis SDK baru** → biasanya masih SDK lama; development build adalah jalur uji nyata.
- **Hermes v1 aktif** → build RN from source, waktu build naik; di monorepo Android ada isu (`react-native-releases#1235`). Untuk SDK 57 gunakan `expo@57.0.17+`.
- **Package major yang belum siap New Arch** (reanimated v4, flash-list v4 hanya New Arch) → upgrade paket dulu.
- **`pod install --repo-update`** bisa lama; jangan dianggap hang.
- **`expo.install.exclude`** menyembunyikan mismatch versi — pastikan memang sengaja.

## Rujukan

- references/asli.md — proses upgrade, beta, boundaries, housekeeping
- references/new-architecture.md — migrasi SDK +53
- references/react-19.md — perubahan React 19 (SDK +54)
- references/react-compiler.md — setup React Compiler (SDK +54)
- references/native-tabs.md — Native tabs (SDK +55)
- references/expo-av-to-audio.md, references/expo-av-to-video.md — migrasi SDK +55
- references/react-navigation-to-expo-router.md — SDK +56

## Guardrail

- Selalu di branch terpisah; jangan push langsung ke main; review diff sebelum merge.
- Jangan pakai `--force`/`--legacy-peer-deps` untuk menutupi konflik versi tanpa menyebut risikonya.
- Jangan menghapus `ios/`/`android/` yang di-commit tanpa konfirmasi (bisa berisi kustom native).
- Laporan upgrade harus menyebut versi SDK/RN/React nyata dari `package.json`.

## Kriteria selesai

- [ ] `package.json`: expo, react-native, react sesuai changelog target.
- [ ] `npx expo-doctor` bersih (atau sisa isu dijelaskan).
- [ ] Semua import `expo-av` hilang (SDK 55+); `newArchEnabled` dihapus.
- [ ] Build dev iOS + Android berhasil; kamera/audio/video/navigasi diuji.
- [ ] Cache basi dibersihkan hanya bila direkomendasikan; langkah + hasil dicatat.

## Verifikasi

- Jalankan `npx expo-doctor` 2× → hasil sama.
- Uji satu kasus salah: `expo@next` → `expo-doctor` harus melaporkan mismatch.

## Sumber

- https://expo.dev/changelog/sdk-55
- https://expo.dev/blog/upgrading-to-sdk-55
- https://expo.dev/changelog/sdk-54
- https://github.com/expo/skills/tree/main/plugins/upgrading-expo
