# Pool RPC terverifikasi + inventaris kontrak ber-provenance

Dipakai saat perlu menyapu ratusan/ribuan alamat on-chain: satu endpoint akan kena 429 di menit ke-10 dan
hasilnya tampak "bersih" padahal node-nya bisu. Pool + gerbang ini yang membuat sapuan panjang bisa dipercaya.

## 1. Gerbang sebelum sebuah endpoint boleh dipakai
Endpoint hanya masuk pool kalau SEMUA ini lulus (satu RPC yang bohong lebih berbahaya dari RPC yang mati):

| Cek | Cara | Gagal → |
|---|---|---|
| chain benar | `eth_chainId` == chainId harapan **dan** `net_version` == str(chainId) | `chain_salah` (buang) |
| node siap | `eth_syncing` == false | tunda |
| data segar | timestamp blok `latest` < 120 s | `blok tua` |
| tinggi hidup | dua poll berjeda (~20 s): `blockNumber` naik **atau** selisih ≤ 5 dari median provider lain | `beku` |
| hash sepakat | pada tinggi yang sama, mayoritas provider harus punya `hash` identik; minoritas dibuang | `hash_beda` |
| bisa dipakai | `eth_getCode` balas nilai (bukan null) | buang |

Hasil lapangan satu korpus ~165 endpoint: ~40% lulus, mayoritas gagal karena "tak menjawab chainId" dari IP datacenter
(bukan berarti endpoint mati global — dari lokasi/IP lain bisa hidup), dan 3-5 endpoint dibuang karena **hash berbeda pada
tinggi sama** = lebih baik dibuang daripada dipakai.

## 2. Rotasi, pensiun, dan laju
- Batasi laju **per host** (token bucket), bukan per URL: `https://a.tld/x` dan `https://a.tld/y` satu kuota.
- Semaphore per host ~3 untuk probe; 16 worker ke satu gateway = 429 massal untuk semua orang.
- Endpoint gagal beruntun → **pensiun 10 menit**, jangan retry selamanya.
- Pensiun + rotasi harus dibaca dinamis oleh alat pemakai (load dari berkas pool), supaya perbaikan pool langsung dipakai
  semua mesin tanpa edit ulang.

## 3. Pola pemilih yang dipakai bersama
```python
# rpc_rot.py (dipakai detektor, enumerator, dan pabrik-pabrik)
def pilih(chain_id, bawaan=None):      # -> daftar URL layak (yang pensiun disaring)
def rotator(chain_id):                 # -> fungsi nxt() bergilir, thread-safe
def gagal(url):                        # tandai pensiun 10 menit
```
Alat pemakai cukup `import rpc_rot; RPC_SEHAT = rpc_rot.pilih(8453) or RPC_SEHAT_BAWAAN`.
Jadwalkan probe ulang berkala (tiap beberapa jam) supaya endpoint mati keluar dan yang hidup masuk sendiri.

## 4. Selenium/probe jangan menilai dari status HTTP
`200` + body sampah lebih berbahaya dari `500`. Yang dinilai adalah **isi**: chainId angka, hash blok, timestamp.
Dan kalau sebuah alat bilang "fungsi ini bisa dipanggil" sementara analisis lain bilang tidak, putuskan dengan alat
independen (`cast call <addr> <selector> --rpc-url <rpc>` di ≥2 RPC) — JANGAN dari hasil batch ber-indeks.

## 5. Inventaris kontrak baru (sumber → kolam uji)
Urutan yang menghasilkan daftar yang bisa diuji, bukan tumpukan teks:
1. **Seed**: DefiLlama `/protocols` (filter `tvl`), `/v2/chains` untuk chainId, Chainlist untuk RPC per chain.
2. **Alamat**: `DefiLlama-Adapters` (raw `projects/<slug>/index.js`) = sumber paling padat — ambil konteks rantai dari
kunci blok (`ethereum:`, `base:`, `arbitrum:`, …) di dalam berkas; plus daftar kontrak terverifikasi-baru per chain.
3. **Gerbang per alamat**: checksum EIP-55 (tolak yang gagal → karantina, jangan dibuang), chainid dikenal,
   `eth_getCode` non-kosong (`eoa_or_empty` dicatat, bukan dihapus), dedup PRIMARY KEY `(chainid, alamat_lower)`.
4. **Provenance wajib**: setiap alamat menyimpan URL/berkas sumbernya; alamat tanpa sumber = tidak masuk.
5. **Dedup lintas putaran**: simpan daftar alamat yang sudah diperiksa, dan salurkan hanya yang BARU ke mesin uji
   (memindai ulang koin/kontrak lama = buang waktu).
6. **Resume via sqlite**, bukan mulai dari nol; ekspor JSONL + karantina + manifest (jumlah, verified, proxy, 429).

## 6. Jebakan tipe data saat menyimpan seed
- Field dari API sering **berupa list** walau terlihat string (mis. `github` = `["https://…", …]`) → `sqlite3`
  melempar `type 'list' is not supported`. Koersi dulu (list → gabung `"|"`), dan bungkus JSON untuk objek.
- `chainId` bisa datang sebagai string/float; cast ke int sebelum jadi kunci.
