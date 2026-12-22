# 2n. Hukum geometri: informasi boleh bertambah, KOTAKNYA jangan

## 2n. Hukum geometri: informasi boleh bertambah, KOTAKNYA jangan

Satu bounty, satu basis, delapan entri, semua diskor server — tangga ini adalah bukti terkuat yang kita punya soal
apa yang menaikkan halaman bergambar:

```
dasar (29 cerita, 12 kartu bergambar, hero, footer 6,4 px)        97,7084
dasar + cerita 29→47 (kartu mengecil)                            97,6612
+ bar region + kotak koreksi, hero DITUKAR & huruf footer mengecil 96,3141
+ bar region + kotak koreksi, tidak ada yang bergeser            98,0407
+ 12 ilustrasi foto di pita kartu                                 97,7490
+ satu baris baru di masthead                                     97,9941
+ isi TEKS DEK yang sudah ada dengan aritmetika hari              98,1660  ← puncak
+ 2 cerita ditukar demi 2 region baru                             97,2946
+ judul lead diganti, kotak & ukuran sama                          97,7117  ← noise (1 SE)
```

**Aturan:** tambahan hanya menaikkan bila ia masuk ke kotak yang SUDAH ada (pita angka, footer, dek). Menambah
baris (masthead tumbuh → semua di bawahnya bergeser), menukar sistem gambar (foto vs simbol), mengecilkan huruf,
atau menukar cerita selalu turun — masing-masing −0,05 sampai −1,40. "Lebih lengkap" bukan argumen; juri menilai
halaman sebagai satu komposisi.

**Ambang noise ±0,5 pp — jangan bakar slot untuk itu.** dev rate dilaporkan bersama `se` (terukur 0,004–0,005), jadi
selisih di bawah ~0,5 pp masih di dalam satu SE: "turun 0,45" atau "naik 0,12" bukan arah, dan dua pembacaan entri
yang sama bisa berbeda tanpa ada yang berubah. Peningkatan sah = selisih > 2 SE **atau** perubahan kelas yang
berulang di beberapa entri. Kalimat, warna, dan hiasan di dalam kotak yang sama hampir selalu noise; blok informasi
baru di ruang yang sudah ada hampir selalu bergerak. Berhenti mengirim variasi setelah 2 entri berturut di dalam
pita yang sama, dan simpan sisa kuota.

**Bukti wajib sebelum kirim:** `ImageChops.difference(best, baru).getbbox()` harus jatuh **hanya di kotak yang
kautuju**. Bbox yang menyentuh blok lain = halaman bergeser = jangan kirim. Sertakan bbox itu di laporan; ia
membuktikan perubahan tanpa perlu dipercaya.

**Juri tiruan (model vision) bukan penentu — jangan optimasi ke dia.** Terukur dua kali: ia memilih versi yang
kemudian dinilai server LEBIH RENDAH (v3 di atas v1; v5 di atas v4 dengan "92 vs 84"), dan ia memberi satu halaman
yang sama nilai berbeda-beda antar panggilan. Penyebab yang pernah nyata: system prompt alat juri masih hardcode
kriteria bounty lain (fighting game) sehingga semua halaman dinilai dengan kacamata salah. Aturan: (1) periksa
system prompt alat sebelum memakainya lintas bounty; (2) perlakukan pilihannya sebagai **sinyal lemah**, bukan
target; (3) keputusan kirim hanya dari **skor server** dan, untuk pembanding, adu head-to-head melawan artefak
nyata yang sudah berperingkat. Alat ukur yang dipakai di sesi itu: `ukur.py` (warna_unik/jenuh/gelap/krem/baris/kontras),
`adu.py <A> <B>` (pilih A/B + alasan), `harness_winrate.py unduh|adu <slug> <png>` (unduh 10 teratas + 10 median
lalu hitung menang/kalah). Catatan penting: **gradien halus di atas simbol datar tidak menaikkan warna** (1.882 →
1.936 warna unik, juri menyebut dua halaman "pixel-identical"); yang menaikkan warna justru mengganti sistem gambar,
dan itu terbukti menurunkan skor (v5). Jadi jangan chase metrik warna juara.

