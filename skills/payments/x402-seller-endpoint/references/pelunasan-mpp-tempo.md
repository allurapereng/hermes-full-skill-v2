# Pelunasan MPP (Tempo charge) di tepi — prosedur yang TERBUKTI

Status: 2026-12-15. End-to-end LUNAS dengan uang nyata (tx `0xd5015fd4d053b7c059b59842ed9a5035b9de8d694757f34946234cd008182643`, HTTP 200 + data keluar).

## Kenapa di tepi, bukan di origin

Origin kita PHP (hosting LiteSpeed). PHP tidak punya Keccak-256 yang andal — `hash('sha3-256')` adalah NIST SHA3, fungsi yang BERBEDA dari Keccak Ethereum. Jadi:

- Verifikasi tanda tangan/memo on-chain -> di **tepi (Node/Vercel)**, pakai `viem` (`keccak256`).
- Origin PHP hanya menerima bukti **HMAC-SHA256** (`hash_hmac`), yang tidak butuh Keccak sama sekali.

## Bentuk challenge (WWW-Authenticate)

```
Payment id="chg_<uuid>", realm="<host tepi>", method="tempo", intent="charge",
        request="<base64url JSON>", expires="<ISO-8601 +5 mnt>"
```

- `request` = objek Table 1 draft-tempo-charge-00: `{currency, amount, recipient, description?}`.
- `currency` = alamat TIP-20 di Tempo. pathUSD = `0x20c0000000000000000000000000000000000000` (6 desimal).
- `amount` = satuan base-10 tanpa titik, basis 6 desimal (mis. $0,02 = `"20000"`).
- **Turunkan `amount` dan `recipient` dari kuotasi 402 milik origin sendiri** (`accepts[0].maxAmountRequired` + `accepts[0].payTo`) supaya tidak ada dua sumber kebenaran.
- `realm` WAJIB == host origin yang didaftarkan, kalau tidak audit MPPScan menolak SELURUH origin: `Payment realm X does not match origin host Y`. Ambil dari `req.headers.host`.

## Memo atribusi 32 byte (satu-satunya bagian kripto yang sulit)

| offset | panjang | isi |
|---|---|---|
| 0 | 4 | `keccak256("mpp")[0..4]` = `0xef1ed712` |
| 4 | 1 | versi `0x01` |
| 5 | 10 | `keccak256(realm)[0..10]` |
| 15 | 10 | `keccak256(clientId)[0..10]`, atau 10 byte nol |
| 25 | 7 | `keccak256(challengeId)[0..7]` |

Vektor uji resmi (harus cocok byte-per-byte): realm `api.example.com`, clientId `my-app`, id `kM9xPqWvT2nJrHsY4aDfEb`
-> `0xef1ed712011ece072f76bd8b82350e3a180fb9d0177aa2f3711128fb265e760d`

Pencocokan HANYA segmen realm + challengeId; `clientId` **tidak** ikut dinilai (per spec).

## Verifikasi pelunasan (mode push, `type="hash"`)

Kredensial dari klien: `Authorization: Payment <base64url-nopad(JSON)>` dengan
`{"challenge": {id, realm, method, intent, request, expires}, "payload": {"hash": "0x…", "type": "hash"}, "source": "did:pkh:eip155:4217:0x…"}`.

Langkah verifikasi (urutan ini):
1. `pl.type === "hash"` dan `pl.hash` ada; `id` ada; belum terpakai; belum kedaluwarsa; realm cocok.
2. `eth_getTransactionByHash(hash)` ke `https://rpc.tempo.xyz`.
3. **Baca `calls[0].to` dan `calls[0].input`** — LIHAT JEBAKAN.
4. Decode `transferWithMemo(address,uint256,bytes32)`: selector `0x95777d59`; argumen = penerima (word 1), jumlah (word 2), memo (word 3).
5. Penerima == `payTo`; jumlah >= kuotasi; memo cocok (realm + id).
6. `eth_getTransactionReceipt` -> `status == 1`.
7. Tandai challenge terpakai (single-use) lalu layani.

Pelunasan mode ini **tidak butuh gas dari kita**: klien menyiarkan sendiri, dan bila `feePayer` false/omitted, KLIEN yang membayar fee (draft bagian 4.5). Server hanya membaca.

## Bukti ke origin (jembatan HMAC)

Tepi mengirim, saat verifikasi lulus:
```
x-mpp-lunas      = HMAC_SHA256(challengeId + "|" + txHash, rahasia)
x-mpp-challenge  = challengeId
x-mpp-tx         = txHash
x-mpp-payer      = from
```
Origin menghitung ulang `hash_hmac('sha256', $id.'|'.$tx, $rahasia)` + `hash_equals`, lalu melewati gerbang bayar. Rahasia: 0600 di tepi (env `MPP_HMAC`), 0600 di hosting (di LUAR web root).

## JEBAKAN YANG MEMAKAN WAKTU (semuanya terbukti di lapangan)

1. **Transaksi Tempo tipe `0x76` TIDAK punya field `to` maupun `input`.** Pemanggilan ada di `calls[0]`. Decoder yang membaca `tx.to`/`tx.input` selalu gagal ('bukan transferWithMemo') walau transfernya sah di rantai. Ini penyebab kegagalan pertama.
2. **undici (Node 26) tersandung `ZSTD_error_prefix_unknown`** saat tepi/origin mengirim `content-encoding: zstd`; `fetch` gagal sebelum apa pun tercetak, dan `accept-encoding: identity` TIDAK menolong. Pakai `curl` untuk jalur HTTP, sisakan `viem` untuk pembayaran.
3. **`eth_account` menolak alamat non-checksum** (`Transaction had invalid fields: {'to': ...}`) -> `eth_utils.to_checksum_address`.
4. Konstruksi transaksi Tempo: pakai SDK, jangan tulis RLP sendiri — `viem/tempo` (`createClient({account: Account.fromSecp256k1(pk), chain: tempo, feeToken: pathUSD})` lalu `client.token.transferSync({amount, to, token, memo})`).
5. Kuota rel 'MPP_CHALLENGE_*' di audit MPPScan merespons perbaikan **param header langsung** (id, expires, request) tetapi `request.recipient` dan `extensions.bazaar.schema.*` TIDAK bergerak walau jalurnya ada di body, header, dan akar challenge — hipotesis cache (dibantah: `x-cache-status: MISS`) maupun padding base64url (dibantah: 3x daftar ulang ber-padding) sama-sama GUGUR. Catat sebagai belum terjelaskan; jangan buang kuota menebak.
6. `eth_getLogs` di Tempo tidak diperlukan; membaca transaksi cukup.

## Alat siap pakai

- `scripts/verifikasi_mpp.py` — verifier mandiri + self-test vektor memo (`--sapa`) dan mode layan HTTP.
- `node/bayar_mpp.mjs` — pembayar uji end-to-end (curl untuk HTTP, viem untuk bayar), menulis `HASIL-BAYAR-MPP.txt`.
- `scripts/danai_tempo.py` — jembatan USDC(Base) -> pathUSD(Tempo) via Relay (`--lihat` sebelum `--kirim`).
- `scripts/pantau_bayar.py` — pemantau pemasukan: baca corong, pisahkan pembeli luar dari uji sendiri, notifikasi Telegram hanya untuk uang masuk BARU dari luar.
