---
name: macos-spm-app-packaging
description: 'Use when bundling, signing, or notarizing a SwiftPM app.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [macos, swiftpm, app-bundle, codesign, notarization, sparkle]
triggers:
  - "buat .app bundle dari Swift Package tanpa proyek Xcode"
  - "codesign, hardened runtime, dan notarize aplikasi macOS"
  - "generate appcast Sparkle untuk update"
  - "bootstrap folder SwiftPM macOS app lengkap dengan Scripts/"
dependencies:
  - macOS + Xcode Command Line Tools (xcrun, notarytool)
  - Developer ID Application certificate dan keychain profile untuk notarytool
  - Sparkle (opsional, untuk auto-update)
metadata:
  hermes:
    category: software-development
---

# macOS SPM app packaging

Membungkus binary SwiftPM menjadi `.app`, menandatangani dengan hardened runtime,
menotarisasi, dan menerbitkan update Sparkle — tanpa proyek Xcode.

## When to Use

- Butuh aplikasi macOS dari Swift Package tanpa `.xcodeproj`.
- Perlu packaging, signing, notarization, atau appcast untuk aplikasi SwiftPM.
- Build lolos `swift build` tetapi `spctl` menolak atau Gatekeeper memblokir saat dibagikan.
- Ingin bootstrap cepat: `Package.swift`, `Sources/`, `version.env`, dan `Scripts/`.

- Bukan untuk: aplikasi iOS/iPadOS, distribusi App Store (sandbox + provisioning profile), atau GUI Xcode project yang sudah ada — pakai `xcodebuild archive` untuk itu.

## Struktur .app yang dihasilkan

```
MyApp.app/
└── Contents/
    ├── Info.plist          # CFBundleExecutable, CFBundleIdentifier, versi, LSMinimumSystemVersion
    ├── MacOS/MyApp         # binary (universal: arm64 + x86_64)
    └── Resources/          # ikon, aset, Sparkle.framework bila ada
```

## Alur

1. Copy `assets/templates/bootstrap/` ke repo baru; rename `MyApp` di `Package.swift`,
   `Sources/MyApp/`, dan `version.env`.
2. Set `APP_NAME`, `BUNDLE_ID`, versi; copy `assets/templates/*.sh` ke `Scripts/` dan `chmod +x`.
3. `swift build` dan `swift test` sampai bersih.
4. `Scripts/package_app.sh` membuat bundle, menyalin resource, dan menandatangani ad-hoc untuk dev.
5. `Scripts/compile_and_run.sh` untuk loop dev (kill app lama → package → launch).
6. Untuk rilis: build universal, `Scripts/sign-and-notarize.sh`, lalu `Scripts/make_appcast.sh`.
7. Verifikasi dengan `codesign`, `spctl`, `stapler validate`; upload zip + `appcast.xml` ke GitHub release dan tag versi.

## Perintah nyata

```bash
# 1. Copy dan rename skeleton
SKILL_ROOT=/absolute/path/to/this/skill
cp -R "$SKILL_ROOT/assets/templates/bootstrap/" ~/Projects/MyApp
cd ~/Projects/MyApp
sed -i '' 's/MyApp/HelloApp/g' Package.swift
mv Sources/MyApp Sources/HelloApp
export APP_NAME=HelloApp BUNDLE_ID=com.example.helloapp

# 2. Copy scripts
mkdir -p Scripts
cp "$SKILL_ROOT/assets/templates/"*.sh Scripts/
chmod +x Scripts/*.sh

# 3. Build, package, run
swift build
swift test
Scripts/compile_and_run.sh
ls -R HelloApp.app/Contents
plutil -lint HelloApp.app/Contents/Info.plist
file HelloApp.app/Contents/MacOS/HelloApp
lipo -archs HelloApp.app/Contents/MacOS/HelloApp     # harap: arm64 x86_64

# 4. Rilis: universal build, sign, notarize, staple
swift build -c release --arch arm64 --arch x86_64
Scripts/package_app.sh
Scripts/sign-and-notarize.sh
Scripts/make_appcast.sh

# 5. Verifikasi tanda tangan dan Gatekeeper
codesign -dv --verbose=4 HelloApp.app
codesign --verify --deep --strict --verbose=2 HelloApp.app
spctl --assess --type execute --verbose HelloApp.app
xcrun stapler validate HelloApp.app

# 6. Terbitkan
gh release create v1.2.0 HelloApp-1.2.0.zip appcast.xml
```

Manual notarization (bila script tidak dipakai):

```bash
ditto -c -k --keepParent --sequesterRsrc HelloApp.app HelloApp.zip
xcrun notarytool submit HelloApp.zip --keychain-profile "AC_PASSWORD" --wait
xcrun notarytool log <submission-id> --keychain-profile "AC_PASSWORD"
xcrun stapler staple HelloApp.app
```

## Jebakan

- **Binary tidak universal.** Tanpa `--arch arm64 --arch x86_64` (atau `lipo`), Apple Silicon atau
  Intel gagal menjalankan; cek dengan `lipo -archs`.
- **Hardened runtime tidak aktif.** Notarization menolak; `codesign` harus memakai
  `--options runtime` dan `--timestamp` (bukan hanya `--sign`).
- **Nested code tidak ditandatangani.** Framework, helper, dan binary di dalam `Resources/`
  harus ditandatangani dari dalam ke luar sebelum bundle; `--deep` tidak menggantikan urutan ini.
- **Zip salah untuk notarytool.** `zip -r` bisa merusak symlink/ekstensi; pakai
  `ditto -c -k --keepParent --sequesterRsrc`.
- **Notarization sukses tapi app tetap diblokir.** Lupa `stapler staple`; Gatekeeper offline
  butuh tiket yang ditempel ke bundle.
- **`sed -i` beda di macOS.** BSD sed butuh argumen setelah `-i` (`sed -i ''`), berbeda dari GNU.
- **Info.plist tidak lengkap.** `CFBundleExecutable`, `CFBundleIdentifier`, `CFBundleShortVersionString`,
  `CFBundleVersion`, dan `LSMinimumSystemVersion` harus cocok dengan isi bundle.
- **Bundle ID tidak cocok dengan sertifikat/entitlement.** Cek `codesign -dv` dan plist; ID yang
  berbeda dari yang didaftarkan membuat notarization gagal.
- **Debug build diangkut ke rilis.** `swift build` default debug; rilis harus `-c release`.
- **Appcast tanpa EdDSA.** Sparkle menolak update tanpa signature; `SUPublicEDKey` di Info.plist
  harus cocok dengan private key di keychain.
- **`xattr` bukan solusi.** `xattr -dr com.apple.quarantine` hanya untuk lokal; pengguna tidak
  boleh diminta mematikannya sebagai cara distribusi.

## Verifikasi

- `codesign --verify --deep --strict` exit 0; `spctl --assess --type execute` menerima bundle.
- `xcrun stapler validate` sukses setelah staple.
- `plutil -lint` bersih; `lipo -archs` menunjukkan arsitektur yang dijanjikan.
- Buka app dari hasil unduhan (bukan dari folder build) di mesin bersih.
- Jalankan ulang perintah kunci 2×; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/packaging.md
- references/release.md
- references/scaffold.md

## Sumber

- https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution — alur notarytool, staple, dan syarat hardened runtime.
- https://developer.apple.com/documentation/bundleresources/information-property-list — kunci Info.plist yang wajib.
- https://github.com/sparkle-project/Sparkle — Sparkle, appcast, dan signature EdDSA.
- https://github.com/Dimillian/Skills — sumber skill macos-spm-app-packaging beserta template.
