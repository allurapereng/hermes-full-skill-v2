# lanjutan

   (47 sesi kerja) padahal tahap submit patah (4 diterima dari 47) — angka per tahap yang menunjukkan di mana
   kebocoran, dan mesin dengan 15 siklus beruntun "kandidat 0" harus dipause/debug, bukan dibiarkan berputar.
11. **`online` bukan bukti bekerja**: status proses hanya bilang prosesnya hidup (pernah online tapi log
   `Permission denied`; pernah online tapi tidur menunggu kuota). Sehat = ada baris log baru dalam ~2× jadwal
   mesin itu — dan tiap mesin menulis ke berkas berbeda (wrapper `.sh` sering menulis ke berkasnya sendiri,
   bukan `~/.pm2/logs/*-out.log`). Ukur `mtime` log terhadap jadwal, restart hanya yang benar-benar basi;
   di VPS ini otomatis oleh `/root/ladang/jaga_mesin.py` (PM2 `jaga-mesin`, 10 menit, saklar `JAGA-STOP`).

12. **Kesiapan kanal bayar dibuktikan, bukan diasumsikan**: dompet tertaut ≠ identitas payout terdaftar di
   platform (field payout seperti `fluxa_agent_id` bisa hanya bisa diisi lewat UI web — semua metode API menolak),
   dan saldo tampak ≠ saldo bisa ditarik (`bonus_balance` internal ≠ `earnings`). Sebelum menghitung “uang yang
   akan datang”, baca field payout platform + saldo yang benar-benar withdrawable; kalau tidak, mesin bekerja
   penuh tapi hasilnya nol dan penyebabnya tak terlihat di log.

13. **Pilih board dengan pembagi kecil, TAPI jangan buang hadiah besar**: peluang dinilai dari **dua** hal —
   EV per entri (hadiah ÷ pesaing) **dan hadiah absolut**. Rasio saja membuang uang: board $1.325 dengan 33.000
   entri (EV $0,0398) kalah skor dari board $5 dengan 4.213 entri (EV $0,0012) padahal EV-nya 30× lebih besar.
   Pakai keduanya (EV dari log + hadiah dari log), lalu **tie-break eksplisit: skor → EV → hadiah absolut**

> lanjut: `references/hukum-verifikasi-klasifikasi-kegagalan-d-2.md`

