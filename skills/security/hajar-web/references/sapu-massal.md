# Sapu massal — hajar semua program sekaligus

Dipakai saat perintahnya "hajar semua program gate ≤ N & biaya $0", bukan satu target.

## 1. Enumerasi program (HackenProof)
API berpaginasi: `total_items` + `next_page`, **20 per halaman** (limit diabaikan).
```python
base = "https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live"
# UA browser wajib: urllib default dibalas 403
# ikuti d['next_page'] sampai null; sleep 3 dtk antar halaman
```
Filter: `min_reputation_points <= N` **dan** `float(submission_cost) == 0`.
Simpan dua berkas: `queue/HP-LIVE-ALL.json` (semua) dan `queue/HP-GATE<N>-FREE.json` (terfilter) —
sesi berikutnya tidak perlu menarik ulang.

## 2. Ekstraksi aset: scope tidak selalu di API
`focus_area` sering **kosong** untuk program web. Fallback wajib: fetch halaman
`https://hackenproof.com/programs/<slug>` dan scan HTML-nya.

Jebakan yang sudah terbukti:
- **Batas baca.** `urllib.read(65536)` memotong halaman 300 KB → domain target di bagian dalam tidak
  terlihat dan program dilaporkan "tanpa aset" secara salah. Baca ≥ 600 KB untuk halaman program.
- **Host pihak ketiga ikut tertangkap.** Buang: `facebook|linkedin|forbes|w3.org|google|apple|
  amazonaws|s3\.|static\.|recaptcha|sumsub|banxa|onramper|hackenproof|github|medium|youtube`.
  Memindai host pihak ketiga = keluar scope dan bisa jadi insiden, bukan temuan.
- **Daftar exclusion operator.** Host yang pernah diputuskan "bukan target" (akademi, decoy, program
  yang dihentikan) harus masuk `EXCLUDE` di skrip, bukan diingat manual. Kalau tidak, mesin akan
  memprobe ulang aset yang sudah ditutup.

## 3. Bentuk orkestrator yang tahan lama
- State `queue/<NAMA>-STATE.json` berisi `done[]` + cursor → resume tanpa mengulang.
- Stop switch `queue/<NAMA>-STOP` dicek tiap putaran (jangan andalkan kill PM2).
- Ledger per program `targets/<slug>/findings/AUTO-<tanggal>.md` + satu baris JSONL hasil.
- **Verdict mesin harus "KANDIDAT BELUM DIVERIFIKASI"** — mesin hanya menandai pola, tidak mengklaim.
- Laju: 1 dtk/host, 8 dtk/program; klon repo dibatasi ukuran + timeout.
- Peluncur PM2 memakai loop bash yang memanggil skrip sampai antrean habis, bukan `--cron-restart`.

## 4. Setelah sapuan: naikkan kandidat, bukan menumpuk
Skor kandidat dari pola berisiko (ECRECOVER, SIGNATURE, UPGRADE, ACCESS-CONTROL, DELEGATECALL, BRIDGE,
ORACLE, ROUNDING, REENTRANCY, UNCHECKED). Ambil 2–3 teratas, turunkan ke protokol `hajar-kontrak`
(FASE 0–7) atau `hajar-web` (5 putaran). Repo raksasa (SDK/chain) menghasilkan skor tinggi dari volume,
bukan dari risiko — cek dulu apakah file yang tertandai memang memegang dana.

## 5. Kalau skrip diedit saat mesin berjalan
1. Setelah edit programatis, **grep baris penanda baru** di berkas. Patch lewat heredoc/regex bisa
   gagal senyap (`SyntaxError`) dan kode lama tetap jalan.
2. Restart layanan (`pm2 restart <nama>`) — proses lama tidak memuat kode baru.
3. **Validasi artefak yang sudah dihasilkan versi buggy**: baca ulang ledger, tandai slug yang hasilnya
   tidak masuk akal (host salah/terlalu sedikit), hapus dari `done[]`, hapus ledger-nya, biarkan mesin
   mengulang. Tanpa langkah ini, data buruk dianggap final.
