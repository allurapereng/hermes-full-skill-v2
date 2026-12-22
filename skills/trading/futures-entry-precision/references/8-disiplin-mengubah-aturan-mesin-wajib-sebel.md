# 8. Disiplin mengubah aturan mesin (wajib sebelum menyentuh parameter)

## 8. Disiplin mengubah aturan mesin (wajib sebelum menyentuh parameter)

Setiap perubahan aturan entry/exit lulus tiga gerbang, dan klaim lama diuji ulang — tidak diwarisi:

1. **Backtest dua sampel.** Hipotesis yang menang di satu potong data wajib diuji pada potongan kedua (koin lain /
   rezim lain). Contoh gugur: lokasi range 25/75 menang +$2,30 di sampel A, lalu −$1,44 di 22 koin baru → tidak dipakai.
2. **Terapkan hanya bila expectancy naik DAN drawdown tidak lebih buruk.** Kalau tidak ada yang lulus, biarkan mesin
   apa adanya dan laporkan "tidak ada yang menang" — itu hasil, bukan kegagalan.
3. **Satu perubahan per putaran**, lalu arsipkan state dan reset pembukuan supaya efeknya terbaca dari sampel bersih.

Klaim yang SUDAH gugur — jangan diajukan lagi tanpa data baru:

| klaim | hasil uji |
|---|---|
| `KUAL_MIN=0` lebih baik | exp +$0,09 vs +$1,32 (versi penuh −$0,61, net −$311,9) |
| ATR band 0,30–0,80 → EV +$1,20 | tidak tereproduksi; ember 0,65–0,80 tetap rugi |
| TP1 1,1×ATR (backtest lama) | backtest itu tanpa gerbang lokasi/VWAP; dengan gerbang, TP 1,9×ATR menang |
| "jam 04/08 WR 0%" | asalnya 2 trade hidup; tidak tereproduksi di data besar |
| time-stop ≤60 menit | EV turun (+$0,07 vs +$0,20); pemenang bertahan median 230 menit |
| SL 1,0×ATR + TP 2,6×ATR | kalah dari TP 1,9 (+$1,12 vs +$1,55) dan DD lebih tinggi |
| TP tipis 0,6–0,8×ATR ("ambil untung cepat") | **EV negatif setelah fee**; dengan fee ≈0,14×ATR, TP 0,7×ATR menuntut WR ≈63% hanya untuk impas — data 45 hari tidak memberi WR itu, sedangkan TP 3×ATR memberi EV +$2,80/trade |

4. **Perintah operator yang bertentangan dengan hasil ukur tetap dijalankan**, tetapi dicatat: buka gerbangnya
   (mis. jendela jam 00–23), tulis alasan sebagai komentar di kode + satu baris risiko di laporan, dan simpan angka
   lama sebagai pembanding. Jangan menolak perintah secara diam-diam, jangan pula menghapus bukti yang bertentangan.
5. **Panel harus memperlihatkan posisi yang dibuka.** Kalau posisi ada di state tapi tidak tampak di `/trade`,
   periksa CSS kartu lebih dulu: `grep -n "display:none" trade.html` — kartu bisa dimatikan `!important` oleh
   keputusan lama, bukan karena datanya kosong. Bukti posisi terbuka = berkas state (`paper_state.json`: koin/arah/lev/
   margin/sl/tp) **dan** endpoint yang dilihat operator (`GET /trade/paper`) memuat baris yang sama, ditambah aritmetika
   saldo `modal − n × margin`. Log PM2 hanya bukti proses hidup — baris `equity $200 · posisi 0` bisa berulang
   sementara laporan menyebut posisi terbuka.
6. **Drift antar skrip.** Setelah bentuk kembalian fungsi analisa berubah (mis. field `kualitas`), semua skrip
   pembantu yang memanggilnya ikut rusak dan gejalanya menyamar sebagai "pasar sepi":
   `TOLAK <koin>: kualitas None < 38` untuk SEMUA kandidat. Sebelum menyimpulkan tidak ada kandidat, grep setiap
   kunci field yang dicetak (`grep -rn "kualitas" *.py`) dan cocokkan pemanggil dengan `def analisa(...)` yang berlaku.
7. **Skrip pembantu membawa pass pelonggaran bawaan.** Skrip sekali-pakai (mis. `buka_pilih.py`) sering punya
   TAHAP 2 yang melewati gerbang lokasi / menurunkan KEY_MIN ke 0 otomatis ketika TAHAP 1 kosong — sehingga menjalankannya
   "dengan gerbang penuh" justru membuka posisi cacat, dan log-nya baru menyebut pelonggaran setelah entry terjadi.
   Sebelum memakai skrip apa pun untuk membuka posisi: `grep -n "abaikan_lokasi\|KEY_MIN\|lonceng\|longgar" skrip.py`.
   Kalau ada pass kedua, matikan (`ok2, _ = ([], [])` + komentar alasannya) dan simpan backup — bukan sekadar berharap
   tidak terpakai.
8. **Entry serentak satu arah = satu taruhan, bukan tiga.** Membuka 3 posisi searah pada saat yang sama membuat satu
   pergerakan melawan memukul ketiganya (korelasi penuh), jadi plafon 3 slot bukan diversifikasi. Bila hanya satu arah
   yang punya kandidat, isi slot seadanya kandidat **yang lolos gerbang** dan biarkan sisanya kosong; jangan menurunkan
   mutu untuk mengisi slot kedua dan ketiga.

9. **Bias BTC yang mengunci arah bisa memalsukan "tidak ada kandidat".** Pemindaian yang hanya menerima koin searah   bias BTC menghasilkan 0 kandidat dari 199 simbol bahkan setelah band ATR dan keyakinan dilonggarkan; memindai
   **dua arah terpisah** (kumpulkan kandidat LONG dan SHORT sendiri-sendiri, lalu pilih sisi yang punya kandidat)
   menemukan kandidat tanpa melepas gerbang lokasi. Aturannya: cari dua arah, tetapi **jangan campur 1 long + 1 short
   pada saat yang sama** — dua arah berlawanan saling meniadakan dan hanya menambah fee dua kali; campuran hanya sah bila
   sisi kuat punya ≥2 kandidat lolos dan sisanya mengikuti sisi itu.

10. **EV positif belum berarti strategi tervalidasi — luluskan jackknife + t sebelum menaikkan klaim.** Setelah backtest
   memberi EV positif, buang 3–5 trade terbaik lalu hitung ulang: kalau EV jatuh mendekati nol dan `t < 2`, hasilnya
   **tidak berbeda dari nol** dan tidak boleh disebut "untung". Ukur juga konsentrasi (berapa persen laba datang dari
   N koin teratas) dan DD di jendela waktu lain — DD bisa 13,7% di satu potong dan 20,3% di potong berikutnya. Kalimat
   yang benar di laporan: "EV +$X/trade, tapi tanpa 3 trade terbaik +$Y (t=0,63) → belum tervalidasi", bukan "sudah untung".
   Alat ukur yang terbukti: `trend_rsi.py bt` menyimpan `total`, `portofolio`, `bucket`, `konsentrasi`, `split` per varian
   di satu JSON, jadi tiap klaim bisa diulang dari berkas itu, bukan dari ingatan sesi.

11. **Satu setelan sekaligus, dipilih lewat URUTAN penyaringan — bukan EV terbesar.** Ketika operator meminta
   "satu setelan, tidak perlu eval": unduh data (`trend_rsi.py fetch --days 60`), jalankan `trend_rsi.py bt`
   (satu jalur, semua varian sekaligus), lalu saring berurutan: (a) **jackknife5 tetap positif**, (b) PF > 1,1 dan
   WR > WR impas, (c) n ≥ 100, (d) t-stat dilaporkan apa adanya. EV terbesar BUKAN kriteria pertama: pada satu run
   70 varian, EV +$1,18 hanya memberi n=108 dengan jackknife −$1,96 (laba dari 3 koin), sedangkan pemenang
   EV +$1,28 punya n=1.233 dan jackknife +$0,50. Setelah memilih: tulis nilainya ke skrip entry (VARIAN/TP/SL/HOLD
   + LEV_KAP), arsipkan state lalu reset pembukuan, dan matikan evaluator otomatis bila operator bilang "tidak perlu eval".
   Selaraskan juga TEKS catatan/header log yang ditampilkan panel — header hardcoded yang masih menyebut aturan lama
   membuat laporan panel berbohong walau mesinnya sudah benar.

12. **Uji satu putaran nyata sebelum melaporkan "jalan".** Jalankan sekali mode sekali-jalan (`buka_tren.py --sekali`)
   dan baca dua hal: varian yang benar-benar dipakai (`LATEST <varian>`) dan sebab gugur per koin. `0 kandidat` dengan
   sebab tercetak (warmup / RSI belum ekstrem / tren campur) adalah hasil sah — katakan begitu; yang perlu dicurigai
   hanya bila sebabnya kosong atau variannya bukan yang baru kau set.

