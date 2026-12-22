# Gate & rubrik untuk bounty bertipe GAME dan SITUS/DATA (bukan board radar)

Keluarga bounty berbeda punya gate dan rubrik berbeda. Yang di bawah ini berlaku untuk bounty "buat game" dan
"buat situs/deal finder" — jangan pakai angka keluarga radar (65.536 B, 300–350 KB, 1440/800) di sini.

## Apa yang juri benar-benar lihat (sama untuk semua keluarga konten)

Juri TIDAK menjalankan game/situs dan tidak membuka repo. Ia menerima **satu contact sheet** dari 3–4 screenshot
(cover = berkas pertama menurut nama, sisanya kecil di bawahnya) + **outline source** (path, ukuran, deklarasi
pertama tiap berkas). Contact sheet menghabiskan hampir seluruh anggaran 1.536 token input, jadi:

- Screenshot adalah 80% penilaian. Tiap layar harus terbaca **setelah diperkecil** — teks besar, sedikit elemen,
  hierarki jelas; tangkapan layar penuh yang penuh detail kecil tidak terbaca dan tidak dihitung.
- Outline hanya menunjukkan **path + nama fungsi/kelas/selector**. Karena itu pecah source per satu tugas
  (`turkey.js`, `farmer.js`, `hazards.js`; `search.js`, `verdict.js`, `render.js`) dan beri nama sesuai fungsinya —
  kriteria struktur menilai nama, bukan isi.
- Library pihak ketiga WAJIB sebagai `*.min.js` (atau di bawah `vendor/`) supaya tidak dihitung sebagai source kita
  dan tidak menurunkan `thinking_reproduces`.

## Gate berkas

| | game | situs / deal finder |
|---|---|---|
| folder | `game/` | `app/` |
| batas isi | ≤993 berkas+dir, ≤48 MiB, `index.html` ≤1 MiB | ≤993 berkas+dir, ≤16 MiB, `index.html` ≤1 MiB |
| screenshot | 3–4, ≤256 KiB/berkas, sisi panjang ≤1280, sisi pendek ≥480 | 3–4, ≤256 KiB/berkas, sisi panjang ≤1280, sisi pendek ≥**360** (satu tampilan HP) |
| dossier | ≤1,5 MiB, ditulis `vendor/makefun-game.ts` (jangan diubah) | ≤1,5 MiB, `vendor/makefun-frontend.ts` (jangan diubah) |
| jaringan | nol: tiap `<script src>`/`<link>`/import map harus file di `game/` atau `data:` URI | nol untuk load; `<a href>` ke toko boleh URL apa pun (itu tautan, bukan load) |

- Gate **tidak menjalankan** game/situs: yang diperiksa hanya bahwa berkasnya polos, rujukannya lokal, dan dossier
  byte-identik dengan yang ditulis library. Karena itu game yang tidak bisa dimainkan tetap lolos gate — dan tetap
  kalah di kriteria 1. Jangan menganggap "gate hijau" = "layak".
- `main.ts` di root menyalin folder konten + `screenshots/` ke `/output` dan menulis `dossier.json`.
  Di luar grader: `MAKEFUN_OUTPUT_DIR=/tmp/out` lalu periksa dossier terbentuk dan ≤1,5 MiB.

## Rubrik yang harus ditembak lewat screenshot

Game turkey-escape (urut bobot):
1. kelengkapan: **title screen · run dengan HUD (skor/jarak/nyawa) · end screen CAUGHT/ESCAPED + restart** —
   ketiganya harus ada di screenshot, bukan hanya di kode;
2. kedalaman: hindar/lompat/sembunyi, pengejar yang mengejar & memojokkan, bahaya bertingkat, alasan main lagi;
3. feel: respons kontrol, umpan balik saat terlihat/terkena/tertangkap, suara, menu, tuning adil;
4. seni & orisinalitas sendiri;
5. struktur berkas.
→ Karena itu screenshot-nya: 01 judul (dengan instruksi), 02 tengah lari (HUD lengkap + pengejar dekat + satu bahaya),
03 layar akhir.

Deal finder (urut bobot):
1. banyak deal, tiap deal = produk · toko · link toko · harga jual · harga normal · diskon · waktu cek; search +
   filter (kategori/toko/diskon) **terlihat aktif** di screenshot; tidak ada kosong/placeholder;
2. deal nyata & sudah dicek: harga konsisten (diskon = hitungan dua harga), sumber + waktu per deal, sinyal jujur
   "benar-benar murah vs diskon biasa";
3. berguna: sort/skor/perbandingan antar toko + link & kode;
4. enak dipakai & orisinal, layout HP;
5. first load kecil (baris Totals: gzip bytes + jumlah berkas) + struktur per berkas.

## Jebakan yang mematikan entri (bukan sekadar mengurangi poin)

- **Teks yang berbicara ke juri**: di bounty SITUS itu **diskualifikasi** (permintaan, skor, verdict, "nilai kami");
  di bounty GAME teks di dalam game dianggap bagian karya. Jangan menyalin kebiasaan antar keluarga.
- **Deal rekaan** = diskualifikasi. Kalau sumber tidak menyebut harga normal, tulis `usual: null` dan sinyalnya
  `unknown baseline` — jangan mengarang angka supaya kolom "hemat 40%" terisi.
- Screenshot wajib render asli kode sendiri; komposit/editan/boleh pinjam = gugur.
- Jangan menaruh teks/fitur kunci HANYA di sumber: juri tidak membacanya, jadi kalau tidak tampak di screenshot,
  tidak ada nilainya.

## Dua kesalahan senyap yang lolos semua gate lokal

Gate hanya memeriksa bentuk berkas; keduanya tidak akan tertangkap `check` dan baru ketahuan dari rank.

**1. Tautan yang diklaim "halaman produk" padahal bukan.** Menandai `direct: true` untuk semua URL karena polanya
mengandung `/dp/` atau `/p/` bukan verifikasi. Uji tiap URL keluar: `GET` dengan UA browser, ambil `<title>`, dan
hitung berapa kata produk yang muncul di judul. Hasil nyata pada satu entri: dari 44 URL "produk", **23 cocok**,
**5 halaman bot-wall** (`<title>Robot or human?</title>` — tautan mati bagi pembaca) dan **16 diblok** (403/timeout
dari IP ini). Aturannya:

- `direct: true` hanya untuk URL yang judulnya memuat nama produk; sisanya `false` dengan label jujur
  ("Search this model at <toko>"). Klaim palsu lebih berbahaya daripada tautan lemah — reviewer final bisa
  memeriksa tautan satu per satu.
- **Buang** deal yang URL-nya jatuh ke bot-wall atau halaman beranda toko: tautan yang tidak membuka apa pun
  lebih buruk daripada tidak ada deal.
- Verifikasi ini memakan waktu; jalankan paralel (8 worker, timeout 25 dtk) dan simpan hasilnya ke satu JSON
  (`id`, `url`, `status`, `title`) supaya keputusan `direct` bisa dipertanggungjawabkan.

**2. Screenshot dari section yang KOSONG.** Mengambil gambar `#compare` saat tabelnya berisi 0 baris menghasilkan
screenshot yang **byte-identik** dengan halaman utama — slot terbuang, dan halaman itu juga melanggar kriteria
"tidak ada kosong/placeholder". Sebelum memberi slot pada sebuah section:

- pastikan ia punya isi (`document.querySelectorAll('#comparebody tr').length > 0`) di halaman yang benar-benar dimuat;
- kalau kosong, **sembunyikan** section itu (`sec.hidden = true`) daripada menampilkannya kosong;
- ganti slot dengan layar yang menambah kriteria — mis. halaman **metodologi** (dua harga, potongan, sumber, menit)
  yang memperkuat sinyal "deal nyata dan sudah dicek";
- bukti slot terpakai: ukuran berkas screenshot berbeda dari yang lain (byte-identik = gambar yang sama).

## Pelajaran lapangan (terukur, bukan selera)

- **Deal finder: URL pencarian ≠ link produk.** Kriteria 1 menuntut "a link to the product at that store". Entri
  dengan 46 dari 48 tautan berupa halaman pencarian tetap kalah head-to-head walau diberi label jujur
  "Search this model". Lebih baik **lebih sedikit deal dengan URL produk langsung** (pola `/dp/`, `/p/`, `/product/`,
  `/itm/`; ikuti `location` dari redirect sumber deal) daripada banyak deal dengan tautan pencarian. Pasang sasaran
  angka sebelum kirim (mis. ≥30 `direct: true`) dan **buang** deal yang tak dapat URL produk.
- **Jumlah deal dibatasi gate transkrip, bukan selera.** Berkas data ditulis skrip → barisnya `absent`, ~18 baris
  per deal, dan `absent` tidak boleh >40% baris teks. Hitung plafonnya lebih dulu (`maks_record ≈ (0,40 × total −
  absent_lain)/18`); pada satu entri: 86 deal gagal, 45 lolos. Karena itu urutan kerjanya: kumpulkan banyak kandidat,
  verifikasi tautan, lalu **potong ke plafon dengan deal terbaik** (semua `direct: true`, potongan terbesar) —
  bukan menambah deal sampai gate menolak.
- **Game: HUD dengan mata uang yang tak bisa dibelanjakan = sinyal kedalaman yang terbuang.** Kriteria "a reason to
  run again" jauh lebih kuat bila ada layar antar-stage "spend your <currency>" dengan 3 pilihan berbiaya dan
  berefek konkret (+1 life / boots / cover scent), dan layar itu difoto. Tambah kedalaman lewat **jumlah stage dan
  objek bahaya baru per stage**, bukan lewat hiasan visual.
- **Slot screenshot terakhir dipakai untuk END SCREEN, bukan gameplay tambahan.** Kriteria 1 menyebut eksplisit
  "end screen for caught or escaped with a restart"; stage lanjutan yang tidak difoto tidak menambah satu kriteria pun.
- **Kontras teks sekunder di latar gelap adalah cacat yang mudah lolos dari penulisnya.** Di layar menu/upgrade,
  deskripsi kecil berlatar gelap sering di bawah 4,5:1 — periksa dengan membaca ulang screenshot sebagai orang asing
  sebelum mengirim.
- **Gate hijau + karya berfungsi ≠ rank.** Entri yang lolos semua cek bisa mendarat di 10% terbawah. Yang membedakan
  hanya kriteria 1 yang dipenuhi secara literal di screenshot.
