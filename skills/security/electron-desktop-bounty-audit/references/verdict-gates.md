# Verdict Gates per Kelas — audit Electron desktop

Gerbang putus-final per kelas serangan. GUGUR bila semua penentu terpenuhi; HIDUP bila satu penentu lolos tanpa kontrol.

## 1. UPDATE HIJACK
Penentu keputusan (urutan cek):
- Checksum unduhan WAJIB: cari `missing checksum` → throw; tanpa verifikasi hash = kandidat hidup.
- Endpoint prod dikunci ternary: `isPackaged && r!==A && r!==B ? PROD : r` — bila isPackaged, override apapun mati.
- Feed URL override gated: `isPackaged ? void 0 : env` — prod tidak bisa diarahkan.
- Endpoint di sisi renderer baked (`https://...` hardcode) — override runtime hanya ganti var yang tidak dipakai prod.
Verdict: checksum wajib + endpoint ternary locked + renderer baked = **GUGUR**.

## 2. SUPPLY CHAIN (download tool/CDN)
- Command interface: `"command"` adalah nama properti toolId terkurung (enum operasi) — TANPA argv passthrough = injeksi argv gugur.
- Katalog baked: schema Zod `strictObject` di chunk main + manifest berisi `sha256`/`path` per entri.
- Unduhan diverifikasi `sha256` katalog baked (throw mismatch) → env CDN base-URL override **kalah oleh hash**.
Verdict: hash-pinned + enum command = **GUGUR**; tanpa hash-verify + env override hidup = **RCE kandidat** (buktikan spawn path).

## 3. SANDBOX / PLUGIN
- Plugin via MessagePort (bukan contextBridge generik) = desain rapi → gugur.
- Bridge webview guest: HITUNG fungsi yang diekspos. 2 fungsi kecil (purchase-notify provider-gated + openExternal http/https) = gugur meski ada origin permanen-trusted.
- Permanent-trusted origin (mis. dev localhost) hanya bahaya bila bridge-nya KAYA dan pathname TIDAK digate (`isTrusted*Origin` + `pathname==='...'`).

## 4. IPC HANDLER TELANJANG
Urutan disiplin:
1. Definisi handler → fungsi inti (rantai fallback nama minified).
2. Schema input (zod?) — tanpa schema = catat.
3. Guard: identity window (`fromWebContents(sender)`), enum command, `senderFrame` check.
4. **JANGKAUAN**: siapa yang punya `ipcRenderer` penuh? Hanya renderer utama (trusted) = jangkauan tidak terbukti → hardening note, bukan finding. Webview guest/plugin terkurung contextIsolation + bridge terbatas = sama.
Contoh kelas: copy cookies browser + flag decryption elevated; tulis config eksekusi (MCP `command`).

## 5. FILE OPS (save/materialize/open-external)
- `showSaveDialog` = user memilih path → gugur.
- Materialize path: leading dots dibuang + `[^A-Za-z0-9._-]`→`_` + path dibangun dari hash ident + size cap → traversal gugur.
- OpenExternal: allowlist http/https + `confirmExecutableFileOpen` untuk file:/executable → gugur.

## 6. CUSTOM PROTOCOL
- Privileged scheme + handler: validasi path per segmen. Pola umum yang MENOLAK traversal: segmen `.`/`..`/awatan-titik ditolak (bukan cuma `startsWith('..')`).
- Deep-link `setAsDefaultProtocolClient` tanpa scheme terdaftar privileged = tidak ada jalur remote.

## 7. EXEC COMMAND / NAVIGASI
- Enum command wajib (map nama→fungsi) → injection gugur.
- Guard identity: window terdaftar + host + session cocok → pemanggilan lintas-window gugur.

## Format ledger final
```
# <slug> — LEDGER FINAL AUDIT STATIS
Metode: ekstraksi asar N berkas → bedah main/host/chunks (batch 1..K)
VERDICT: HONEST ZERO / TEMUAN n
Kelas dites → hasil (tabel 1 baris per kelas + bukti)
Hardening notes (TIDAK dikirim): ...
Kelas BELUM diuji (jujur): ...
Artefak: path batch + probe jaringan
```