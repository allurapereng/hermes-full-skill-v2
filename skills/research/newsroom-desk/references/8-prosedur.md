## 8. Prosedur

1. Panen: `feed_harvest.py --daftar feeds.txt --jam 24 --out kandidat.jsonl`.
2. Saring: buang item tanpa jam, tanpa angka, atau bertema bukan peristiwa.
3. Untuk tiap kandidat terpilih: buka sumbernya, salin **satu kalimat sumber**
   ke berkas bukti (bukan ringkasan sendiri).
4. Tulis draf (judul ≤ 34 char + lede berangka + 8–40 butir).
5. `claim_check.py --draf draf.md --bukti kandidat.jsonl bukti/*.md --ketat`
   → setiap angka TANPA SUMBER harus dibuang atau diberi atribusi.
6. Periksa tanggal: setiap baris punya jam UTC + WIB.
7. Terbitkan; simpan draf, bukti, dan keluaran claim_check di laporan.

