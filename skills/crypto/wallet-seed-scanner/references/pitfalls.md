# Pitfalls

## Pitfalls

- **`hashlib.new("ripemd160")` gagal di OpenSSL 3** (`unsupported hash type`) — pakai `Crypto.Hash.RIPEMD160`.
- **`bech32` PyPI tidak punya `bech32m_encode`** — tulis sendiri polymod + `bech32`/`bech32m` (konstanta 1 vs `0x2BC830A3`).
- **Taproot salah bila kunci internal ber-y ganjil**: BIP340/341 mewajibkan lift ke y GENAP, jadi negasikan privkey
  (`k = N - k`) sebelum menghitung `tagged_hash("TapTweak", xonly)`. Tanpa itu sebagian indeks saja yang salah —
  hanya uji silang yang menangkapnya.
- **Tagged hash bukan `sha256(tag||msg)`** — `sha256(sha256(tag) || sha256(tag) || msg)`.
- **SOL bukan jalur secp**: `m/44'/501'/i'/0'` semua hardened, ed25519; privkey hex 32 byte mode B adalah secp,
  jadi tolak chain SOL di mode itu (atau salah alamat tanpa galat).
- **`bip-utils` memakai `Account(i)` sebagai bagian berjalan pada SOL** (bukan `AddressIndex(i)`); pemetaan itu juga
  bukti konvensi dompet nyata. `Change()` menuntut enum `Bip44Changes.CHAIN_EXT`.
- **Venv keracunan `PYTHONPATH`**: venv baru tetap mengimpor paket venv lain (mis. Python 3.14 ke 3.10) →
  `ImportError: cannot import name 'cli' from pip._internal` dan `pydantic_core` rusak. Selalu buat & panggil venv
  dengan `env -u PYTHONPATH -u VIRTUAL_ENV`.
- **Konfirmasi `funded` jangan mengulang provider yang sama** — `periksa()` yang dipanggil dua kali akan memilih
  provider utama lagi; buat fungsi konfirmasi eksplisit yang memakai daftar fallback.
- **`_slip10_ckd` menerima indeks mentah** lalu menambahkan `1<<31` sendiri; kalau pemanggil sudah menambahkan, guard
  "hanya hardened" menolak semuanya.
- **`insert into addresses` sebelum cursor** = alamat bisa hilang saat crash; **cursor sebelum insert** = cursor
  melompati alamat. Keduanya harus satu transaksi.
- **Tenang terhadap kegagalan provider**: menandai 429 sebagai `dead` meracuni seluruh hasil dan tidak bisa diperbaiki
  setelah dilaporkan.
- **Fetch absolut `/api/...` dari halaman di subpath menabrak panel induk** (balas 404 JSON milik panel) sehingga
  halaman tampak kosong tanpa error jelas — pakai `BASE = location.pathname.replace(/\/+$/,'')` untuk semua panggilan.
- **Saldo/rupiah di UI**: `Number(x).toString()` menghasilkan notasi ilmiah (`1.4e-7`) dan pembulatan 2 desimal
  membuat debu tampil `$0`. Format dengan desimal tetap yang dipangkas, tampilkan `<$0.01` untuk nilai di bawah satu sen.
- **Kolom alamat tanpa batas lebar** menabrak kolom saldo — beri `max-width` + `ellipsis` + padding, dan `nowrap` di sel angka.
- **Satu worker melayani satu job** (ORDER BY id): untuk menguji job kecil saat ada sapuan besar berjalan, pause job
  besar itu dulu, jangan menunggu atau menjalankan worker kedua.
- **Skrip uji yang memakai berkas DB TETAP tidak bisa dijalankan dua kali (atau bersamaan).** Gejalanya tidak jelas:
  `UNIQUE constraint failed: jobs.id` pada jalan kedua, dan `database is locked` saat dua jalan berbarengan. Pakai nama
  berkas per proses (`data/uji-<nama>-%d.db` dengan pid) dan hapus `""`/`-wal`/`-shm` sesudahnya — uji bisa diulang dan
  dijalankan paralel tanpa saling mengunci.
- **Asersi waktu pada backoff dibandingkan ke `checked_at` baris itu**, bukan `time.time()` saat assert: backoff
  percobaan pertama 0,6–1,4 dtk sehingga `next_try > sekarang` gagal acak. Bentuk stabil: `int(next_try) >= int(checked_at)`.
- **Hitung "duplikat" selalu dengan `job_id` di GROUP BY** (`GROUP BY job_id, chain, path, idx`). Mengelompokkan
  `chain, path, idx` lintas job melaporkan ribuan duplikat padahal invariannya per job — angka salah yang menggoda
  untuk disimpulkan sebagai "resume rusak".
- **Provider berbayar boleh didahulukan, tapi wajib ada cabang langsung**: proxy/kunci ekstra dipakai dulu, lalu
  permintaan yang sama DIULANG lewat jalur langsung bila proxy membalas 403/429 atau gagal konek (termasuk
  `httpx.ConnectTimeout`, bukan hanya `ConnectError`). Statistik pakai/gagal ditulis ke berkas karena API dan worker
  beda proses — pola lengkapnya di skill `egress`.

