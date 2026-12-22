## Jalur massal: banyak bounty gratis dalam satu gelombang

Pipeline kanonik yang mengerjakan satu bounty dari nol sampai submit sudah ada dan **TINGGAL DIPAKAI** —
jangan menulis ulang: `/root/makefun/usang/mesin.py`. Ia mengerjakan urutannya sendiri (unduh kit → `init` di repo →
menjalankan sesi Hermes DI DALAM repo supaya transkrip terekam → bundle → `check` → `submit --no-wait`) dan menulis
setiap hasil ke `/root/makefun/hasil.jsonl` (append).

```bash
cd /root/makefun && python3 usang/mesin.py <slug> [<slug> ...]     # atau: --teks N / --kategori image N
```

- **Nama folder menipu.** Skrip ini berada di `usang/` (folder "usang" berisi juga `kirim_antrean.py`, `submit_antrean.py`,
  `lanjut.py`). Sebelum menyimpulkan sebuah mesin "sudah dihapus" dan menulis yang baru, cari di `usang/` — dasar-dasar
  pipeline itu justru di sana.
- **Kunci global menyerialkan lane paralel.** `mesin.py` memegang `flock` di `/tmp/makefun_mesin.lock`; N proses = tetap
  satu per satu. Yang terbukti: **klon per worker dengan jalur kunci berbeda** (`sed 's|/tmp/makefun_mesin.lock|/tmp/makefun_mesin_w1.lock|'`),
  tiap worker diberi daftar slug sendiri (bagi round-robin supaya tiap worker dapat campuran nilai tinggi + kecil),
  tiap klon `chmod +x`, diluncurkan sebagai proses terpisah dengan log per worker (`mesin-w<i>.log`).
- **Bukti pekerjaan = baris `hasil.jsonl` + `submission_id` di dalamnya**, bukan status proses: worker yang masih di
  baris `[1/5] sesi agent membangun entri` belum menghasilkan apa pun. Konsolidasi tabel dari `hasil.jsonl`, bukan dari narasi.
- **Kirim satu sub-agent pengawas** yang membaca log + `hasil.jsonl` tiap beberapa menit dan mengulang slug yang gagal
  karena sebab TEKNIS (bundle/check/sesi) dengan batas 2 ulangan per slug — perulangan oleh pengawas menyelamatkan entri yang
  hilang karena 401/429 sesaat. Entri yang sudah terkirim tidak boleh disentuh.
- Kuota tetap **per bounty** — "habiskan kuota harian" artinya **satu entri di sebanyak mungkin bounty gratis**, bukan
  sepuluh entri di satu bounty (yang terakhir dinilai). Jadi ukuran kolam = jumlah bounty dengan `entryFeeUsd` = 0,
  bukan angka kuota akun.

Detail sesi paralel & jebakannya: `references/d3-sesi-build-paralel-satu-proses-per-repo-b.md`.

