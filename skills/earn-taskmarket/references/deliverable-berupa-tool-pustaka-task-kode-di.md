## Deliverable berupa TOOL/PUSTAKA (task kode di Base)

Task yang minta "bangun pustaka/skrip yang menyelesaikan X" dinilai dari barang jadi yang bisa dijalankan,
jadi bentuk kiriman yang paling sering menang: **satu zip** berisi (a) sumber, (b) TES offline yang lulus,
(c) mock/fixture server bawaan supaya tes tak menyentuh jaringan, (d) `README.md` dengan quickstart + ATURAN
perilaku + bagian "batasan jujur", dan (e) satu berkas contoh keluaran nyata hasil menjalankan tool.
Sebelum `task submit`, tiga pemeriksaan yang masing-masing pernah menggigit:

1. **Zip dibuat SESUDAH suntingan terakhir.** Bandingkan waktu berkas sumber vs waktu zip; kalau zip lebih tua,
   bangun ulang. Lalu buktikan ISI zip memuat versi terbaru (grep penanda baru di dalam zip), bukan hanya soal
   percaya pada mtime.
2. **Tes dijalankan sampai lulus, bukan sampai "kelihatan benar".** Cetak ringkasannya (`Ran N tests … OK`) dan
   simpan; tes yang menggantung sama buruknya dengan tes yang gagal — beri setiap tes jaringan/mock timeout.
3. **Jangan campur dua sumber waktu.** Pustaka yang menyuntik `clock` untuk tes tetapi objek pendampingnya
   memakai jam asli akan menggantung selamanya (terukur: pool memarkir provider dengan jam palsu, scanner
   memakainya dengan jam nyata → provider "parked" abadi). Satu sumber waktu, disuntikkan ke semua pihak.

Pitfall pustaka yang sama-sama terukur dan murah dihindari: pakai **rentang setengah-terbuka** (`[cursor, end)`)
untuk kursor agar tak ada off-by-one; dan setiap loop "ulangi dengan jendela lebih kecil" WAJIB punya cabang
berhenti (di jendela minimum: terima + tandai `warning`, jangan mengulang selamanya).

### Bounty "learning": penilai memilih LOW FALSE-PASS dulu, baru kejelasan kode

Resep yang lulus di TSK-8EN8B3BC (Product Fidelity Checker, 5 USDC, 186 pesaing):

1. **Skor rata-rata sendirian BOCOR** — beri setiap dimensi **gerbang kedua** (floor) yang bisa memveto pass,
   dan kunci dengan tes bahwa menurunkan `--threshold` TIDAK memaafkan dimensi yang gagal. Terukur: pasangan
   "extra part added" rata-rata 87,7 (di atas ambang 70) dan hanya floor bentuk (52,4) yang menjatuhkannya.
2. **Sertakan pasangan "produk salah" secara literal** di samping empat kasus yang diminta brief, lalu tulis
   `false_pass == 0` sebagai asersi tes — kriteria penilai pertama diterjemahkan jadi satu angka yang diuji,
   bukan diklaim di README.
3. **Bagian batasan wajib menyebut ARAH kegagalan** ("bisa melewatkan X" / "bisa menandai Y") dan memuat
   **tabel sensitivitas terukur** (dial mana yang merusak: `--edge-tolerance 3` menurunkan sampel 12/12 → 11/12).
   Menyembunyikan dial yang berbahaya = cacat yang pembaca temukan sendiri.
4. **Buktikan offline dua lapis, keduanya murah**: (a) pindai sumber paket untuk token jaringan/kredensial

> lanjut: `references/deliverable-berupa-tool-pustaka-task-kod-2-2.md`
