## Authorize.Net — jalur yang bekerja (JSON, tanpa SDK)

Endpoint JSON (bukan XML walau path-nya `xml/v1`):

```
sandbox  https://apitest.authorize.net/xml/v1/request.api
produksi https://api.authorize.net/xml/v1/request.api
hosted   https://test.authorize.net/payment/payment      (sandbox — token dikirim lewat POST)
         https://accept.authorize.net/payment/payment    (produksi)
```

1. **Otorisasi** — `POST` body `{"createTransactionRequest":{"merchantAuthentication":{"name":API_LOGIN,"transactionKey":KEY},"transactionRequest":{"transactionType":"authOnlyTransaction","amount":"2.00","payment":{"creditCard":{"cardNumber":…,"expirationDate":"YYYY-MM","cardCode":…}},"billTo":{…"country":"US"}}}}`.
   JANGAN sertakan `customer`/`order` di sini — XSD menolaknya (E00003).
   `authOnlyTransaction` menahan dana tanpa menangkap — pakai ini untuk uji, bukan `authCaptureTransaction`.
2. **Hosted page (link checkout milik operator)** — `{"getHostedPaymentPageRequest":{"merchantAuthentication":{…},"transactionRequest":{"transactionType":"authCaptureTransaction","amount":"2.00","order":{"invoiceNumber":"<kode link>"}},"hostedPaymentSettings":{"setting":[…hostedPaymentReturnOptions lengkap…]}}}` → respons `token` → POST ke URL hosted.
   Di request INI `order`/`customer` diterima (beda dari createTransactionRequest) dan
   `order.invoiceNumber` adalah kunci mencocokkan Silent Post ke link.
3. **LinkId (Simple Checkout)** tidak bisa dibuat lewat API: dibuat di Merchant Interface akun
   operator (Tools/Simple Checkout), lalu LinkId ditempel ke panel. Jangan pernah menyapu LinkId
   milik merchant lain.

Tabel kartu uji, kode AVS/CVV, dan contoh payload: `references/authorize-net-codes.md`.

