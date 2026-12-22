---
name: i18n-localization
description: 'Use when adding i18n, plurals, and RTL to an app.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [i18n, localization, react-i18next, next-intl, icu, rtl]
triggers:
  - menambahkan terjemahan dan ganti bahasa di React/Next.js/Python
  - memperbaiki pluralisasi, format tanggal/angka, atau layout RTL
  - mencari string hardcoded dan key terjemahan yang hilang
dependencies:
  - react-i18next + i18next (React) atau next-intl (Next App Router)
  - Python gettext untuk backend Python
  - python3 untuk scripts/i18n_checker.py
metadata:
  hermes:
    category: software-development
    tags: [i18n, localization, react-i18next, next-intl, icu]
---

# i18n-localization — terjemahan, plural, format locale, RTL

Pilih library sesuai stack. `react-i18next`: `useTranslation()` mengembalikan
`t` dan instance `i18n`; beberapa namespace bisa dimuat sekaligus
(`useTranslation(['ns1','ns2'])`) dan `t` default ke namespace pertama, sedangkan
`t('key',{ns:'ns2'})` memilih namespace lain. `next-intl` di App Router memakai
`messages/<locale>.json`, `src/i18n/request.ts` (`getRequestConfig`), plugin
`createNextIntlPlugin`, dan `NextIntlClientProvider` untuk Client Component.
Plural kompleks memakai ICU MessageFormat.

## When to use

- Menambah dukungan bahasa baru atau mengganti teks hardcoded menjadi key.
- Teks plural salah (mis. "1 items"), format tanggal/angka mengikuti locale
  yang salah, atau layout RTL rusak.
- Perlu memeriksa locale file yang belum lengkap dan string hardcoded.

**Bukan untuk:** menerjemahkan konten pemasaran dengan istilah merek tanpa
glosarium; mengubah teks legal tanpa reviewer manusia; menulis ulang CSS
menyeluruh — fokus pada key, format, dan arah teks. Untuk backend non-Python,
gunakan library i18n setara.

## Langkah kerja

1. Pasang library sesuai stack, lalu inisialisasi sekali di edge (mis.
   `i18n.ts` untuk i18next atau `src/i18n/request.ts` untuk next-intl).
2. React:

```jsx
import { useTranslation } from 'react-i18next';

export function Welcome() {
  const { t, i18n } = useTranslation('home');
  return <h1>{t('welcome.title')}</h1>;
}
```

   Hook men-suspend komponen selama terjemahan dimuat; bungkus dengan
   `<Suspense>` atau matikan perilaku itu. Ganti bahasa dengan
   `i18n.changeLanguage('id-ID')`.

3. Next.js App Router: taruh pesan di `messages/en.json`, buat
   `src/i18n/request.ts` yang mengembalikan `{locale, messages}`, daftarkan
   `createNextIntlPlugin()`, lalu pakai `useTranslations('Home')` di komponen
   dan `NextIntlClientProvider` di root layout untuk Client Component.
4. Python: `from gettext import gettext as _` dan bungkus string dengan `_()`.
5. Plural ICU — `other` wajib, `#` diformat sesuai locale:

```icu-message-format
{count, plural, =0 {No items} one {# item} other {# items}}
```

   Kategori mengikuti CLDR: Inggris `one/other`, Rusia `one/few/many/other`,
   Arab enam kategori, Jepang hanya `other`. `offset:1` menggeser angka.
6. Format tanggal/angka dengan `Intl.DateTimeFormat` / `Intl.NumberFormat`,
   jangan manual. Untuk RTL, set `dir="rtl"` dan gunakan properti logis
   (`margin-inline-start`, bukan `margin-left`).
7. Jalankan pemeriksa heuristik dan tangani keluarannya:

```bash
python3 scripts/i18n_checker.py .
```

   Exit 0 berarti tidak ada isu yang terdeteksi oleh heuristik; exit 1 berarti
   ada isu kritis. Ini bukan audit lokalisasi lengkap.
8. Uji: ganti locale di UI, cek fallback language, dan pastikan key ada di
   semua file locale.

## Edge case

- `keyPrefix` membuat `t('ns:key')` tidak resolve — pakai key relatif atau
  namespace terpisah.
- Tanpa `<Suspense>`, hook bisa menahan render saat namespace belum siap.
- Kategori plural berbeda per bahasa; jangan hanya menyediakan `one/other`
  untuk Arab/Rusia.
- Teks Jerman ~30% lebih panjang; uji layout, jangan asumsikan lebar.
- Jangan gabungkan kalimat dengan `+`; gunakan ICU `select`/`plural` agar
  urutan kata bisa berbeda.
- `other` tanpa cabang matching akan error/salah; selalu sediakan `other`.

## Guardrail

- Jangan menaruh string yang terlihat pengguna langsung di komponen.
- Jangan menghapus key locale yang belum diverifikasi; cari pemakaian dulu.
- Jangan memakai terjemahan mesin untuk teks legal/keamanan tanpa review.
- Jangan mengklaim selesai hanya karena checker exit 0; ia hanya heuristik.
- Pertahankan key stabil; ubah lewat migrasi, bukan rename sembarangan.

## Kriteria selesai

- Semua string terlihat pengguna memakai key; tidak ada teks hardcoded baru.
- File locale semua bahasa ada dan key wajib terisi; fallback diatur.
- Plural/tanggal/angka diuji di minimal dua locale; RTL diuji bila relevan.
- `i18n_checker.py` tidak melaporkan isu kritis (atau pengecualian dicatat).

## Sumber

- https://i18next.com/react/latest/usetranslation-hook — namespace, keyPrefix, Suspense
- https://next-intl.dev/docs/getting-started/app-router — request config, plugin, provider
- https://localizely.com/i18n-questions/icu-message-format/how-do-i-write-plural-messages-in-icu-message-format/ — plural, CLDR, offset
