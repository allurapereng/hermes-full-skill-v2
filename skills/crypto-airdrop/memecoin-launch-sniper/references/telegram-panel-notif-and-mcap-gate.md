# Panel Telegram + gerbang mcap/hijau — pelajaran terverifikasi

Sniper dengan panel tombol Bot API + notifikasi otomatis. Semua di bawah ini ketemu dengan bukti
terminal/live, bukan dugaan.

## 1. Notifikasi WAJIB lewat jalur kirim terpisah (JANGAN lewat "kirim" yang nyimpen msg_id)

Panel tombol menyegarkan dirinya dengan **edit pesan terakhir** (`editMessageText` ke `self.msg_id`).
Kalau pengiriman notifikasi memakai fungsi kirim yang sama dengan panel dan menulis `self.msg_id`,
maka **30 detik kemudian notifikasinya ditimpa menu** dan operator melihat "notif hilang sendiri".

Gejala di lapangan: operator bilang *"hasil scan gak muncul di bot"* padahal log membuktikan pesan
berhasil terkirim (`ok=True`). Yang terjadi bukan gagal kirim — pesannya DIHAPUS oleh refresh panel.

Aturan:

- Dua fungsi terpisah: `kirim(teks, kb)` (mencatat `msg_id`, dipakai panel) dan
  `notif(teks, kb)` (TIDAK menyentuh `msg_id`, dipakai semua notifikasi otomatis).
- Uji bukti: `msg_id` HARUS tetap `None` setelah `notif()`, lalu berubah jadi id pesan menu setelah
  `kirim()`, dan `ubah()` (refresh) menimpa id menu itu sendiri — bukan id notif.
- Notifikasi panjang (>4096 char) gagal diam-diam di Telegram; potong atau pecah.

## 2. Gerbang mcap minimum + arah hijau/merah

Aturan operator: koin baru dibeli setelah mcap menyentuh ambang (mis. $6.000) **DAN** arah mcap naik.
Koin yang sudah tembus ambang lalu jatuh (mis. $6k → $3k) = MERAH = jangan dibeli.

Skema yang jalan:

- Simpan jejak arah per mint: `{prev, max}`. Sampel pertama cuma jadi pembanding — **belum boleh
  disebut hijau** (butuh 2 sampel). Sampel berikutnya: `hijau = mcap_sekarang >= prev * 0.999`
  (datar dihitung hijau, turun dihitung merah).
- Keputusan dipusatkan di SATU fungsi (`beli` kalau `mcap >= ambang AND hijau`), dipakai bersama oleh
  worker pemantau DAN validasi ulang tepat sebelum beli. Menyalin kondisi di dua tempat = cepat drift.
- Koin yang ditahan disimpan di map `tunggu` + dipantau berkala; **buang** kalau: lewat batas tunggu,
  kurva mati, atau jatuh `> drop_pct` dari puncak dan masih di bawah ambang.
- **Angka stop-loss itu PEMICU, bukan harga eksekusi.** Jual terjadi saat worker posisi giliran
  berjalan (interval detik), jadi dump cepat keluar jauh di bawah ambang — terukur −59% pada SL −30%
  hanya dalam 5 detik — sedangkan pergerakan pelan keluar hampir pas di ambang. Sisi TP simetris:
  TP1 kepencet di +101% saat ambangnya +100%, sisa posisi masih lanjut ke +148% sebelum jendela tutup.
  Jangan janjikan eksekusi tepat di angka, dan jangan menyebut SL ketat sebagai pelindung dump sekejap.
- Satuan mcap: harga bonding-curve pump.fun = lamports-SOL per unit token mentah, jadi pengalinya
  `1e6` (bukan total supply `1e9`). Salah pengali = mcap 1000x kegedean. Verifikasi: mcap awal kurva
  pump.fun ≈ $3.200 saat SOL ≈ $116, target $6k ≈ 1,9x.

### Konsekuensi yang wajib disampaikan ke operator

Menerapkan ambang mcap menunda masuk sampai SETELAH pump awal. Contoh nyata: koin ditahan di $4.259,
mcap lolos $7.508 (=2,3x harga awal) → langsung kena SL −40% dalam 70 detik. Jadi ambang mcap
menaikkan kualitas sinyal tapi memindahkan entry ke harga yang sudah naik — katakan apa adanya,
jangan jual sebagai perbaikan tanpa biaya.

## 3. Reset hitungan PnL/menang/kalah dari panel

Kalau operator minta "mulai hitung dari sekarang":

- Simpan state risiko di satu file JSON (`data/risk-state.json`). Beri method `reset()` di manajer
  risiko yang mengosongkan trades/wins/losses/pnl/loss_streak/paused_until + `save()` — jangan tulis
  file itu dari luar proses.
- **JANGAN reset lewat file sambil proses masih jalan.** Proses yang hidup memegang state di memori
  dan menimpanya lagi saat menyimpan — file yang baru direset langsung kembali ke angka lama
  (kejadian nyata: file 0 → balik 17 dalam hitungan detik). Urutannya: `pm2 stop` → reset → `pm2 start`,
  atau reset dari tombol panel (proses yang mengeksekusi, jadi memori dan disk sinkron).
- Reset yang benar hanya mengosongkan HITUNGAN. Antrean kandidat, daftar tunggu mcap, dan jejak
  lolos/gugur TIDAK ikut dihapus — operator memakainya untuk melihat apa yang sedang berjalan.
- Tombol destruktif dipasang dua langkah (konfirmasi → eksekusi) dan setelah dieksekusi panel
  menampilkan angka yang dibuang, supaya operator melihat buktinya.
- Pesan konfirmasi menyebut eksplisit apa yang TIDAK dihapus — itu yang paling sering ditanyakan.
- **Membersihkan SEMUA log & jejak untuk analisa ulang** (bukan cuma hitungan) mengikuti urutan yang
  sama, dan wajib DIBACKUP dulu ke folder bertanggal: salin `logs/*.log` + seluruh `data/*.json`,
  baru kosongkan. Proses HARUS mati lebih dulu — kalau tidak, proses lama menulis balik isi memorinya
  saat shutdown (persis di detik restart) dan reset-nya kelihatan "tidak bekerja" walau filenya tadi
  sudah 0 byte. Kosongkan log dengan memotong filenya (bukan menghapus), supaya handle berkas proses
  tetap sah.
- **Yang JANGAN dihapus dalam permintaan "bersihkan semua": gudang data gerbang.** Indeks pemakaian
  ulang (X/domain/URI) dan cache registry (RDAP) bukan log — menghapusnya membuat gerbang "belum pernah
  dipakai koin lain" jadi BUTA: identitas lama lolos sebagai baru. Kredensial wallet/sesi juga tidak
  ikut. Saat melapor, tuliskan daftar file yang SENGAJA dipertahankan beserta alasannya; ini pertanyaan
  pertama yang muncul ("kenapa file itu tidak ikut hilang?").

## 4. Mempercepat polling membongkar 3 bug tersembunyi — urutan kerjanya penting

Operator minta pemantau mcap dipercepat (6 detik → 2 detik) supaya tidak telat masuk. Sebelum
menurunkannya, PERIKSA dulu apa yang jadi beban per siklus. Yang ketemu di log lama:

- **API harga tanpa cache = akar penolakan palsu.** Fungsi harga SOL memanggil API gratis tiap
  panggilan dan `return 0.0` saat gagal (rate-limit). Di log: tiga koin dicap
  `MERAH — jatuh 100% dari puncak …, buang` padahal mcap-nya bukan nol, cuma pembacaan harga yang
  gagal. Mempercepat polling 3x hanya memperbanyak kegagalan itu. Perbaikan: **cache harga (15s)**
  plus **jatuh ke harga terakhir yang diketahui**, dan JANGAN pernah balikin 0 saat gagal.
- **Angka 0 meracuni pembanding arah.** Karena `hijau` dihitung `sekarang >= sebelumnya`, satu
  pembacaan 0 bikin koin lolos sebagai "hijau +0.0%" begitu angkanya normal lagi — saringan arah
  tembus total. Perbaikan: `mc <= 0` → kembalikan (bukan-hijau) TANPA memperbarui pembanding, dan
  di loop pemantau: harga tak terbaca → **lewati siklus itu**, jangan evaluasi mcap sama sekali.
- **Satu kegagalan RPC langsung membuang koin.** `kurva()` kosong = koin dikeluarkan dari daftar
  pantau sebagai "kurva mati". Polling cepat menaikkan frekuensi hiccup. Perbaikan: hitung gagal
  berturut-turut, baru buang setelah **3x**.

**Urutan yang benar:** audit biaya per siklus (cache API, beban RPC) → tutup jalur pembacaan 0 →
baru turunkan interval. Menurunkan interval dulu = mempercepat bug yang sudah ada.

**Interval yang dipilih:** 2 detik, bukan 1. Harga di-cache tidak peduli interval, tapi panggilan
kurva per koin per siklus tetap nyata — 2s memberi 3x perbaikan latensi dengan separuh beban RPC.
Ingat: latensi masuk yang sebenarnya ditentukan rantai antrean → worker pembeli → validasi ulang,
BUKAN cuma interval pemantau mcap.

## 5. Catat daftar "ditahan" ke disk

Map pantau (`tunggu`) hidup di memori proses, jadi panel bisa menampilkannya tapi alat luar / setelah
restart tidak. Simpan ringkasannya ke `data/tunggu.json` (atomic: tulis `.tmp` lalu `os.replace`) tiap
kali isinya berubah — ini satu-satunya cara memverifikasi dari luar bahwa koin memang ditahan, bukan
dibuang diam-diam.

## 6. Uji jalur notifikasi/panel tanpa mengotori hitungan produksi

Menjalankan `lapor()`/notif dengan kode produksi bisa menambah trade palsu ke hitungan yang baru saja
direset operator. Pisahkan state saat menguji:

- Manajer risiko menerima path state di konstruktornya. Saat menguji, buat instance BARU yang menunjuk
  file sementara (`/tmp/...`) lalu timpa `orch.risk` dengan instance itu; trade contoh masuk ke file
  sementara dan file produksi tidak tersentuh.
- Bungkus fungsi kirim dengan pembungkus sementara yang mencetak hasil API (`ok`, `message_id`) lalu
  memanggil aslinya — jangan mengubah kode produksi hanya supaya bisa mencetak bukti.
- SESUDAH uji, cetak file state produksi dan cocokkan dengan log transaksi asli. Kalau angkanya tidak
  klop, ada yang menulis ke file produksi.
- Notifikasi Telegram yang sukses tidak mencetak apa-apa; ketiadaan galat BUKAN bukti terkirim.
  Buktinya `ok: True` + `message_id` dari respons API.

## 7. Laporan status berkala ke chat

Operator minta rekap uji dipush ke chat tiap interval tertentu, bukan cuma ditulis ke log.

**Periksa flag pengaktifnya LEBIH DULU.** Rekap berbentuk worker + perender + interval bisa sudah ada
seluruhnya, tapi satu flag di config (`lap_tg: false`) membuat hasilnya hanya menulis ke file log — dan
karena baris rekap tetap muncul di log, mudah menyimpulkan "fiturnya jalan". Urutan yang benar saat
operator minta rekap muncul di chat: grep nama worker/perender di paket (nama fungsi, penggalan teks,
label tombol) → baca flag pengaktif di config → baru tulis kode kalau memang belum ada.

- Satu blok rekap berisi: tembakan terpakai/total + sisa · menang dan kalah dipisah · winrate · PnL
  absolut · **modal awal → modal sekarang berikut persen** · batas rugi dan target untung. Baris
  "modal $100 → $108,60 (+8,60%)" yang membuat angkanya kebaca cepat, bukan PnL telanjang.
- Kirim lewat jalur notifikasi terpisah (bagian 1) dan sertakan tombol matiin/nyalain di pesan laporannya
  sendiri plus di layar setelan. Laporan berkala cepat jadi gangguan — operator harus bisa
  mematikannya tanpa menunggu sesi berikutnya.
- Baris rekap di log memakai data yang sama dengan yang dikirim ke chat; dua sumber angka berbeda =
  operator tidak percaya keduanya.
- **Buktikan intervalnya, jangan cuma menyetel.** Ambil stempel jam boot dari log lalu stempel jam
  laporan pertama; selisihnya harus sebesar interval. Nilai di file konfigurasi tidak berlaku sampai
  proses di-restart — sebutkan restart sebagai langkah verifikasi yang eksplisit.
- **Bukti tercepat bahwa laporan BENAR-BENAR sampai ke chat: perkecil intervalnya sementara.** Set
  interval ke nilai kecil (mis. 180 → 15 detik), restart, lalu buktikan dari log: (1) dua stempel rekap
  berurutan yang jaraknya sebesar interval baru, (2) TIDAK ada baris `[notif] gagal kirim` sesudahnya,
  (3) baris rekapnya berisi angka nyata (tembakan/menang/kalah/winrate). Setelah itu kembalikan
  interval aslinya + restart lagi. "Baris rekap ada di log" hanya membuktikan perhitungannya jalan,
  bukan pengirimannya — dan notifikasi yang sukses memang tidak mencetak apa-apa, jadi ketiadaan galat
  saja juga lemah; yang menguatkan adalah pasangan (jadwal tepat + nol galat kirim).
- **Label durasi di BADAN panel juga harus ikut config, bukan cuma label tombol.** Judul section di
  layar setelan ("━━ LAPORAN 2 MENIT ━━") yang di-hardcode berbohong begitu intervalnya diubah, dan
  operator membacanya sebagai "setelanku tidak jalan". Turunkan dari config
  (`int(o.cfg.get('report_sec', 180) / 60)`).
- **Rincian PER KOIN adalah permintaan default operator ini, bukan tambahan opsional.** Format yang
  diminta: "persentase untung dan ruginya, untungnya di koin apa saja berapa dollar, ruginya di koin
  apa saja berapa dollar". Ambil dari riwayat posisi tertutup: `pnl_sol = realized_sol - entry_sol`,
  `pnl_usd = pnl_sol * harga_SOL`, `pct = pnl_sol / entry_sol * 100`. Dua daftar terpisah, untung
  terbesar dulu dan rugi terbesar dulu, ~10 baris per sisi (total per sisi tetap dicetak) supaya pesan
  tidak menembus batas 4096 char Telegram dan tidak menyumbat antrean notif.
- Sertakan ALASAN KELUAR di baris yang sama (`SL`, `TP1`, `JENDELA`, `LIQ-TARIK`): baris itu menjawab
  "kenapa koin ini rugi" tanpa operator harus membuka log.
- Perhitungannya satu fungsi yang dipakai DUA jalur (baris log + pesan chat). Dua sumber angka berbeda
  untuk hal yang sama = operator tidak percaya keduanya.
- Label tombol matikan laporan harus IKUT angka interval; tombol yang masih menulis "2 menit" saat
  intervalnya diset 3 menit bikin operator mengira setelannya tidak jalan.
- Sebelum melaporkan bentuk laporan baru, uji dengan DATA LAMA dari folder backup: hitung ulang dari
  riwayat posisi yang sudah ditutup dan tampilkan beberapa baris teratas ke operator. Rumus yang salah
  baru kelihatan setelah puluhan tembakan — jauh lebih mahal daripada menguji dengan arsip.

## 8. Satu `<` mentah membunuh SELURUH pesan HTML Telegram

Gejala: notifikasi koin TIDAK PERNAH sampai ke chat, sementara log hanya menampilkan
`[notif] gagal kirim: Bad Request: can't parse entities: Unsupported start tag "" at byte offset N`.
Yang salah bukan jaringan, bukan cookie, bukan koinnya — **pesannya ditolak total oleh parser HTML
Telegram**, dan pesan yang ditolak lenyap tanpa jejak.

Penyebab: di mode HTML, tiap `<` dibaca sebagai awal tag. Tanda "kurang dari" di dalam kalimat
membuat tag bernama kosong: `skor <b>73</b> < 80` → parser melihat `< 80` → seluruh pesan ditolak,
BUKAN cuma potongan itu.

Aturan:

- **Jangan pernah menulis `<` mentah sebagai "kurang dari"** di pesan yang dikirim dengan `parse_mode`
  HTML. Tulis `&lt;`, atau ubah kalimatnya ("skor 73 dari minimum 80", "maks 50 detik").
- **Sanitasi di BATAS KIRIM, bukan di tempat berpikir.** Satu fungsi di jalur kirim menutup seluruh
  kelas bug ini sekaligus — termasuk data yang datang dari luar (simbol/nama token dari rantai bisa
  memuat `<`, `&`, atau bahkan `<b>`):

```python
_TAG_SAH = {"b", "i", "u", "s", "code", "pre", "a", "em", "strong", "del",
            "tg-spoiler", "blockquote", "span"}

def aman_html(teks: str) -> str:
    keluar, i = [], 0
    while True:
        j = teks.find("<", i)
        if j < 0:
            keluar.append(teks[i:])
            break
        keluar.append(teks[i:j])
        m = re.match(r"<\/?([A-Za-z][A-Za-z0-9-]*)((?:\s[^<>]*)?)>", teks[j:])
        if m and m.group(1).lower() in _TAG_SAH:
            keluar.append(m.group(0))
            i = j + m.end()
        else:
            keluar.append("&lt;")
            i = j + 1
    return "".join(keluar)
```

  Mencocokkan **"tag yang sah"** lebih aman daripada mencocokkan "pola kurang-dari": `<=`, `<0.001`,
  `< 80`, `<x` semuanya harus ke-escape, dan daftar bentuk kurang-dari tidak ada habisnya.
- **Lapis kedua: kirim ULANG sebagai teks polos** (buang semua tag dengan `re.sub(r"<[^>]{0,80}>", "", t)`)
  kalau Telegram tetap menolak. Satu pesan tanpa tebal-miring jauh lebih murah daripada notifikasi yang
  hilang senyap. Tulis di log mana yang dipakai ("terkirim sebagai teks polos") — kalau tidak, kegagalan
  sebagian tidak kelihatan.
- **Jebakan yang cuma muncul saat runtime:** `re` belum diimpor (skrip lolos `py_compile` karena
  fungsinya belum dipanggil), dan regex ber-grup **non-capturing** `(?:...)` yang lalu dipanggil
  `m.group(1)` → `IndexError`. Pakai grup capturing dan `(m.group(1) or "")` supaya grup yang tidak ikut
  cocok tidak meledak. Uji fungsi sanitasi LANGSUNG sebelum restart, jangan menunggu koin lolos.
- **Bukti sesudah perbaikan** bukan "kodenya sudah diedit", tapi: baris pengiriman berikutnya di log
  TIDAK diikuti baris `[notif] gagal kirim` (sebelumnya tiap baris scan selalu berpasangan dengan galat).
- Uji minimum yang membuktikan fungsinya benar — 5 kalimat: `< 80`, `<=50`, `<0.001`, tag sah
  (`<b>`, `<a href=...>`), dan tag tak dikenal (`<foo>bar</foo>`). Tag sah harus utuh, sisanya jadi `&lt;`.
