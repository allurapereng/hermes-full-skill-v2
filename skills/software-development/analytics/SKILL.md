---
name: analytics
description: "Use when planning GA4 events, GTM and conversions."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Analytics

Perencanaan dan implementasi tracking GA4/GTM: dari keputusan bisnis → event
dictionary → pemasangan tag → validasi.

## When to Use

- Use when the user requests analytics setup, tracking plan, or GA4 event design.
- Use when a site/app needs conversion events marked, GTM tags wired, or existing
  tracking audited for duplicates and missing events.
- Use when asked "event apa yang harus dilacak" untuk signup, checkout, atau funnel.
- Bukan untuk: membangun warehouse/ETL atau dashboard BI, review privasi/legal
  (consent, DPA), optimasi iklan berbayar, atau desain halaman (pakai skill desain).

## Alur kerja

1. **Business Context** — keputusan apa yang akan diambil dari data ini? Apa
   konversi utamanya? Siapa yang membaca laporannya?
2. **Current State** — tracking apa yang sudah ada? Tools apa (GA4, Mixpanel,
   GTM)? Ada duplikasi atau event warisan?
3. **Technical Context** — stack apa? Ada kebutuhan privasi/consent?
4. **Measurement plan** — tulis tabel event sebelum coding:

   ```
   Event Name | Category | Properties | Trigger | Notes
   ---------- | -------- | ---------- | ------- | -----
   ```

5. **Implement** — GA4 property + data stream, pasang gtag.js atau GTM, aktifkan
   enhanced measurement, tambah custom event, tandai conversion di Admin.
6. **Validate** — DebugView/Realtime, parameter tidak terpotong, tidak dobel dengan
   event otomatis, consent mode dihormati.
7. **Monitor** — cek volume harian, event error, dan dokumentasikan semua keputusan.

## Event dictionary dan penamaan

- Jawab dulu: apa yang perlu diketahui? tindakan apa yang akan diambil? bekerja
  mundur ke event yang perlu dilacak.
- Nama: huruf kecil, underscore, spesifik: `cta_hero_clicked`, bukan `button_clicked`.
- Konteks masuk ke properti, bukan nama event.
- Setiap event harus menginformasikan keputusan; kualitas > jumlah event.
- Contoh nama: `signup_completed`, `button_clicked`, `form_submitted`,
  `article_read`, `checkout_payment_completed`.
- Dokumenkan nama properti dan tipe datanya; konsisten antar event.

## Perintah nyata

```javascript
// gtag.js — di bawah snippet Google tag
gtag('event', 'signup_completed', {
  method: 'email',
  plan: 'free'
});

// GTM dataLayer
window.dataLayer = window.dataLayer || [];
window.dataLayer.push({
  event: 'checkout_payment_completed',
  value: 49.9,
  currency: 'IDR',
  items: [{ item_id: 'pro-monthly', quantity: 1 }]
});
```

```bash
# kirim event uji lewat Measurement Protocol (server-side)
curl -s -X POST "https://www.google-analytics.com/mp/collect?measurement_id=G-XXXXXXX&api_secret=SECRET" \
  -H "Content-Type: application/json" \
  -d '{"client_id":"12345.6789","events":[{"name":"signup_completed","params":{"method":"email"}}]}'

# validasi nama event: huruf kecil, underscore, tidak diawali angka
python3 - <<'PY'
import re
names = ["signup_completed", "CTA-Hero Click", "2fa_enabled"]
for n in names:
    print(n, bool(re.fullmatch(r"[a-z][a-z0-9_]{0,39}", n)))
PY

# cari event yang dipicu di kode
rg -n "gtag\(|dataLayer\.push|track\(" src/ | head -40
```

## Jebakan

- **Vanity metrics** (pageview total) bukan event keputusan.
- **Spasi dan karakter khusus** ditolak/diubah GA4; jangan pakai camelCase.
- **Duplikasi dengan enhanced measurement**: `page_view`, `scroll`, `outbound_click`
  bisa dobel bila ditambah manual.
- **PII di properti** (email, nomor HP, nama) melanggar kebijakan GA4; kirim ID acak.
- **Conversion ditandai di UI tapi event tidak pernah terkirim** — cek DebugView
  sebelum mengklaim selesai.
- **Mengubah nama/parameter setelah rilis** memutus laporan historis; versioning
  event dictionary.
- **Parameter bernilai tinggi/array** melebihi batas kartu/ekspor; pilih dimensi
  yang penting saja.

## Verifikasi

- Satu event uji muncul di DebugView/Realtime dengan parameter lengkap dan tidak dobel.
- `rg` tidak menemukan nama event lama (camelCase/spasi) di kode.
- Tabel event dictionary mencakup trigger dan pemilik; cocok dengan kode.
- Uji satu nama event sengaja salah; validator harus menolak.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/event-library.md
- references/ga4-implementation.md
- references/gtm-implementation.md

## Sumber

- https://developers.google.com/analytics/devguides/collection/ga4/events — setup event GA4 via gtag/GTM.
- https://developers.google.com/analytics/devguides/collection/ga4/reference/recommended-events — daftar event rekomendasi per vertikal.
- https://developers.google.com/analytics/devguides/collection/ga4/event-parameters — aturan dan batas parameter event.
