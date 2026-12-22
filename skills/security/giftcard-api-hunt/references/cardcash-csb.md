# CardCash & CSB — pintu dan jurangnya

## CardCash

Header aplikasi publik dipanen dari lalu lintas web `www.cardcash.com/buy-gift-cards/`:

```
POST https://production-api.cardcash.com/v3/session
Header: x-cc-app: q3vsT1zXO   → 200 {sessionId, expiresInSeconds}
Token JWT dikirim balik di header `authorization`.
```

Alur partner: `/session` → `/customers/login` → `/merchants/buy/bulk` → inventory → purchase → `wallet cards` (nomor + PIN).

Garis pemisah penting:

- **Produksi**: order nyata, pembayaran nyata. Login customer wajib; pendaftaran customer lewat web (Cloudflare menantang POST curl, jadi lakukan lewat browser atau `fetch` di dalam halaman).
- **Sandbox** `https://sandbox-api.cardcash.com/v3`: pembayaran tidak ditagih, order dipenuhi seketika, kartu bisa langsung dibuka. Tetapi `x-cc-app` sandbox **diterbitkan terpisah** oleh account manager; kunci produksi di atas dibalas 400 di sandbox. Jangan menebak nilai (`test`, `sandbox`, `demo`) — semua 403/400.

Kalau kunci sandbox didapat, alur penuh bisa dijalankan tanpa uang dan nomor+PIN keluar dari `/wallet` setelah purchase.

## CSB (CryptoStoryBank / csbpanel)

- Panel: `panel.csbpanel.com` (registrasi `/register`) — **invite-only**, kode `CSB-XXXX-XXXX-XXXX-XXXX` dari tim platform.
- API sandbox: `papi.csbpanel.com`, kunci `pk_sandbox_<12hex>_<secret>` lewat header `X-Api-Key` (hanya kunci sandbox; `pk_live_` wajib tanda tangan).
- Ada `POST /partner/v2/sandbox/advance` untuk melompati penantian state.
- Ini penerbit kartu (bukan reseller GC): berguna untuk kartu pembayaran, bukan kode gift card merchant.

## Cardpool

Dokumentasi `cardpool-docs.readthedocs.io` hanya sisi **jual** (konsumen/partner menjual GC ke Cardpool), jadi tidak menghasilkan kode baru untuk dibeli.
