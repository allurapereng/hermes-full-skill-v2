---
name: thick-client
description: "Use when testing thick-client desktop apps for flaws."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, thick-client, desktop, electron, dotnet, dll-hijack]
triggers:
  - "pentest aplikasi desktop tebal"
  - "audit Electron asar / .NET client"
  - "cari kredensial di config lokal aplikasi"
dependencies: [ilspycmd, mitmproxy, frida, 7z, strings]
metadata:
  hermes:
    category: security
    tags: [thick-client, desktop, reverse, proxy]
    related_skills: [dotnet-reverse, js-reverse, api-security, supply-chain-security]
---

# Thick Client Security Testing

Aplikasi desktop (Win/macOS/Linux) berjalan di mesin yang kontrolnya ada di tangan penguji: biner bisa
disalin, memori dibaca, config lokal dibuka, dan trafik diubah. Karena itu metodologinya berbeda dari
web: **trust boundary ada di klien**, dan setiap pengecekan di klien hanya "saran".

## When to use

- Ada installer/aplikasi desktop (C/S, Electron, .NET WinForms/WPF, Qt, Java, C++) dalam scope.
- Perlu menilai penyimpanan kredensial lokal, IPC, auto-update, atau pengecekan lisensi klien.
- Perlu melihat apakah endpoint "tersembunyi" yang dipanggil klien bisa dipakai tanpa UI resmi.
- Bukan untuk: aplikasi web murni (pakai `api-security` atau `web-class-playbook`); mobile
  (pakai `mobile-reverse`); reverse biner tanpa konteks aplikasi (pakai `ghidra-reverse` /
  `dotnet-reverse`).

## Pagar & batas

- Gunakan **akun uji** dan data uji, bukan akun produksi atau data pelanggan nyata.
- Backend yang dibicarakan klien (API, DB, licensing) harus tercantum di scope; layanan pihak ketiga
  butuh izin terpisah.
- Jangan membongkar proteksi lalu memakainya di produksi; PoC cukup di lingkungan uji.
- Jangan menyalin kunci privat/kredensial asli ke laporan — redaksi nilainya.
- Uninstall/ubah registry: catat langkah rollback sebelum menyentuh apa pun.

## Langkah kerja

1. **Scope dan lingkungan.** Minta installer versi yang sama dengan target, akun di setiap level
   (user, admin, service), dan daftar backend yang boleh diuji. Tulis OS, arsitektur, dan versi build.
2. **Inventaris paket.** Ekstrak installer (MSI/MSIX/NSIS/dmg/pkg): `7z x`, `msiextract`, atau
   `dpkg-deb -x`. Cari file `.dll`, `.exe`, `.asar`, `.jar`, `.config`, `.json`, `.db`.
3. **Identifikasi teknologinya.** .NET → `ilspycmd`; Electron → `package.json` + `app.asar`;
   native → `ghidra-reverse`; Java → `jar tf` + decompiler. Catat bahasa, compiler, dan packing.
4. **Surface lokal.** Cari rahasia dan logika di disk:
   `%APPDATA%`, `%LOCALAPPDATA%`, `ProgramData`, `HKCU\Software`, Keychain, `/etc` config,
   SQLite lokal, file log, cache, dan file temp. Cek permission file/direktori (siapa bisa menulis?).
5. **IPC dan privilege.** Named pipe, localhost socket, COM/DCOM, DBus. Tanya: apakah pipe punya DACL?
   Apakah service berjalan sebagai SYSTEM dan menerima input dari user biasa?
6. **DLL search order / loading.** Cari `LoadLibrary`/`LoadLibraryEx` tanpa path penuh dan tanpa
   `LOAD_LIBRARY_SEARCH_SYSTEM32`. Urutan pencarian Windows: direktori aplikasi → System32 →
   SysWOW64 → Windows → direktori kerja → PATH. Tulis di direktori mana user bisa menaruh DLL.
7. **Jaringan.** Arahkan klien ke proxy (Burp/mitmproxy). Bila TLS pinning, pakai Frida untuk
   membuka verifikasi sertifikat di proses uji; untuk Electron cek `app.commandLine` dan fuses.
8. **Auto-update.** Periksa URL update, apakah signature diverifikasi, dan apakah paket bisa disuntik.
   Ini temuan berdampak tinggi bila update diambil lewat HTTP atau tanpa validasi signature.
9. **Tulis temuan** dengan lokasi (path/registry key), reproduksi, dampak, dan perbaikan.

## Contoh

```powershell
# Permukaan lokal
dir /s /a "%APPDATA%\NamaApp"
reg query HKCU\Software\NamaApp /s
icacls "%PROGRAMDATA%\NamaApp"
Get-ChildItem "$env:LOCALAPPDATA\NamaApp" -Recurse -Include *.db,*.sqlite,*.log

# .NET: decompile
ilspycmd "C:\Program Files\NamaApp\NamaApp.exe" -o C:\work\decomp

# Electron: ekstrak asar dan lihat main/preload
npx @electron/asar extract "C:\Program Files\NamaApp\resources\app.asar" C:\work\app
jq '.name,.main,.version' C:\work\app\package.json
```

```bash
# Proxy untuk klien yang menghormati system proxy
mitmproxy -p 8080 --mode regular
# lalu set HTTP(S)_PROXY / konfigurasi proxy aplikasi ke 127.0.0.1:8080

# Cari URL dan kunci yang tertanam (string UTF-16 juga)
strings -a -el NamaApp.exe | grep -Ei 'https?://|api[_-]?key|secret|token' | sort -u | head
```

```python
# Frida: bypass pinning di proses uji (hanya untuk aplikasi berizin)
import frida, sys
script = """
Java.perform(function () {
  var X509 = Java.use('javax.net.ssl.X509TrustManager');
  // ... implementasi trust-all untuk sesi lab
});
"""
```

## Edge case

- **Packing/protector:** biner terenkripsi (Themida, VMProtect); dump setelah unpack atau analisis
  perilaku dulu, jangan klaim dari string saja.
- **Single-file .NET / NativeAOT:** IL tidak terlihat; perlu ekstraksi bundle atau analisis native.
- **Electron ter-hardening:** `EnableEmbeddedAsarIntegrityValidation` dan `OnlyLoadAppFromAsar`
  membuat perubahan asar menghentikan aplikasi (macOS ≥16, Windows ≥30). Catat sebagai hardening.
- **Named pipe ACL:** pipe bisa ada tetapi hanya admin yang boleh menulis; jangan anggap eskalasi.
- **Service lokal:** service sebagai SYSTEM yang menerima argumen dari user biasa adalah jalur
  eskalasi klasik; verifikasi dengan `icacls`/Procmon.
- **Database terenkripsi:** SQLCipher/DPAPI; kunci mungkin ada di memori — butuh dynamic analysis.
- **Update server di CDN bersama:** perubahan di CDN pihak ketiga di luar scope; catat sebagai risiko
  rantai pasok, uji dengan asumsi otorisasi SOUL N4.
- **Anti-debug/anti-VM:** aplikasi berhenti saat dianalisis; dokumentasikan, coba lingkungan berbeda.

## Kriteria selesai

- [ ] Versi build, OS, dan akun uji tercatat; backend dalam scope terverifikasi.
- [ ] Trust boundary digambar (proses, file, registry, IPC, jaringan, update).
- [ ] Setiap temuan punya path/registry key dan langkah reproduksi.
- [ ] Klaim "bypass" hanya disertai PoC di lingkungan uji, bukan produksi.
- [ ] Tidak ada kredensial asli di laporan; langkah rollback tercatat.

## Sumber

- Microsoft Learn — Dynamic-Link Library Security:
  https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-security
  (dibuka 2026-12-21) — urutan pencarian DLL dan DLL preloading attack.
- Electron — ASAR Integrity:
  https://github.com/electron/electron/blob/5a18433a04a06877dc3f26fbfcfa8ee0e9e93b3d/docs/tutorial/asar-integrity.md
  (dibuka 2026-12-21) — hash header asar, fuse `EnableEmbeddedAsarIntegrityValidation`.
- DarkPoint — Thick Client Penetration Testing Methodology:
  https://www.darkpoint.ca/blog/2026/09/05/Thick-Client-Penetration-Testing-Methodology
  (dibuka 2026-12-21) — fase scoping, lokal, jaringan, update.
- Checklist internal: `references/thick-client-checklist.md`.
