# Generator lemah & pemeriksa master seed (RDK03)

Alat `scripts/cek_seed_lemah.py` menerima **master seed hex** (bukan frasa) lalu menurunkan
alamat pada index deterministik. Tujuannya menilai wallet yang lahir dari generator dengan
entropi rendah: string 64 karakter terlihat 256-bit, padahal ruang tebakan hanya 15–48 bit.

## Kelas generator di katalog

| kelas | entropi | sumber nyata | cara menghasilkan |
|---|---|---|---|
| minstd | 31 bit | `std::minstd_rand` C++11 | LCG 48271 mod 2^31−1 |
| randu | 31 bit | RANDU klasik | LCG 65539 mod 2^31, korelasi kuat |
| java | 48 bit | `java.util.Random` (OpenJDK) | LCG 25214903917, 11, mod 2^48 |
| java-sec | 48 bit | SecureRandom di-seed satu long | sama, seed 48 bit |
| milk-sad | 32 bit | CVE-2023-31290 | `time(nullptr)` masuk ke frasa/seed |
| time | 32 bit | `time(NULL)` langsung | epoch detik |
| pid-time | 47 bit | server umum | PID 15 bit + epoch 32 bit |
| urandom-boot | 32 bit | /dev/urandom fase boot | hanya waktu |
| mt19937 | 32 bit | `std::mt19937` seed 32 bit | MT dengan seed satu word |

`daftar` mencetak tabel ini. `gen --kelas X --mulai A [--sampai B|--jumlah N]` menghasilkan
kandidat seed hex; hasilnya bisa langsung disalurkan ke `berkas`.

## Perintah

```bash
python3 cek_seed_lemah.py daftar
python3 cek_seed_lemah.py hex 5eb00bbd… --skema b44,b84,b86 --indeks 0-19
python3 cek_seed_lemah.py berkas kandidat.txt --skema b44 --indeks 0-9 --keluar hasil.jsonl
python3 cek_seed_lemah.py gen --kelas time --mulai 1362096000 --sampai 1362096060
```

Skema: `b32` (m/i), `b44` (P2PKH), `b49` (P2SH-P2WPKH), `b84` (P2WPKH), `b86` (P2TR key-path).
`--testnet` memakai hrp `tb` dan versi P2PKH/P2SH testnet.

## Aturan teknis

- Master seed = bahan HMAC `"Bitcoin seed"`; panjang 16–128 hex diterima, dipad kiri ke 32 byte.
  Frasa BIP39 **tidak** diterima langsung — ubah dulu dengan `seedscope.py audit`/`seed_dari_frasa`.
- Index 0–19 untuk rantai luar (`/0/i`). Wallet lama bisa memakai rantai dalam (`/1/i`) atau
  index > 20; sapu berurutan dan berhenti setelah **gap 20** kosong, jangan lompat.
- BIP49 dihitung sebagai P2SH atas redeem script `0x0014‖HASH160(pub)`.
- BIP86 memakai tweak TapTweak key-path; jangan pakai `P` lama setelah negasi (vektor BIP86 menangkapnya).
- Alamat saja tidak membuktikan dompet berisi dana. `cek_seed_lemah.py` tidak menghubungi jaringan;
  pemeriksaan saldo memakai sumber terpisah (API/UTXO) agar alat tetap offline dan deterministik.
- RIPEMD160 tidak selalu tersedia di OpenSSL 3; skrip memuat implementasi murni sebagai fallback
  dan menguji vektor `""`/`"abc"` sebelum dipakai.

## Vektor uji (wajib lulus)

Seed frasa `abandon ×11 + about` (128 hex, dari PBKDF2 BIP39):

```
m/44'/0'/0'/0/0  1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA
m/84'/0'/0'/0/0  bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu
m/86'/0'/0'/0/0  bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr
```

## Jebakan

- Menukar frasa dengan seed hex: frasa 12 kata → PBKDF2 2048 dulu; master seed hex langsung HMAC.
- Memakai versi P2PKH testnet (0x6F) di mainnet menghasilkan alamat valid tapi salah jaringan.
- Generator `time` menghasilkan seed 32 bit yang ditulis sebagai 64 hex berawalan nol; tanpa padding
  kiri, panjangnya bisa 16 karakter dan dulu ditolak.
- `java`/`minstd`/`randu` hanya butuh beberapa bit; enumerasi jendela waktu beberapa menit sudah
  menutup seluruh ruang. Untuk `pid-time`, PID 1–32768 × detik = 47 bit, masih terjangkau.
- MT19937 dengan seed 32 bit aman hanya bila seed-nya sendiri kuat; seed dari waktu tetap lemah.
