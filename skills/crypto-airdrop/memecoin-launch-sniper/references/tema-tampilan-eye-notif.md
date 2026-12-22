# Tema tampilan notif "EYE" (hoodsniper)

Pakai saat operator minta notif grup lebih enak dilihat ("tampilan eye", "biar menarik dan bagus").
Prinsip: **murni TAMPILAN** — gerbang beli, skor, filter, keputusan notif TIDAK disentuh.

## Modul tema (baru)
`sniper/intel/eye.py` — fail-soft, cuma impor `time`. Semua fungsi balikin string/list;
kalau error balikin bentuk paling sederhana supaya notif lama tetap jalan.

| Fungsi | Hasil |
|---|---|
| `ch(obj, default)` | nama jaringan dari objek token (aman kalau None) |
| `garis(n=15)` | `━━━━━━━━━━━━━━━` |
| `kepala(ch, ikon, judul, sub="")` | `[banner, garis, judul, ""]` → banner `👁 <b>SNIPER EYE</b> · <b>SOLANA</b> 👁` |
| `bagian(ikon, teks)` | `["", garis, "📊  <b>DATA</b>"]` |
| `baris(ikon, label, nilai, catatan, akhir)` | `├ ⭐ skor koin <b>88 ▰▰▰▰▱</b>` (akhir=True → `└`) |
| `anak(teks, akhir)` | `  └ teks` (baris anak satu tingkat lebih dalam) |
| `pita(nilai, maks=100, kotak=5)` | bar visual `▰▰▰▰▱` |
| `kaki(catatan, waktu=None, chain="")` | `["", garis, catatan, "👁 <i>sniper eye · SOLANA · 13/10/26 00.52</i>"]` (`waktu=False` → tanpa jam) |

## Titik pasang
- `sniper/gates/layak_beli.py` → `notif()`:
  header banner + judul, `_EYE.garis()` sebelum blok SCAN, blok `📊 DATA` (semua angka lama dipertahankan,
  cuma dibungkus `_EYE.baris`), judul bagian `🌐 SUMBER`, judul blok syarat
  `blok_syarat(info, v, judul="🛡 SYARAT BOT")`, baris anak `_EYE.anak(...)` untuk `dibuat:` website/X,
  **label KUAT → `b.insert(3, ...)`** (header baru 4 baris; kalau tetap `insert(2)` label nyempil DI ATAS judul), kaki `_EYE.kaki(...)`.
- `sniper/orchestrator.py` → 7 banner: PONS V2, JAHAT pantau, JAHAT fresh (TANPA `te` → `_EYE.kepala("", ...)`),
  JAHAT pembeli, AMAN, NAIK, ALARM.
- Import: `from .intel import eye as _EYE` (orchestrator) / `from ..intel import eye as _EYE` (gates/).

## Cara pasang
`tools/pasang_eye.py` — patch berbasis **NOMOR BARIS + PENJAGA substring**; `python3 tools/pasang_eye.py lb|or`.
Backup otomatis ke `backups/<file>.<TS>-pre-eye`. Pitfall (semua pernah kejadian):
1. **Nomor baris gampang meleset** — `grep -nE "b = \\[" file | grep -E "PONS|JAHAT|AMAN|NAIK|ALARM"` dulu; penjaga substring bikin patch BATAL (aman), bukan merusak file.
2. **Apply DESCENDING** (baris besar dulu) supaya nomor baris di bawah tidak bergeser.
3. Penjaga yang memuat em-dash/emoji harus **KARAKTER ASLI**; menulis `\u2014` literal = tidak ketemu (bikin orchestrator batal 2x).
4. Setelah patch: `python3 -m py_compile` + tes import + restart PM2. Kalau lupa restart, bot masih pakai kode lama.

## Verifikasi (wajib, jangan cuma py_compile)
1. `tools/uji_eye_kartu.py` — render **kartu asli** lewat `LayakBeli.__new__(LayakBeli)` (tanpa `__init__`)
   + bot stub (`cfg={"scan_blok": False}`, `_notif` cetak, `_angka`/`_pemegang`/`_rug_lolos`/`_jahat_lolos`/`_kuat` di-stub). TIDAK mengirim apa pun.
2. `tools/uji_eye.py` — kirim **contoh tampilan** ke grup (chat dari `config/sniper.json:notif_chat_id`); WAJIB pakai `/root/hoodsniper/.venv/bin/python` (httpx cuma di venv bot).
3. Bukti jalur asli dari log: baris `[notif] TERKIRIM ke grup — 👁 <b>SNIPER EYE</b>...` (baris pertama pesan = banner baru).

## Balikin tampilan lama
`cp backups/<nama>.<TS>-pre-eye <nama>` → `pm2 restart hoodsniper`.
