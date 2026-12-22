---
name: electron-desktop-bounty-audit
description: "Use when auditing an Electron desktop app for a bounty."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, electron, desktop, bounty, asar, ipc]
triggers:
  - "program bounty menyertakan desktop client Electron app"
  - "artifact resmi AppImage/dmg/exe/deb bisa diunduh publik"
  - "perlu memetakan IPC, contextBridge, updater, dan fuses Electron"
dependencies: [node, npx, python3, grep, unzip, 7z]
metadata:
  hermes:
    category: security
    tags: [electron, desktop, bounty, asar]
    related_skills: [thick-client, js-reverse, supply-chain-security]
---

# Electron Desktop Bounty Audit — statis-first, reachability-gated

Audit aplikasi Electron (desktop client/CLI) untuk bug bounty: unduh artifact resmi, ekstrak asar, petakan permukaan IPC/bridge/updater, putuskan verdict per kelas dengan gerbang bukti. Kelas dibayar umumnya RCE, sandbox escape, update hijack, data access — baca rules program dulu dan kerjakan HANYA yang in-scope.

## When to use

- Program bounty menyebut desktop client / Electron app / CLI plugin sebagai scope.
- Artifact resmi bisa diunduh publik (AppImage, dmg, exe, deb).
- Perlu memeriksa konfigurasi keamanan Electron: `contextIsolation`, `sandbox`, `nodeIntegration`, `webSecurity`, fuses integritas ASAR.
- Ada sinyal CVE Electron/Chromium yang perlu dicek versinya (mis. CVE-2025-55305, ASAR integrity bypass lewat modifikasi resource pada app dengan `embeddedAsarIntegrityValidation` + `onlyLoadAppFromAsar`).

Bukan untuk: audit web/API biasa (pakai `hajar-web`); reverse biner non-Electron (pakai `hx-m-reverse-suite`); audit thick-client non-Electron (pakai `thick-client`); menilai supply chain npm (pakai `supply-chain-security`).

## Workflow (urutan wajib)

1. **Baca rules program** — catat kelas yang DIBAYAR (bukan semua temuan menarik dibayar). Kerjakan hanya aset in-scope.
2. **Unduh artifact resmi** dari CDN bawaan app (bukan mirror pihak ketiga), simpan di `/root/<slug>-audit/`.
3. **Ekstrak**:
   - AppImage: `./App.AppImage --appimage-extract` → `squashfs-root/resources/app.asar`.
   - Asar: `npx @electron/asar extract app.asar out/`; bila CLI npx bermasalah, require langsung lib dari cache npx: `require('<cache>/node_modules/@electron/asar/lib/asar.js').extractAll(...)`.
   - Verifikasi jumlah berkas + ukuran sebelum mulai bedah.
4. **Petakan permukaan** (semua hasil grep → redirect berkas kecil, lihat Pitfall #1):
   - IPC: `grep -oE '\.handle\([A-Za-z_$][A-Za-z0-9_$]*\.[A-Za-z]+,' main/*.js | sort -u` → daftar channel; hitung berapa yang ber-guard.
   - Bridge: `grep -rE 'exposeInMainWorld|contextBridge|MessagePort' preload/ plugin*/`.
   - Webview/preload: daftar `.cjs` preload + allowlist origin (regex domain) + guard pathname/origin (fungsi `isTrusted*`).
   - Updater: `app-update.yml`, `setFeedURL`, ternary endpoint, checksum, env override.
   - Supply chain: katalog/manifest tool, `sha256`/`digest`, env `process.env.<PREFIX>_*` (CDN/feed base).
   - Protokol: `registerSchemesAsPrivileged`, `setAsDefaultProtocolClient`, handler `protocol.handle` + validasi path.
5. **Bedah kelas satu per satu** dengan gerbang verdict di `references/verdict-gates.md`. Untuk tiap kandidat, ekstrak: definisi fungsi (nama minified), schema input (zod?), guard identity (senderFrame/window check), dan SIAPA yang bisa memanggilnya.
6. **Reachability discipline** — sebelum menyebut handler telanjang temuan: buktikan jangkauan dari konteks untrusted (webview guest, plugin sandbox, origin remote). Renderer utama = trusted; boundary contextIsolation + preload terbatas = jangkauan TIDAK terbukti → downgrade jadi hardening note, bukan finding.
7. **Ledger final** di `targets/<slug>/findings/LEDGER-FINAL-<tgl>.md`: verdict per kelas + bukti kode + hardening notes terpisah + daftar kelas BELUM diuji. Honest zero hanya sah dengan daftar itu.
8. **Laporan**: hanya temuan lolos gerbang (jangkauan + dampak terbukti, validasi 3x), format EN siap-tempel, owner yang submit.

## Perintah kunci

```bash
# Versi Electron/Chromium: cek package.json atau --version
node -p "require('./resources/app/package.json').version" 2>/dev/null || \
  ./App.AppImage --version 2>/dev/null

# Ekstrak dan baca fuses (embeddedAsarIntegrityValidation, onlyLoadAppFromAsar, RunAsNode)
npx @electron/asar extract resources/app.asar out/
npx @electron/fuses read --app resources/app.asar

# Cari konfigurasi jendela & preload tanpa membuka 90MB ke konteks
grep -nE "contextIsolation|nodeIntegration|sandbox|webSecurity|allowRunningInsecureContent" \
  main/*.js > /tmp/$SLUG-window.txt 2>&1; wc -c /tmp/$SLUG-window.txt

# Daftar channel IPC dan pemakaian bridge
grep -oE '\.handle\([A-Za-z_$][A-Za-z0-9_$]*\.[A-Za-z]+,' main/*.js | sort -u > /tmp/$SLUG-ipc.txt
grep -rE 'exposeInMainWorld|contextBridge|MessagePort' preload/ plugin*/ > /tmp/$SLUG-bridge.txt 2>&1
```

Versi yang dipakai saat ditulis (2026-12): Electron **v45.8.2**; panduan resmi menekankan `contextIsolation: true`, `sandbox: true`, `nodeIntegration: false`, validasi `senderFrame` di handler IPC, dan CSP ketat. CVE-2025-55305 (ASAR integrity bypass lewat modifikasi resource) hanya berdampak bila fuse `embeddedAsarIntegrityValidation` + `onlyLoadAppFromAsar` aktif; diperbaiki di 35.7.5, 36.8.1, 37.3.1, 38.0.0-beta.6.

## Pitfalls

1. **Grep stdout pada berkas minified single-line raksasa (±90MB) SELALU gagal masuk konteks** → WAJIB redirect `> /tmp/<slug>-batchN.txt 2>&1`, cek `wc -c`, baru `read_file`. Ini prosedur anti-demotion; tidak melakukannya = hasil batch hilang dan kerjaan ulang.
2. **Read hasil pun bisa hilang saat kompaksi** → ekstrak temuan inti ke pesan/ledger SEBELUM lanjut batch; file mentah tetap di disk dan bisa dibaca ulang.
3. **Nama minified hilang-hilang**: cari definisi dengan rantai fallback `function X(` → `\bX\s*=` → `\bX\s*=\s*(async\s+)?\(`; bila tidak ada di main, cari di `chunk-*.js` (webpack memecah). Satu pattern gagal = geser pattern, jangan simpulkan 'tidak ada'.
4. **Env override ≠ RCE otomatis**: env base-URL override hanya berbahaya bila KONTEN tidak diverifikasi. Cari dulu verifikasi sha256/digest terhadap katalog baked — hash-pinned catalog menggugurkan env override.
5. **Trusted origin permanen (localhost dev) bukan temuan bila bridge-nya kecil + pathname digate** — hitung fungsi yang benar-benar diekspos ke origin itu dulu.
6. **Config-writer tanpa schema (mis. MCP `command`) = rantai RCE TIGA SYARAT**: tulis mentah √, spawn host membaca config itu √, jangkauan untrusted terbukti √ — kurang satu = hardening note.
7. **Jangan jalankan binari target** di VPS hanya untuk 'mencoba' — audit statis + probe jaringan read-only terhadap endpoint publik sudah memadai untuk mayoritas kelas; uji dinamis GUI tidak ada di VPS headless.
8. **Uji path traversal di custom protocol**: validasi `..` sering berbentuk 'segmen tidak boleh diawati titik' — baca logika resolusinya, jangan asumsikan dari nama fungsi.
9. **Fuses aktif ≠ aman**: CVE-2025-55305 membuktikan integritas ASAR bisa dilewati lewat modifikasi resource; cek versi Electron, bukan hanya status fuse.

## Output

- Ledger final + verdict tabel per kelas; honest zero wajib disertai kelas belum diuji.
- Laporan bahasa Inggris gaya peneliti manusia, form siap-tempel per kolom platform, owner submit sendiri.
- Detail gerbang verdict per kelas: `references/verdict-gates.md`.

## Guardrail

- Jangan menembak aset di luar scope program; artifact dari mirror pihak ketiga tidak dihitung.
- Jangan menjalankan binari target di VPS produksi; gunakan VM/isolasi bila uji dinamis diperlukan.
- Jangan menyebut temuan tanpa bukti jangkauan dari konteks untrusted + dampak konkret.
- Jangan menulis "0 temuan" tanpa daftar kelas yang belum diuji.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Cocokkan versi Electron di artifact dengan versi yang rentan CVE yang dikutip.

## Sumber

- Electron Security (checklist resmi: contextIsolation, sandbox, IPC validation) — https://www.electronjs.org/docs/latest/tutorial/security
- NVD CVE-2025-55305 (ASAR Integrity Bypass via resource modification) — https://nvd.nist.gov/vuln/detail/cve-2025-55305
- Trail of Bits, "Subverting code integrity checks to locally backdoor Signal, 1Password, Slack, and more" (Sep 2025) — https://blog.trailofbits.com/2025/09/03/subverting-code-integrity-checks-to-locally-backdoor-signal-1password-slack-and-more/
- Trail of Bits, flatt.tech: RCE in chat tool via obsolete Electron feature — https://flatt.tech/research/posts/escaping-electron-isolation-with-obsolete-feature
