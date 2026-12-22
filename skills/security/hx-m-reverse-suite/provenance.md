# Provenance — merge 11 skill `reverse-skill-*`

## Asal

Klaster: 11 skill berawalan `reverse-skill-` di `security/` — salinan cermin korpus
`zhaoxuya520/reverse-skill` (Codex) yang diimpor 2026-12-18. Semua diarsipkan utuh ke
`skills-arsip/merge-20261220-000840/` (100 berkas, 885.778 B, `MANIFEST.json` + `restore.sh`)
sebelum satu pun dihapus.

| Sumber | Peran di router |
|---|---|
| `reverse-skill-reverse-engineering` | inti: triage, anti-analisis, pola, bahasa, tool dinamis/advanced |
| `reverse-skill-radare2` | perintah r2/rabin2, patch |
| `reverse-skill-apk-reverse` | unpack/decompile APK, Frida, hook bypass |
| `reverse-skill-firmware-pentest` | ekstraksi, emulasi, fuzz firmware |
| `reverse-skill-edr-bypass-re` | hook survey, ETW/AMSI, unhook |
| `reverse-skill-pentest-tools` | recon, web/API, template kasus, MCP |
| `reverse-skill-browser-automation` | agent-browser/Playwright, OpenReverse |
| `reverse-skill-case-review` | review traceability, fixity hash, handoff |
| `reverse-skill-diagram-generator` | diagram Mermaid/Graphviz/PlantUML/SVG |
| `reverse-skill-go-rust-reverse` | Go/Rust distrip |
| `reverse-skill-adapter` | kontrak RULES/scope, router platform |

## Tipe merge

- **M3 (langkah saling melengkapi)** — hampir seluruh klaster: satu rantai empat tahap
  (unpack → decompile → analisa → buktikan), tiap sumber mengisi satu atau dua tahap.
- **M4 (perkakas beda, tujuan sama)** — `radare2` vs `reverse-engineering/tools*`: disatukan jadi satu
  jalur perintah (rabin2/r2) dengan Ghidra/IDA sebagai alternatif.
- **M5 (platform beda, tujuan sama)** — hook Android (apk-reverse) vs hook Windows (edr-bypass-re):
  dipisah per bagian Frida dan Windows di tahap 4, prosedur bypass-nya tidak dicampur.
- **M1 (duplikat)** — `radare2` mengulang `rabin2` dari `reverse-engineering`; `apk-reverse` mengulang
  triage APK. Duplikat dicatat sebagai `DROPPED` di `parity.csv`, isi yang lebih lengkap dipertahankan.

## Yang ditingkatkan saat digabung

- Urutan tahap dipaku sebagai kontrak (tahap 3/4 boleh bergantian, 1–2 tidak boleh dilompati tanpa
  catatan) — sebelumnya tersebar sebagai "Alur" berbeda di 11 berkas.
- **Gerbang per tahap** (hash+`file`, `E-imports`/`E-exports`, alamat fungsi kunci, kontrol negatif)
  menggantikan 11 blok "Verifikasi" boilerplate yang isinya sama.
- Kontrak bukti tunggal: `E-*`, hash artefak, `quality`, review `--strict` — sebelumnya hanya ada di
  `case-review` dan tidak terhubung ke tahap analisa.
- Jebakan lintas alat dipaku di router (packed→import sampah, import terlalu bersih, urutan ETW→AMSI→unhook,
  hook sebelum `onCreate`, NVRAM saat emulasi) plus jebakan per tahap di berkas referensi.
- Pengganti alat dicatat (mis. `file`+`readelf`+`objdump` saat `r2` absen) supaya prosedur tetap jalan di
  VPS tanpa r2/jadx.

## Koreksi dari bukti eksekusi (tidak ada di sumber)

- Sumber `reverse-engineering` menaruh "Quick Wins" (`strings | grep flag`) di depan tanpa memperingatkan
  bahwa biner terpack membuat langkah itu menyesatkan. Router memindahkan cek hash/`file`/entropi ke
  tahap 1 sebagai gerbang sebelum percaya `strings`.
- `radare2/scripts/recon.ps1` hanya PowerShell; di VPS tanpa `pwsh`, `scripts/recon.sh` yang dipakai —
  router menyebut `.sh` lebih dulu.
- `case-review` memakai `workitems.md`, sementara sumber lain memakai `findings.md`; keduanya dipetakan
  di `05-buktikan.md` agar tidak ada berkas kasus yang "hilang" saat serah terima.

## Ringkasan sumber

Sembilan berkas `references/lama-*.md` menyimpan ringkasan per sumber (batas cakupan, perintah khas,
jebakan) sebagai jalur mundur bila berkas tahap kurang rinci untuk kasus tertentu. Berkas itu bukan
sumber kedua: urutan dan gerbang tetap milik berkas tahap 1–5.

## Lisensi

Semua sumber mencantumkan `license: MIT`, `author: kurasi-hermes`. Berkas upstream utuh (termasuk
`references/asli.md`) tetap ada di arsip; router memuat versi padatnya.
