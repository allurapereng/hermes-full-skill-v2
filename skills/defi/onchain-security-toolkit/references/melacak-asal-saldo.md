# Melacak asal saldo/transfer lewat RPC (resep + angka nyata)

Pola ini dipakai untuk menjawab pertanyaan forensik seperti "dari mana saldo wallet ini" tanpa memindai riwayat
seluruh jaringan, dan tanpa menyerahkan jawaban "tidak tahu".

## Kenapa bukan `eth_getLogs` besar

Node publik membalas hasil kosong untuk rentang blok yang lebar — kueri diam-diam gagal, tidak ada galat, dan
kesimpulan "tidak ada transfer" yang ditarik dari situ **salah**. Pada satu kasus nyata, 5.184 kueri berjendela
lebar menemukan 0 transfer, padahal ada transfer 2,427963 USDC masuk beberapa hari sebelumnya. Aturan: pindai lebar
hanya untuk menyempitkan; **pembuktian selalu dari bisect + jendela ±2 blok.**

## Resep bisect (mencari blok pertama saat saldo menjadi > 0)

```python
# balanceOf(address) — saldo token ERC-20 pada blok tertentu
#   selector 0x70a08231 + alamat 20 byte dipad ke kanan sampai 64 hex
DATA = "0x70a08231" + addr.lower().rjust(64, "0")

def saldo(blok):
    r = rpc("eth_call", [{"to": TOKEN, "data": DATA}, hex(blok)])
    return int(r, 16) / 10 ** DECIMALS

lo, hi = blok_di_bawah_yang_masih_0, blok_yang_saldo_masih_ada
assert saldo(lo) == 0 and saldo(hi) > 0          # pastikan batasnya benar dulu
while hi - lo > 1:
    mid = (lo + hi) // 2
    if saldo(mid) > 0: hi = mid
    else:              lo = mid
blok_masuk = hi                                    # di sini saldo pertama kali muncul
```

Cari batas atas dengan mengambil beberapa titik (≥ 5× blok ke belakang, ~20× blok, setengah tahun) — dua titik
sudah cukup untuk membracket, dan bracket yang benar membuat bisect hanya ~25 panggilan.

## Mengambil transaksinya

```python
TOPIC_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
lg = rpc("eth_getLogs", [{"fromBlock": hex(blok_masuk - 2), "toBlock": hex(blok_masuk + 2),
                          "address": TOKEN,
                          "topics": [TOPIC_TRANSFER, None, "0x" + addr.lower().rjust(64, "0")]}])
tx = rpc("eth_getTransactionByHash", [lg[0]["transactionHash"]])
```

Yang dibaca dari hasilnya dan disebut di laporan: `transactionHash` · blok + `timestamp` (jadikan jam UTC) ·
pengirim (`topics[1][-40:]` dan `tx["from"]`, dua-duanya bisa berbeda orangnya) · jumlah (bagi desimal token) ·
selector input.

## Klasifikasi: settlement x402 / gasless vs transfer manual

Signature yang terlihat pada pembayaran USDC gasless (x402/CDP): input `0x23b872dd` (`transferFrom`), pemanggil adalah
**alamat operasional fasilitator** (bukan pengguna), dan penerima adalah kita. Kesimpulannya bukan "seseorang mengirim
USDC" melainkan **"kita dibayar lewat settlement x402"** — beda sifat, dan beda nilainya untuk laporan.

## Saldo yang bukan hasil satu transfer

Kalau saldo sekarang < jumlah transfer masuk, ulangi bisect untuk tiap penurunan (kondisi `saldo(mid) < nilai_masuk`):
selisih kecil (0,001–0,1) biasanya biaya uji/layanan, dan itu dilaporkan sebagai baris keluar tersendiri dengan
tx-nya — bukan diabaikan sebagai pembulatan.

## RPC yang mendukung `eth_call` historis (arsip) — per urutan ketahanan

| URL | Catatan |
|---|---|
| `https://base-rpc.publicnode.com` | arsip, stabil untuk bisect |
| `https://1rpc.io/base` | arsip, cocok untuk menyilang-cek |
| `https://base.drpc.org` | arsip |
| `https://mainnet.base.org` | arsip, paling cepat kena rate-limit |
| `https://base.gateway.tenderly.co` | arsip tapi **429** setelah ribuan kueri beruntun |

`base.meowrpc.com` tidak melayani `eth_call`; `base.llamarpc.com` membalas 525. Laju ~1,5 dtk/kueri aman untuk bisect
25 langkah sambil menyilang-cek di RPC kedua.

## Koreksi yang wajib diingat

- **Base ≈ 250 ms/blok.** Menghitung "N hari lalu" dari selisih blok dengan asumsi 2 s/blok meleset ~8× — pakai
  `timestamp` blok, jangan aritmetika blok.
- **Bentuk alamat diperiksa lokal dulu** (`len` setelah `0x` = 40 dan regex hex). Laporan "alamat invalid" dari sebuah
  API sering konstraksi input; salinan lokal yang benar membuktikan wallet sehat, dan klaim yang salah lebih mahal
  daripada satu baris verifikasi.
