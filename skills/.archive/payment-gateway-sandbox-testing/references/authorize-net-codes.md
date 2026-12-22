# Authorize.Net — kartu uji, kode respons, AVS/CVV

## Kartu uji sandbox (hanya berlaku di sandbox)

| nomor | merek | hasil |
|---|---|---|
| 4007000000027 | Visa | approved |
| 4012888818888 | Visa | approved |
| 4111111111111111 | Visa | approved |
| 5424000000000015 | Mastercard | approved |
| 370000000000002 | Amex | approved (CVV 1234) |
| 6011000000000012 | Discover | approved |
| 4222222222222 | Visa | declined |

Masa aktif: tanggal apa pun di masa depan (`12/30` → `2030-12`). CVV `123` (Amex `1234`).
ZIP AVS: `46282` = cocok, ZIP lain = tidak cocok. Nama/alamat uji: `123 Main St`.

## responseCode

| kode | arti |
|---|---|
| 1 | approved |
| 2 | declined |
| 3 | error |
| 4 | held for review |

## avsResultCode

| kode | arti |
|---|---|
| Y | street + ZIP cocok |
| A | street cocok, ZIP tidak |
| Z | ZIP cocok, street tidak |
| N | street & ZIP tidak cocok |
| W | ZIP 9 digit cocok, street tidak |
| U | tidak tersedia (bank tidak mendukung) |
| G | bank luar negeri, AVS tidak didukung |

## cvvResultCode

| kode | arti |
|---|---|
| M | cocok |
| N | tidak cocok |
| P | belum diproses |
| S | merchant menandai CVV tidak diperlukan |
| U | tidak tersedia |
| X | cocok tapi AVS gagal |

## Payload minimum (JSON, auth-only)

```json
{
  "createTransactionRequest": {
    "merchantAuthentication": {"name": "API_LOGIN", "transactionKey": "KEY"},
    "refId": "edu-1700000000",
    "transactionRequest": {
      "transactionType": "authOnlyTransaction",
      "amount": "2.00",
      "payment": {"creditCard": {"cardNumber": "4007000000027", "expirationDate": "2030-12", "cardCode": "123"}},
      "billTo": {"firstName": "Michael", "lastName": "Turner", "address": "4821 Orange Blossom Trl",
                 "city": "Orlando", "state": "FL", "zip": "46282", "country": "US",
                 "phoneNumber": "4075550142"},
      "customer": {"email": "m.turner@example.com"},
      "order": {"invoiceNumber": "EDU-1700000000"}
    }
  }
}
```

Jawaban sukses: `transactionResponse.responseCode`, `.authCode`, `.transId`, `.avsResultCode`,
`.cvvResultCode`, `.accountNumber` (sudah dimasker jadi `XXXX0027`).

## Payload hosted page

```json
{
  "getHostedPaymentPageRequest": {
    "merchantAuthentication": {"name": "API_LOGIN", "transactionKey": "KEY"},
    "transactionRequest": {"transactionType": "authCaptureTransaction", "amount": "2.00"},
    "hostedPaymentSettings": {"setting": [
      {"settingName": "hostedPaymentReturnOptions", "settingValue": "{\"showReceipt\": false}"},
      {"settingName": "hostedPaymentPaymentOptions", "settingValue": "{\"cardCodeRequired\": true}"}
    ]}
  }
}
```

→ `{"token": "..."}` lalu `https://test.authorize.net/payment/payment?token=<token>`.
Token berumur pendek; buat baru tiap kali halaman dibuka.

## Galat tingkat pesan

| kode | arti |
|---|---|
| E00003 | elemen tidak valid (mis. panjang/format transactionKey) |
| E00007 | autentikasi gagal (login/key salah) |
| E00027 | transaksi ditolak (lihat `transactionResponse.errors`) |

Kalau `messages.resultCode == "Error"`, tidak ada `transactionResponse` — normalizer wajib
mengembalikan kunci lengkap (string kosong) supaya pemanggil tidak `KeyError`.

## Stripe (pembanding cepat)

Kartu uji `4242 4242 4242 4242` (sukses), `4000 0000 0000 0002` (declined), `4000 0025 0000 3155`
(perlu 3DS). Kunci `sk_test_…` hanya untuk server; jangan pernah ditaruh di HTML.
