---
name: browser-extension-reverse
description: "Use when auditing browser extensions and their code."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, browser, extension, chrome, manifest-v3, javascript]
triggers:
  - "analisa ekstensi chrome"
  - "audit crx manifest v3"
  - "malicious browser extension"
dependencies: [unzip, jq, python3, node]
metadata:
  hermes:
    category: security
    tags: [browser-extension, reverse, javascript, malware]
    related_skills: [js-reverse, malware-analysis, supply-chain-security]
---

# Browser Extension Reverse Engineering

Membedah ekstensi (Chrome/Edge MV2/MV3, Firefox) untuk menjawab: izin apa yang diminta, kode apa
yang jalan, data apa yang dikirim keluar, dan apakah ada pemuatan kode jarak jauh atau kebocoran.
Dipakai untuk audit keamanan, investigasi ekstensi mencurigakan, dan review supply-chain.

## When to use

- Ada ekstensi yang mencurigakan, dilaporkan pengguna, atau perlu dinilai sebelum dipakai di organisasi.
- Perlu memverifikasi apakah ekstensi membaca/mengubah data di semua tab (host permission `<all_urls>`).
- Perlu merekonstruksi alur signing/proxy/kripto yang diimplementasikan di ekstensi.
- Bukan untuk: halaman web biasa tanpa manifest ekstensi (pakai `js-reverse`); mengunduh ekstensi
  dari store dan menyalin kode berlisensi proprietary untuk redistribusi; menyerang pengguna ekstensi lain.

## Pagar & batas

- Hanya ekstensi publik atau yang dibagikan dengan izin; jangan memeriksa profil browser orang lain
  tanpa persetujuan.
- Muat ekstensi yang tidak tepercaya di profil Chrome terpisah (container/VM), jangan di profil kerja.
- Jangan mengeksekusi kode yang mencurigakan di host jaringan; blokir keluar dengan sandbox/proxy.
- Data pengguna (cookie, riwayat) yang terlihat saat debugging tidak boleh diekspor ke laporan; redaksi.

## Langkah kerja

1. **Dapatkan sumber.** Untuk CRX: ambil dari Chrome Web Store (crxviewer/Rob--W, atau unduh paket)
   atau dari folder profil (`~/.config/google-chrome/*/Extensions/<id>/<version>/`). Ekstrak:
   `unzip -d ext extension.crx` — bila offset CRX header mengganggu, cari signature `PK\x03\x04` dan
   potong dari offset itu, atau pakai `crxviewer`.
2. **Baca manifest.** `jq . ext/manifest.json`; catat `manifest_version`, `permissions`,
   `host_permissions`, `optional_host_permissions`, `content_scripts` (matches/world/run_at),
   `background.service_worker` (MV3) atau `background.scripts` (MV2), `web_accessible_resources`,
   `externally_connectable`, `declarative_net_request`, dan `update_url`.
3. **Triase izin.** `tabs`, `history`, `cookies`, `webRequest`, `debugger`, `nativeMessaging`,
   `scripting`, `clipboardRead` adalah yang berisiko tinggi; `activeTab` jauh lebih sempit.
   Petakan izin ke dampak: baca semua tab, intersepsi, eksekusi di halaman.
4. **Cari jalan keluar data.** Grep: `eval(`, `new Function`, `innerHTML`, `document.write`, `atob(`,
   `btoa(`, `fetch(`, `XMLHttpRequest`, `sendBeacon`, `chrome.storage`, `runtime.sendMessage`.
   Daftar endpoint remote dan data yang dikirim. Di MV3, eksekusi kode jarak jauh dilarang — cari
   `importScripts` atau script yang diinjeksi dari URL.
5. **Telusuri content script → service worker.** Catat pesan (`runtime.onMessage`), apa yang dikirim
   halaman ke background, apakah halaman bisa memanggil fungsionalitas (`externally_connectable`).
6. **Dynamic (di profil bersih).** `chrome://extensions` → Developer mode → Load unpacked; buka
   `chrome://serviceworker-internals` atau DevTools → Sources → service worker untuk breakpoint.
   Pantau Network saat browsing ke situs uji milik sendiri.
7. **Klasifikasikan.** Samples: permission creep, data exfil, remote code loading, obfuscated payload,
   affiliate/click fraud, credential theft. Simpan sampel hash + versi + tanggal.
8. **Laporan**: versi, hash, izin berisiko, endpoint, bukti (potongan kode / request), dampak,
   rekomendasi (blokir via enterprise policy, hapus, lapor ke store).

## Contoh

```bash
# 1) ekstrak CRX (potong header Cr24 bila unzip menolak)
python3 - <<'PY'
data = open("extension.crx","rb").read()
i = data.find(b"PK\x03\x04")
open("extension.zip","wb").write(data[i:])
print("zip offset", i, "size", len(data)-i)
PY
unzip -q -d ext extension.zip && jq '{manifest_version, permissions, host_permissions, content_scripts}' ext/manifest.json

# 2) permukaan jaringan & eksekusi dinamis
grep -rnE "eval\(|new Function|innerHTML|atob\(|fetch\(|sendBeacon|XMLHttpRequest" ext --include="*.js" | head -30
grep -rn "runtime.sendMessage\|onMessage.addListener\|externally_connectable" ext --include="*.js" | head

# 3) daftar host yang dihubungi
grep -rhoE "https?://[a-zA-Z0-9.-]+" ext --include="*.js" | sort -u | head -40
```

## Edge case

- **Service worker MV3 dihentikan Chrome:** worker hanya hidup saat ada event; buka DevTools segera
  setelah aksi atau jalankan dari `chrome://extensions` → "service worker" link.
- **Kode ter-obfuscate:** jangan buang waktu manual; cari string array dan `atob`/`String.fromCharCode`
  lalu serahkan ke `js-reverse` untuk deobfuscation.
- **Remote config/feature flag:** ekstensi bisa mengambil aturan dari server; catat URL config dan
  bagaimana ia di-cache (bisa berubah tanpa update versi).
- **Native messaging:** host binary terpisah di luar folder ekstensi; analisis terpisah — manifest
  hanya menyebut nama host.
- **Enterprise force-install:** kebijakan `ExtensionInstallForcelist` bisa membuat ekstensi muncul
  tanpa izin pengguna; periksa juga kebijakan browser.
- **MV2 legacy:** `webRequestBlocking` dan halaman background persisten; model ancamannya berbeda dari MV3.

## Kriteria selesai

- [ ] Versi, hash, dan sumber ekstensi tercatat.
- [ ] Manifest lengkap: izin, host, content script, background, web accessible resource.
- [ ] Data flow utama (masuk → diproses → keluar) terbukti dengan potongan kode/request.
- [ ] Klasifikasi risiko + rekomendasi (blokir/kebijakan/hapus) diberikan.
- [ ] Semua pengujian dinamis dilakukan di profil/VM terisolasi; data pengguna diredaksi.

## Sumber

- OWASP Browser Extension Vulnerabilities Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Browser_Extension_Vulnerabilities_Cheat_Sheet.html
  (dibuka 2026-12-21) — permission berlebih, data leakage, PoLP, `host_permissions` di MV3.
- crxviewer (Rob--W): https://github.com/Rob--W/crxviewer (dicari 2026-12-21) — melihat sumber
  ekstensi Chrome/Firefox tanpa memasangnya.
- mvx-audit: https://github.com/hyj28/mvx-audit (dicari 2026-12-21) — audit statis MV2/MV3 berulang.
- DoubleX (statically detecting vulnerable data flows):
  https://github.com/Aurore54F/DoubleX (dicari 2026-12-21).
- Checklist internal: `references/extension-analysis.md`.
