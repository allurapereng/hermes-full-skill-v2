---
name: js-reverse
description: "Use when reversing or debugging front-end JavaScript."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, javascript, reverse, cdp, mcp, deobfuscation]
triggers:
  - "cari parameter penandatanganan di frontend"
  - "debug XHR / hook fungsi lewat CDP"
  - "deobfuscate bundle JavaScript"
dependencies: [js-reverse-mcp, node, chrome, webcrack]
metadata:
  hermes:
    category: security
    tags: [javascript, reverse-engineering, browser, cdp]
    related_skills: [web-class-playbook, dsl-vm-reverse, protocol-reverse]
---

# Reverse Engineering JavaScript Front-End

Reverse JS front-end bukan menebak nama fungsi di bundle. Alurnya: **observasi dulu** (network,
initiator, script), baru sampling minimal (breakpoint/xhr), baru rekonstruksi di Node, dan terakhir
baru deobfuscate. Tanpa urutan itu, hasilnya hanya tebakan.

## When to use

- Perlu menemukan parameter signature, enkripsi, atau field anti-bot dari request halaman.
- Perlu melihat siapa pemanggil sebuah XHR/fetch/WebSocket dan argumen apa yang dikirim.
- Perlu menjalankan ulang fungsi halaman di Node untuk menguji hipotesis.
- Bukan untuk: biner/APK native (pakai `ghidra-reverse` / `mobile-reverse`); VM/opcode kustom yang
  bukan JS biasa (pakai `dsl-vm-reverse`); target tanpa izin atau situs yang melarang pengujian.

## Pagar & batas

- Hanya target yang diizinkan; jangan menguji akun, token, atau data pengguna nyata.
- Jangan mencuri kredensial sesi; PoC cukup membuktikan parameter bisa dihitung ulang.
- Jangan menjalankan kode halaman asing di luar sandbox/VM; `eval` dan `new Function` bisa berbahaya.
- Jangan menyimpan kunci HMAC/secret ke laporan; redaksi dan tunjukkan lokasinya.
- Hormati rate limit; jangan menjadikan browser otomatis sebagai alat brute force.

## Langkah kerja

1. **Observe.** Buka halaman dengan MCP `js-reverse_new_page` / `js-reverse_navigate_page`, lalu
   `js-reverse_list_network_requests` untuk menemukan request target. `js-reverse_get_request_initiator`
   menelusuri pemanggil; `js-reverse_list_scripts` + `js-reverse_search_in_sources` mempersempit
   script. Catat: URL request, initiator, script yang dicurigai.
2. **Capture.** Sampling minimal: `js-reverse_break_on_xhr` (atau `js-reverse_evaluate_script` untuk
   pengamatan ringan), lalu `js-reverse_get_paused_info` untuk melihat scope dan argumen. Bila perlu
   `js-reverse_set_breakpoint_on_text` pada teks yang dikenali.
3. **Rekam evidence.** Simpan request/response (body, header relevan), stack, dan nilai argumen.
   Tandai data pribadi untuk diredaksi.
4. **Rebuild di Node.** Buat skrip yang memanggil fungsi hasil ekstraksi; tambahkan `window`,
   `document`, `navigator`, `crypto`, `localStorage` **hanya sesuai yang diamati**, satu patch per
   iterasi. Jalankan, bandingkan output dengan nilai dari halaman.
5. **Patch sampai cocok.** Iterasi berdasarkan error pertama dan divergensi pertama. Setiap patch
   dicatat (apa yang kurang, apa yang ditambah, hasil). Berhenti mem-patch bila sudah cukup untuk
   membuktikan klaim.
6. **Deep dive.** Bila perlu memahami jangka panjang: `webcrack` untuk unminify/unpack, AST untuk
   kontrol-flow flattening dan string array, hook `eval`/`Function` untuk VM.
7. **Catat hasil.** Tulis signature/algorithm, input-output, syarat token (mis. waktu, cookie,
   nonce), dan langkah reproduksi.

## Contoh

```bash
# Deobfuscate / unminify bundle (webcrack butuh Node 22 atau 24)
npx webcrack bundle.js -o out-dir
ls out-dir
# cari string atau nama fungsi kunci
grep -rn "sign\|nonce\|timestamp" out-dir | head -20
```

```javascript
// Node: stub minimal berdasarkan pengamatan halaman (bukan tebakan)
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync("out-dir/bundle.js", "utf8");

const sandbox = {
  window: { location: { href: "https://target.example/" } },
  navigator: { userAgent: "Mozilla/5.0", language: "id-ID" },
  document: { cookie: "session=test" },
  console,
};
vm.createContext(sandbox);
vm.runInContext(code, sandbox);
console.log(sandbox.window.__sign ? "hook terpasang" : "cari export lain");
```

```bash
# Fallback tanpa MCP: Chrome dengan CDP
chrome --headless=new --remote-debugging-port=9222 --user-data-dir=/tmp/prof about:blank
curl -s http://127.0.0.1:9222/json/list | jq '.[0].webSocketDebuggerUrl'
# lalu Runtime.evaluate / Debugger.setBreakpointByUrl lewat klien CDP
```

## Edge case

- **Anti-debug:** `debugger` loop, deteksi `devtools`; jawab dengan hook/override atau jalan di
  browser yang lebih tenang — jangan mengklaim gagal hanya karena satu breakpoint.
- **Proxy/`Function` constructor:** kode dibungkus Proxy yang mengubah `toString`; pakai AST atau
  `Debugger.evaluateOnCallFrame`.
- **Web Worker / Service Worker:** breakpoint di halaman utama tidak melihatnya; pilih target
  worker via CDP (`Target.getTargets`).
- **Source map hilang:** bundle satu baris; `webcrack` atau `js-beautify` dulu.
- **eval / new Function dinamis:** kode dirakit saat runtime; hook `eval` sebelum eksekusi.
- **WASM di dalam JS:** dekoder base64 → `\0asm`; pisahkan ke `dsl-vm-reverse` atau `ghidra-reverse`.
- **Time-based token:** signature kedaluwarsa; catat offset waktu klien vs server.
- **Fingerprint TLS/HTTP2:** signature bisa bergantung pada JA3/urutan header; ini di luar JS.
- **Halaman yang tidak bisa dibuka:** jangan mengarang; catat kegagalan akses.

## Kriteria selesai

- [ ] Ada bukti request asli (URL, payload, header) dan stack/initiator.
- [ ] Argumen fungsi terekam dari runtime, bukan dari tebakan.
- [ ] Skrip Node mereproduksi nilai yang sama dengan halaman (atau divergensi dijelaskan).
- [ ] Proses patch tercatat; tidak ada `window`/`crypto` yang ditambah tanpa bukti.
- [ ] Tidak ada token/sesi nyata di laporan; target dalam scope.

## Sumber

- js-reverse-mcp — README (39 tool, domain Network/Sources/Debug/Environment):
  https://raw.githubusercontent.com/zhizhuodemao/js-reverse-mcp/main/README_en.md (dibuka 2026-12-21).
- Webcrack — README (deobfuscator.io, unminify, unpack webpack/browserify; Node 22/24):
  https://raw.githubusercontent.com/J4k0xb/Webcrack/master/README.md (dibuka 2026-12-21).
- Chrome DevTools Protocol — Debugger domain:
  https://chromedevtools.github.io/devtools-protocol/tot/Debugger/ (dibuka 2026-12-21) —
  `Debugger.setBreakpointByUrl`, `evaluateOnCallFrame`, `getScriptSource`.
- Alur lima fase dan pemetaan tool: `references/bagian-6.md`, `references/bagian-5.md`.
  Referensi lain: `references/ast-deobfuscation.md`, `references/fallbacks.md`,
  `references/local-rebuild.md`, `references/env-patching.md`.
