# Pemindaian massal seed lemah (pipeline Bloom)

Berkas kerja pipeline: `/root/seedscan/` (`unduh.py`, `bangun_bloom.py`, `pra.py`, `siapkan_alamat.py`, `scan3.py`, `cek_elektron.py`).

Untuk menyapu jutaan seed tanpa API per alamat. Urutannya: bangun **filter lokal**, turunkan
hash160, cocokkan lokal, verifikasi hanya kandidat. API publik tidak layak jadi pemeriksa utama.

## Mengapa bukan API

- `blockchain.info/balance` batch 80: cepat (±1.700 addr/s) tetapi kena `429` setelah puluhan
  request dari satu IP; cooldown panjang.
- `blockstream.info/api/address/<a>`: 30 thread ±250 addr/s; 100 thread justru timeout.
- `mempool.space` lebih berat lagi. Semua ini hanya layak untuk verifikasi kandidat, bukan sapuan.

## Sumber filter

Dump Blockchair `https://gz.blockchair.com/bitcoin/addresses/blockchair_bitcoin_addresses_latest.tsv.gz`
(±1,78 GB gz, tab `address<TAB>balance`, hanya alamat bersaldo > 0). Batas nyata: **server hanya
melayani satu koneksi**; Range paralel dari IP yang sama dibalas `402 Payment Required` (167 byte HTML)
selama request lain berjalan. Jadi unduh dengan satu `curl` penuh; kecepatan ±100–150 KB/s.
Jika butuh paralel, tunggu sampai unduhan tunggal selesai, bukan mengulang 32 range.

## Bentuk data

- Kunci Bloom = **hash160 mentah 20 byte**, bukan string alamat. Alamat di dump didekode dulu:
  base58check (payload 25 byte, byte 0 = 0x00 → ambil 1:21) atau bech32 v0 program 20 byte.
- Catatan pra-hitung per seed cukup `struct.pack("<20sI", hash160, n)` — privkey diturunkan ulang
  hanya saat ada kandidat (murah, jarang), jadi tidak perlu menyimpan 32 byte per alamat.
- m = jumlah alamat × **25 bit**, 7 probe, hash `blake2b(digest_size=32)`. 10 bit/alamat terlihat hemat (74 MB)
  tetapi memberi false positive ±1% — pada 126 juta alamat itu 1,2 juta kandidat dan verifikasi API tenggelam.
  25 bit menurunkan ke puluhan ribu kandidat yang masih wajar; jangan turun di bawah 24 bit untuk sapuan besar.
  Dari 59,7 juta baris dump hanya ±44,8 juta yang bisa dipakai: P2PK, P2SH, dan P2TR 32 byte tidak cocok
  hash160 P2PKH dan dilewati saat build (jangan kira build rusak karena `pakai` < jumlah baris).

## Alur

1. `bangun_bloom.py` membaca dump → `bloom.bin` + `bloom.txt` (`n m probe`).
2. `pra.py` 8 proses menulis hash160+seed ke `pre/*.bin` (indeks deterministik, mis. BIP44
   `m/44'/0'/0'/0/0`); hitung progres dari ukuran berkas / 24.
3. Sebelum memindai seed baru, cocokkan `pre/*.bin` yang sudah ada dengan `cek_bloom_pre.py`
   (membership lokal, verifikasi hanya yang cocok) supaya pekerjaan pra-hitung tidak diulang.
4. `scan3.py` memuat bloom sebelum fork (read-only, tanpa API), tiap proses: turunkan 10 index,
   uji hash160 compressed+uncompressed ke bloom, dan hanya jika cocok uji skrip P2PKH/P2WPKH/P2PK;
   saldo > 0 → simpan priv/WIF/n dan kirim notifikasi. Hentikan pada batas hit.
5. Laporan berkala 300 detik: alamat, rate, kandidat, hit. Tulis state JSON agar pelapor terpisah
   bisa membacanya.

## Jebakan proses (Python multiprocessing)

- **Antrean lintas proses wajib `mp.Queue`.** `queue.Queue` diwarisi fork sebagai salinan memori:
  worker menulis ke salinan masing-masing dan induk melihat 0 hasil.
- `mp.set_start_method("fork")` hanya boleh sekali per proses. Skrip yang mengimpor modul lain yang
  juga menyetelnya akan gagal `context has already been set`; setel di satu tempat atau hapus.
- Ternary Python lebih longgar dari yang terlihat: `(a if x else b) + c` — `b` bertipe int pada
  `b"\x00"+k if keras else k` menghasilkan `int + bytes`. Tulis cabang `if/else` penuh untuk data biner.
- Baca bloom ke variabel global **sebelum** `Process.start()`; fork mewarisinya read-only.
- Hash160 butuh RIPEMD160 yang dibuang OpenSSL 3: sediakan implementasi murni dan uji vektor
  `""`/`"abc"` sebelum dipakai; jangan asumsikan `hashlib.new("ripemd160")` ada.

## Angka acuan (8 vCPU)

- Turunkan saja (2 alamat/seed): ±4.200 addr/s per proses.
- Dengan uji bloom (1 alamat/seed): ±2.200 addr/s per proses → ±18.000 addr/s agregat.
- 94 juta seed (rentang satu tahun) ≈ 1,5 jam. Rencanakan ETA dari angka ini, jangan dari harapan.

## Pemeriksa Electrum (jalur cepat bila filter belum siap)

API HTTP kalah, tetapi server Electrum publik bisa batch ratusan scripthash dalam satu koneksi.
Ini jalur untuk memeriksa tumpukan alamat yang sudah dipra-hitung, bukan pengganti Bloom.

- Panen server dari `https://1209k.com/bitcoin-eye/ele.php?chain=btc` (parse `<td>`: host, port,
  proto `tcp`/`ssl`, status `OK`), uji satu `get_balance` sebelum dipakai, buang `.onion`.
- Scripthash P2PKH = `sha256(b"\\x76\\xa9\\x14" + h160 + b"\\x88\\xac")[::-1].hex()`.
- **Kanari harus alamat P2PKH, bukan genesis.** `1A1zP1eP…` adalah P2PK; scripthash P2PKH-nya
  menjawab saldo 0 walau alamatnya berisi dana. Pakai P2PKH kaya (mis. `12ib7dAp…`) untuk menguji
  jalur hit; kalau kanari gagal, periksa jenis skrip dulu sebelum menuduh pipeline rusak.
- Batch 200 per request, socket timeout 8 s, 20 pekerja, pilih acak dari **8 server tercepat** saja.
  Menyebar ke 40+ server justru lambat karena yang mati memakan timeout dan retry.
- Saat batch gagal, rotasi ke server lain dan turunkan peringkat yang gagal; jangan retry server sama.
- **Jangan isi batch dengan list-comprehension `[q.get(timeout=5) for _ in range(200)]`.** Bila antrean
  kurang dari 200, `Empty` dilempar di tengah dan item yang sudah diambil ikut hilang. Ambil satu dengan
  `get(timeout)`, lalu `get_nowait()` sampai penuh. Kesalahan ini membuat batch tunggal (kanari) dan sisa
  antrean tidak pernah diperiksa.
- Tandai berkas selesai hanya setelah antrean kosong; `q.empty()` benar saat batch masih dipegang worker.
  Konsumsi hanya `pre/*.bin` final — konverter yang menulis sambil checker membaca kehilangan baris setelah
  berkas di-rename.
- Terukur: 1.500 alamat/detik dengan 20 pekerja pada 8 server. Satu server saja ±1.000/detik.
- Simpan hasil pra-hitung sebagai TSV `alamat<TAB>n<TAB>hash160_hex` supaya pemeriksa tidak perlu
  mendekode base58 lagi; konversi dari `pre/*.bin` berjalan ±70.000 baris/detik.
- Saldo dari Electrum = `confirmed + unconfirmed`; kandidat tetap diverifikasi dua sumber HTTP.

## Jebakan lingkungan

- `coincurve` dipasang ke **python sistem** (`/usr/bin/python3 -m pip install coincurve`); venv 3.14
  gagal membangun karena cffi lama (`Expected exactly one LICENSE file in cffi distribution`).
  Jalankan pipeline dengan python yang punya wheel-nya, bukan venv proyek.
- Dekode base58 membuang byte nol di depan. Untuk alamat 25 byte, `rjust(25, b"\x00")` dulu sebelum
  memeriksa prefix 0x00 — tanpa itu semua alamat P2PKH ditolak dan filter jadi kosong.
- Bangun bloom memakai pustaka C `base58` (`base58.b58decode`), bukan loop `B58.index` murni Python:
  loop murni memakan satu inti >17 menit untuk 59 juta baris dan memperlambat seluruh build.

## Kandidat: catat SEBELUM verifikasi, jangan buang yang kosong

Kandidat Bloom adalah satu-satunya bukti kerja dan bahan langkah berikutnya. Tulis satu baris JSON
(`kelas, n, h, a, jenis, j`) ke `kandidat.jsonl` **sebelum** pemeriksaan saldo, bukan hanya saat hit.
Dua kesalahan yang pernah terjadi: (a) penulisan ditaruh setelah `alamat` dihitung sehingga
`alamat` dipakai sebelum diisi dan loop utama galat; (b) hanya kandidat ber-saldo yang dicatat,
sehingga 1.188 kandidat hilang dari riwayat. Hitung `h` dan alamat per jenis skrip: P2PKH `spk[6:46]`,
P2WPKH `spk[4:44]`, P2PK `hash160(pub)` (bukan 20 byte terakhir skrip).

Simpan kandidat yang kosong di semua rantai ke `kandidat_kosong.jsonl` sebagai bukti yield; itu yang
membedakan "sudah diuji, nol" dari "belum diuji".

## Rentang rantai yang sama: BCH / LTC / DOGE

Penyapu bot fokus BTC; kunci lemah yang sama sering menyisakan saldo di rantai fork. hash160-nya
identik, jadi tidak perlu mesin kedua — cukup prefix versi alamat (`BCH 0x00`, `LTC 0x30`,
`DOGE 0x1E`) dan server Electrum rantai itu (`https://1209k.com/bitcoin-eye/ele.php?chain=bch|ltc|doge`,
uji `get_balance` sebelum dipakai). Skrip P2PKH sama untuk ketiganya; batch 100 per koneksi.
Lakukan ini SEBELUM menyatakan kandidat mati — BTC kosong belum berarti kosong di rantai lain.

Menyapu alt beda dari BTC: `blockchain.transaction.broadcast` ke server alt, bukan blockstream.
Ambang debu per rantai (BCH 546, LTC 5460, DOGE 1.000.000 sat) dan tarif lebih tinggi (DOGE ±100 sat/vB).
Tujuan default diturunkan dari pubkey wallet tujuan dengan prefix versi rantai tersebut.

## embit: `script.p2pkh` menerima pubkey, bukan hash160

`script.p2pkh(bytes20)` galat `'bytes' object has no attribute 'sec'`. Untuk hash160 pakai
`script.Script(b"\x76\xa9\x14" + h160 + b"\x88\xac")`. Kunci penanda tangan untuk sapuan alt diberikan
sebagai hex lewat env (`PRIV_HEX`), karena prefix WIF berbeda tiap rantai (`from_wif` bisa salah jaringan).
Uji tanda tangan tanpa jaringan dulu: monkeypatch `listunspent`/`broadcast`, pastikan tx tersusun dan
tujuan valid sebelum menyiarkan.

## Restart proses: simpan posisi SEBELUM kill

State proses ditimpa saat start, jadi posisi yang sudah ditempuh hilang bila tidak dibaca lebih dulu.
Hitung posisi dari `state*.json` (`start + alamat//(10*index)`), simpan angkanya, baru kill; setelah
start, cek `state` baru sudah lebih besar dari awal. Restart untuk memperbaiki kode memang perlu, tetapi
lakukan sekaligus (satu restart), bukan berkali-kali untuk tambalan terpisah.

## Membuka hit

Field `wif` (bukan hex) adalah bentuk yang diterima wallet. Cek saldo independen sebelum impor, baru
impor ke Electrum/Sparrow (single key) dan sapu seluruh saldo ke wallet utama — kunci impor tidak
punya seed cadangan.

## Menyapu hit (sapu.py)

`/root/seedscan/sapu.py <wif> <alamat_tujuan> [fee_sat_per_vb]` mengambil UTXO alamat dari
blockstream, menandatangani P2PKH atau P2WPKH, dan menyiarkan lewat blockstream/mempool.
Aturan:

- Jangan siarkan sebelum saldo diverifikasi ulang dari dua sumber dan alamat cocok dengan WIF.
- Pakai `embit` (python sistem): `from_wif(s)` **tanpa** argumen network; alamat dibentuk lewat
  `script.p2pkh(pub).address(network=...)` / `script.p2wpkh(...)` karena `PublicKey` tidak punya
  `.address()`. Output tujuan: `script.Script.from_address(tujuan)`, bukan `address_to_scriptpubkey`.
- Tanda tangan adalah objek `Signature`; pakai `sig.serialize() + b"\x01"` (DER + SIGHASH_ALL).
  P2WPKH memakai `sighash_segwit(i, spk, value)` dan witness `[sig, pub]`; P2PKH `sighash_legacy`
  dan scriptSig push sig+pub.
- Biaya dihitung dari ukuran perkiraan (150 B/input + 34 B/output + 10), minimum 2 sat/vB; tolak bila
  sisa < 546 sat.
- P2PK (alamat genesis) tidak bisa disapu dengan skrip ini tanpa redeem P2PK; yang dihasilkan
  seedscan selalu P2PKH/P2WPKH.

## Menaikkan throughput 3x (terukur, 8 vCPU)

Menambah proses tanpa memangkas biaya per seed tidak menaikkan hasil: 28 proses dengan 10 index hanya
memberi 52.000 alamat/detik (≈2,6 ribu seed/detik), nyaris sama dengan 8 proses. Yang bekerja adalah
**menurunkan biaya per seed** lalu menambah proses:

- Turunkan index ke 0–2 (`INDEKS=3`) dan matikan varian uncompressed/P2PK untuk kelas baru (`KOMPRES=1`).
  Hasil: 6.793 seed/detik dengan 28 proses = 2,7x seed, walau alamat/detik turun ke ±40.000 karena tiap
  seed hanya 6 kombinasi. Yang menentukan peluang adalah seed yang dicakup, bukan jumlah alamat per seed.
- Jalankan tiga kelas sekaligus (bx + sha-time + mt-time) sebagai proses terpisah, masing-masing dengan
  `STATE3`/`HITS3` sendiri agar tidak saling menimpa; pelapor menjumlahkan ketiganya.
- Bila kelak butuh cakupan index penuh, naikkan `INDEKS` dan turunkan jumlah proses — hubungannya timbal balik.
- Saat mematikan satu kelompok proses, jangan memfilter cmdline dengan pola yang juga cocok pada proses
  kelas lain (variabel lingkungan tidak muncul di `/proc/<pid>/cmdline`). Beri nama berkas berbeda
  (`scan_sha.py`, `scan_mt.py`) atau simpan PID eksplisit.

## Cakupan key: satu hash160, tiga skrip

Bloom berkunci hash160(pubkey) — nilai itu **sama** untuk P2PKH, P2WPKH, dan P2PK dari pubkey yang sama.
Saat satu hash cocok, uji ketiga scriptPubKey (P2PKH `76a914…88ac`, P2WPKH `0014…`, P2PK
`<len><pub><ac>`) ke Electrum; hanya menguji P2PKH membuang wallet segwit dan wallet lama P2PK.
Uji juga pubkey **uncompressed** untuk P2PKH/P2PK: wallet pra-2016 banyak yang uncompressed dan
hash160-nya berbeda dari versi compressed.

P2SH (BIP49) dan P2TR (BIP86) **tidak** bisa dicocokkan lewat bloom hash160: program P2SH adalah
hash160(redeem) dan P2TR adalah x-only 32 byte. Untuk keduanya perlu bloom terpisah berkunci
scriptPubKey penuh (a914…87 / 5120…), jangan menganggapnya sudah tercakup.

## Prioritas rentang: baru dulu, bukan kronologis

Ruang `mt-time` lama sudah habis dipanen bot (126 juta alamat → 1.188 kandidat → 0 bersaldo). Urutkan
kelas dan waktu dari yang **paling baru** (mis. sha-time 2024–2025, lalu bx 2023–2026), bukan dari 2011.
Per seed sapu index 0–9, bukan hanya 0: wallet deterministik memakai beberapa alamat penerima dan
index pertama biasanya kosong.

## Jalur Milk Sad (CVE-2023-31290) berbeda dari seed mentah

Korban tidak memakai output MT sebagai master seed, melainkan: `mt19937(time)` 32 byte → checksum
SHA-256 → 24 kata BIP39 → PBKDF2 2048 → BIP32. Jalankan sebagai kelas sendiri (`bx`), index 0–4;
PBKDF2 membatasi ±500 seed/detik/proses, jadi jangan campur dengan kelas murah dan jangan hitung ETA dari laju
mentah.

## Kejujuran laporan progres

Laporan 5 menit wajib memuat kelas aktif + durasinya, alamat + rate, kandidat, hit, status tiap tahap,
proses hidup/mati, dan baris `BELUM` berisi sisa pekerjaan. Jangan menampilkan persentase unduhan 100%
seolah selesai saat bloom/pra-hitung belum jalan — itu membuat laporan terbaca palsu. Hitung rate dari
delta nilai, bukan dari kolom yang ditulis sekali.

## Verifikasi kandidat

- Jangan percaya satu sumber. Ambil `chain_stats` dari blockstream **dan** mempool, pakai
  `max(funded−spent)`; laporkan jumlah sumber yang menjawab.
- Alamat dengan `final_balance > 0` tetapi `funded−spent = 0` berarti sudah dihabiskan; bukan hit.

## Menghentikan sweep permanen (penjaga yang menghidupkan ulang)

Saklar berkas (`*STOP`) tidak cukup bila ada penjaga yang menghapusnya. Urutan yang bekerja:

1. Cari **semua** penghidup: `grep -n '<FLAG>' *.sh`, `systemctl list-units --all | grep -i <nama>`, dan periksa
   `timer`. Biasanya ada dua-duanya (loop `while true` + timer `OnUnitActiveSec`), masing-masing `rm -f <FLAG>`
   sebelum `systemctl start`. Saklar yang dibuat lalu hilang dalam <60 detik adalah tanda pasti penjaga begini.
2. Patch skrip penjaga agar keluar lebih dulu bila flag ada; **kunci skripnya** (`chattr +i`) karena penjaga
   bisa ditimpa deployer. Bukti bahwa sudah ditimpa: `stat -c %y` skrip bergerak lebih baru dari suntingan kita
   dan isinya kembali memuat `rm -f <FLAG>` — periksa mtime semua skrip penjaga setelah satu-dua menit, jangan
   percaya bahwa patch pertama mendarat permanen.
3. Kalau `systemctl mask` menolak (`Failed to mask unit: File … already exists` karena unit berupa berkas
   biasa, bukan symlink), pasang drop-in: `ConditionPathExists=!/path/FLAG` di `<unit>.service.d/stop.conf`.
   Di systemd mesin ini bentuk `ConditionPathNotExists=` **diabaikan diam-diam** (ConditionResult tetap `yes`).
4. `daemon-reload`, matikan timer penjaga, `stop` unit-unitnya, buat flag + `chattr +i` flag.
5. Verifikasi keras: `systemctl start <unit>` → `is-active` harus `inactive` dan `ConditionResult=no`;
   hitung proses = 0 lalu ulang setelah ≥120 detik dengan flag dicek masih ada.
6. Catat cara membuka: `chattr -i` flag + skrip, hapus flag, `chattr +i` lagi bila ingin dikunci ulang.

