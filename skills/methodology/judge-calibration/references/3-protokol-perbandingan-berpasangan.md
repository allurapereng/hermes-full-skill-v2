## 3. Protokol perbandingan berpasangan

`pairwise.py` menjalankan N perbandingan, mengacak urutan tiap kali, dan
melaporkan: win rate, **selang Wilson 95%**, **bias posisi**, dan skor rata-rata
ala make.fun.

```bash
pairwise.py --a out/v7.png --b out/v9.png --n 12 --juri 'python3 juri_saya.py'
pairwise.py --a a.txt --b b.txt --n 8 --juri 'python3 ~/makefun/ai3.py glm --berkas'
```

Bukti bahwa protokol ini perlu (uji dengan juri tiruan):

| Uji | Hasil |
|---|---|
| A 4.000 B vs B 100 B, juri memilih yang lebih besar | 10/10 menang A, selang 0,722–1,0 |
| **A dan B identik**, juri selalu memilih yang pertama | **7/10 "menang" (70%)**, bias posisi **1,00**, selang 0,397–0,892 → alat menyimpulkan *tidak bisa dibedakan* |

Pelajaran: juri yang selalu memilih yang pertama memberi "win rate 70%" untuk
dua berkas yang **sama**. Tanpa selang dan tanpa bias posisi, angka itu akan
dipakai sebagai bukti perbaikan.

Aturan keputusan:
- Selang memuat 0,5 → **tidak bisa dibedakan**; jangan klaim perbaikan.
- Butuh ≥ 10 perbandingan sebelum menyebut angka; ≤ 6 hanya arah.
- Bias posisi > 0,7 → curigai juri (dan prompt-nya), bukan karya.

