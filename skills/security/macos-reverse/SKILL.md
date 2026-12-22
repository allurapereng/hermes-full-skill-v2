---
name: macos-reverse
description: "Use when reversing macOS apps and Mach-O binaries."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, macos, mach-o, reverse-engineering, codesign, entitlements]
triggers:
  - "reverse mach-o macos"
  - "cek entitlements codesign app"
  - "analisa aplikasi macos"
dependencies: [otool, codesign, nm, lldb, lipo, spctl]
metadata:
  hermes:
    category: security
    tags: [macos, macho, reverse, codesign]
    related_skills: [mobile-reverse, ghidra-reverse, malware-analysis]
---

# macOS / Mach-O Reverse Engineering

Membedah app bundle, dylib, dan Mach-O: tanda tangan & entitlements, arsitektur, simbol, dependensi,
lalu dekompilasi dan (bila perlu) dynamic debugging. Urutan: metadata → statik → dinamik.

## When to use

- Ada `.app`, Mach-O universal, dylib, framework, atau LaunchAgent/Daemon dalam scope.
- Perlu menjawab: apakah app di-hardened, entitlement apa yang diminta, library apa yang dimuat,
  dan apakah ada perilaku TCC/jaringan yang mencurigakan.
- Perlu menganalisis malware macOS atau aplikasi pihak ketiga untuk mencari kelemahan.
- Bukan untuk: IPA/iOS (pakai `mobile-reverse`); biner Linux/Windows (pakai `ghidra-reverse` /
  `hx-m-reverse-suite`); audit kepatuhan macOS (pakai checklist hardening).

## Pagar & batas

- Hanya sampel yang diizinkan; jangan menjalankan malware macOS di mesin kerja — pakai VM terisolasi.
- Jangan memodifikasi app yang ditandatangani untuk didistribusikan; re-sign hanya untuk lab.
- Debugging butuh `get-task-allow` atau SIP dimatikan; perubahan sistem hanya di mesin lab, bukan
  workstation utama. Catat bila SIP/AMFI dilemahkan.
- Jangan mengekspor data pengguna dari sampel; laporkan hash dan potongan yang relevan.

## Langkah kerja

1. **Identitas & arsitektur.** `file App.app/Contents/MacOS/App`; `lipo -info` untuk universal
   (x86_64/arm64/arm64e); `otool -hv` untuk header (flags seperti `MH_PIE`, `MH_HARDENED_RUNTIME`).
2. **Tanda tangan & entitlements.** `codesign -dv --verbose=4 App.app` (TeamIdentifier, flags,
   CodeDirectory), `codesign -d --entitlements :- App.app`, `spctl -a -vv App.app 2>&1`,
   `csrutil status`. Perhatikan `com.apple.security.cs.disable-library-validation`,
   `allow-jit`, `allow-unsigned-executable-memory`, `get-task-allow`.
3. **Dependensi & simbol.** `otool -L` untuk LC_LOAD_DYLIB dan `@rpath`; `nm -u` untuk import;
   `strings -n 6` untuk URL, nama XPC, path TCC. Di app bundle periksa `Info.plist` (`LSEnvironment`,
   `NSAppleEventsUsageDescription`, `SMPrivilegedExecutables`).
4. **Dekompilasi.** Ghidra/Hopper/IDA; untuk Objective-C pakai `class-dump`/`dsdump`, Swift pakai
   `swift-demangle`/demangle. Cari fungsi terkait auth, keychain, jaringan, dan IPC (XPC, Mach ports).
5. **Dinamik (VM lab).** `lldb -n App` atau Frida; `fs_usage`/`log stream --predicate` untuk file dan
   log; proxy jaringan bila perlu. Jika hardened runtime memblokir attach, dokumentasikan dan gunakan
   static-only atau re-sign salinan lab.
6. **Bundle & persistensi.** Periksa LaunchAgents/Daemons (`plist` + `ProgramArguments`), login items,
   `SMJobBless` helper, dan `TCC.db` bila relevan. Cocokkan dengan signature helper.
7. **Tulis laporan**: arsitektur, status signing/notarization, entitlement berisiko, dependensi,
   simbol/fungsi kunci, IOC (path/hash/domain), dan batasan analisis.

## Contoh

```bash
APP=/Applications/Vendor.app
file "$APP/Contents/MacOS/Vendor"
lipo -info "$APP/Contents/MacOS/Vendor"
codesign -dv --verbose=4 "$APP" 2>&1 | head -20
codesign -d --entitlements :- "$APP" 2>/dev/null
spctl -a -vv "$APP" 2>&1
otool -L "$APP/Contents/MacOS/Vendor" | head -20
nm -u "$APP/Contents/MacOS/Vendor" | head -30

# cari string yang mencurigakan
strings -n 8 "$APP/Contents/MacOS/Vendor" | grep -Ei "http|token|keychain|/Library/" | head -30

# dynamic: attach ke salinan lab (butuh izin debugger)
lldb -n Vendor -o "image list" -o "bt" -o "quit"
```

## Edge case

- **Hardened runtime + SIP:** attach/debug gagal; `codesign -d --entitlements` tetap jalan. Jangan
  matikan SIP di mesin kerja.
- **arm64e / PAC:** pointer dan alamat di Ghidra bisa perlu penyesuaian; verifikasi di lldb.
- **Universal binary:** pastikan menganalisis slice yang benar (`lipo -extract arm64`).
- **App yang di-patch:** setelah mengubah biner, tanda tangan batal; re-sign ad-hoc
  (`codesign --force --sign - App.app`) hanya untuk salinan lab.
- **dyld shared cache:** system library tidak ada sebagai file terpisah; perlu tools ekstraksi
  (mis. dyld-tools) sebelum static analysis.
- **Notarization:** `spctl` rejected meski `codesign` valid → status notarization/stapling perlu dicek
  terpisah; bukan bukti malware.

## Kriteria selesai

- [ ] Arsitektur, hash, dan status signing/notarization tercatat.
- [ ] Entitlements dan library yang dimuat didaftar; yang berisiko ditandai.
- [ ] Simbol/fungsi kunci dan alur yang relevan diidentifikasi dengan alamat/nama.
- [ ] Analisis dinamis (bila dilakukan) di VM lab; perubahan SIP/AMFI dicatat.
- [ ] IOC dan batasan analisis ditulis jujur.

## Sumber

- HackTricks — macOS Apps: Inspecting, debugging and fuzzing (dicari 2026-12-21;
  https://hacktricks.wiki/en/macos-hardening/macos-security-and-privilege-escalation/ — halaman
  subpath berubah, 404 saat dibuka, jadi hanya dipakai sebagai rujukan pencarian).
- igris — Reading Mach-O Binaries: The macOS Reverse Engineering Toolkit:
  https://blog.igris.red/macos/2026/04/01/reading-mach-o-binaries-the-toolkit.html (dibuka 2026-12-21) —
  `codesign -dv`, format bundle, entitlements.
- macosx-audit (checks read-only untuk hardening/persistensi):
  https://github.com/3h4x/macosx-audit (dibuka 2026-12-21).
- dyld-tools: https://github.com/jclay/dyld-tools (dicari 2026-12-21) — ekstraksi dyld shared cache.
- Checklist internal: `references/macho-triage.md`.
