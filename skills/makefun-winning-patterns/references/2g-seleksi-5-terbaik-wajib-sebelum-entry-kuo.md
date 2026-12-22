# 2g. SELEKSI 5 TERBAIK — wajib sebelum entry (kuota 5/hari)

## 2g. SELEKSI 5 TERBAIK — wajib sebelum entry (kuota 5/hari)

Kuota RULES = **5 submission per entrant per UTC day** (10 in all per bounty). Karena itu entry tanpa seleksi
membakar kuota. Alat: `/root/makefun/seleksi_5.py` (menyaring SEMUA bounty open, skor 0–100, tulis
`SELEKSI-5.json` + `SELEKSI-5.md`, `--produksi` mengerjakan 5 teratas TANPA submit).

Formula skor (dipakai kode, bukan selera):
- **30% peluang uang = EV per entri** `hadiah ÷ submissionCount` **DAN 45% hadiah absolut** — keduanya wajib.
  Rasio saja membuang hadiah besar: bounty $1.325/33.281 entri (EV $0,0398) kalah skor dari mini $5/4.213 ($0,0012)
  padahal EV-nya 30× lebih besar. Hitung `s_ev` dari log(EV) + `s_abs` dari log(hadiah).
- 20% **kecilnya kolam** (<150 =100 · <400 85 · <1000 70 · <5000 45 · <20000 25 · ≥20000 10)
- 20% **kecocokan kategori** (Trading 100 · Security 85 · Growth 70 · Games 45 · Image 40 · Video 35)
  +25 bila `harnessKind=agent/v1` dan brief bicara model/rank/value/forecast (bentuk token-radar yang sudah kita buktikan)
- 15% **sisa waktu** (>72j 100 · >24j 85 · >12j 70 · sisanya 55)
Buang otomatis: entryFee > 0, bounty butuh modal/promosi, deadline < 6 jam, submission terakhir masih hidup.

**Tie-break wajib & eksplisit**: skor → EV per entri → hadiah absolut. Tanpa tie-break, urutan ditentukan
urutan file dan entri bernilai sama dipilih acak.

**Penilai akhir (`pilih_final.py`)** memeringkat SELURUH kandidat (antrean + hasil ANTRE) dengan:
30 gate check (0 fail wajib, pass ≥15) · 20 bukti repo (git bersih + HEAD==commit + bundle >100 KB) ·
20 kualitas judul (bukan judul brief, ada pembeda, tanpa jargon internal) · 30 pasar (EV + hadiah absolut).
PM2 `kurasi-antrean` menjalankannya tiap 30 menit dengan `--auto`: menulis ulang antrean hanya bila ada
yang lebih baik, dan **batal menulis** bila ada top5 yang gate-nya tidak bersih atau skor terendah < 60 —
kualitas antrean tidak boleh turun karena rotasi otomatis. Cadangan disimpan di `CADANGAN-5.json`,
riwayat tukar-menukar di `KURASI-RIWAYAT.jsonl`.

Realitas pasar yang terukur (25 Nov 2026, 100 bounty open): **62 hadiah < $5** · 8 ber-fee ·
kolam: 10 bounty <150 entri · 1 <400 · **0 di 400–1.000** · 82 di 1.000–5.000 · 7 di atas 20.000.
Artinya: bounty kolam kecil hampir selalu hadiahnya kecil; bounty $5+ kolamnya ribuan. Jadi pilih yang
**kolamnya paling kecil di antara hadiah yang layak**, bukan mengejar kolam <150 yang hadiahnya $1–2.

Alur wajib: `seleksi_5.py` → produksi 5 teratas tanpa submit → audit (`audit_sebelum_submit.py`,
check 0 fail, repo bersih, bundle sah) → **baru** 5 terbaik masuk antrean → `mf-antre` kirim saat kuota buka.

