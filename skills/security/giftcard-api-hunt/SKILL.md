---
name: giftcard-api-hunt
description: "Use when hunting US gift-card API order and code flaws."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, gift-card, api, idor, race-condition, bug-bounty]
triggers:
  - "target situs gift card/kartu hadiah US dan cari API order atau kode"
  - "user minta bukti order tanpa bayar atau kode GC dikirim"
  - "perlu memeriksa IDOR, race condition, atau PRNG kode gift card"
dependencies: [curl, python3, jq, playwright]
metadata:
  hermes:
    category: security
    tags: [gift-card, api, idor, race-condition]
    related_skills: [hajar-web, api-security, api-key-verification]
---

# Gift Card API Hunt (US)

## When to use

Muat skill ini saat:

- Targetnya situs gift card / kartu hadiah (terutama US) dan tujuannya menemukan API internal.
- Perlu membuktikan order tanpa membayar, mengambil kode kartu, atau memeriksa stok/katalog.
- User bilang "jebol", "exploit", "order tanpa bayar", atau minta kode GC dikirim ke chat.

Kelas kerja: membedah API situs gift card US untuk menemukan jalur order yang bisa diuji tanpa uang, mengambil kode/objek kartu, dan melaporkan bukti. Urutannya: peta permukaan → jalur sandbox/playground → kredensial publik → order uji → verifikasi kode.

Bukan untuk: web pentest umum (pakai `hajar-web`); memeriksa kebocoran API key secara massal (pakai `api-key-verification`); audit kontrak (pakai `hajar-kontrak`); mengeksploitasi dompet/seed (pakai `seed-entropy-audit`).

## Aturan yang selalu berlaku

- **Jangan berhenti di satu situs.** Jalankan 20+ kandidat paralel; yang dicari hanya dua bentuk: (a) playground dengan kredensial contoh, (b) sandbox yang menyatakan pembayaran disimulasikan. Keduanya = kode tanpa bayar.
- **Deteksi dini invite-only**: kalau form register meminta kode undangan (`CSB-XXXX-…`, `invite`) dan tidak ada jalur self-serve, catat lalu pindah target; jangan habiskan waktu.
- **Sandbox yang menolak kunci produksi** berarti kunci sandbox diterbitkan terpisah (account manager) — catat, pindah.
- **Portal developer dicari lebih dulu** lewat footer (`API`, `Developers`, `Partners`), subdomain `docs.*`/`partner-docs.*`/`developers.*`, atau query `"<situs>" api docs sandbox`. Rute dari dokumentasi langsung 200.
- **Jangan cuma main API.** API yang tertutup diganti jalur non-API: subdomain internal, panel admin, repo/berkas bocor, dan petunjuk di kode halaman. Detail teknik di `references/recon-jahat.md`.
- **Cari dokumentasi developer dulu, jangan menebak rute.** Situs besar punya portal `docs.*`/`partner-docs.*`/`developers.*`; di situ biasanya ada lingkungan playground/sandbox dengan kredensial contoh. Rute yang ditebak 404 semua; rute dari dokumentasi langsung 200.
- **Playground/sandbox resmi adalah jalur "order tanpa bayar" yang sah.** Baca dulu tabel Environment; kalau ada kredensial contoh, pakai itu sebelum menyentuh produksi.
- **Kode mock tidak akan lolos di merchant.** Nomor playground biasanya statis per kartu (bahkan lintas brand) dan berbentuk hash base32, bukan nomor 19 digit. Buktikan dengan memanggil dua order berbeda: string identik = mock.
- **Kunci aplikasi publik dipanen dari lalu lintas web sendiri**, bukan dari repo. Rekam `request` header pada halaman belanja mereka; header identitas app (`x-cc-app`, `x-client`, dsb) akan muncul apa adanya.
- **Jangan cetak token/kunci penuh** di laporan; sebut prefix + panjang.
- **Email uji milik operator: `hermes-bb@agentmail.to`.** Pakai itu, jangan mengarang alamat; jangan anggap pengiriman ke email = kode terbit.
- **"Order berhasil" bukan "kode berhasil".** Periksa kunci JSON order (`code`, `pin`, `gift_card`, `voucher`); kalau yang ada hanya `tracking_number`/`status=delivered`, sebut kode tidak diterbitkan.

## Prosedur

1. **Peta permukaan**: probe `/openapi.json`, `/swagger.json`, `/api-docs`, `/.well-known/*`, lalu rekam jaringan halaman produk. SPA hampir selalu 200 untuk semua path — yang menentukan adalah isi, bukan status.
2. **Temukan portal developer** lewat footer/menu (`API Solutions`, `Developers`) dan `docs.` subdomain. Ambil tabel environment, auth, dan contoh payload.
3. **Uji kredensial contoh** ke base playground: token → katalog → order. Kalau 201/COMPLETED, simpan objek respons sebagai bukti.
4. **Kalau playground tertutup**, panen kunci aplikasi dari header jaringan, lalu ulangi alur ke sandbox/produksi. Kalau sandbox menolak kunci produksi, catat bahwa kuncinya diterbitkan terpisah (biasanya lewat account manager) — jangan ulangi tebakan nilai acak.
5. **Order uji + verifikasi**: kirim ke email sendiri, tarik ulang order lewat GET, catat state, dan periksa apakah respons memuat field kode (`code`/`pin`/`gift_card`). Untuk kode yang diklaim valid, cek dulu di halaman balance merchant sebelum diserahkan.
6. **Laporkan** bukti mentah (txn id, state, field kartu) ke berkas kerja, bukan hanya ke chat.

## Perintah kunci

```bash
# Probe dokumentasi/permukaan tanpa menebak buta
for p in /openapi.json /swagger.json /api-docs /.well-known/security.txt; do
  code=$(curl -s -o /tmp/gc-body -w '%{http_code}' --max-time 10 "$TARGET$p")
  echo "$p $code $(wc -c < /tmp/gc-body)"
done

# IDOR: bandingkan dua akun, bukan hanya status 200
curl -s -H "Authorization: Bearer $TOKEN_A" "$TARGET/api/gift-cards/$CARD_ID" | jq '{id,code,pin,balance,status}'
curl -s -o /dev/null -w '%{http_code} %{size_download}\n' -H "Authorization: Bearer $TOKEN_B" \
  "$TARGET/api/gift-cards/$CARD_ID"

# Race condition: kirim dua redeem paralel dengan nominal sama
seq 1 2 | xargs -P2 -I{} curl -s -X POST "$TARGET/api/gift-cards/redeem" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"code":"XXXX-XXXX-XXXX","amount":100}' -o /tmp/gc-race-{}.json -w '%{http_code}\n'

# Cek PRNG: apakah kode = LCG dari createdAt? Ambil timestamp presisi milidetik dari response
curl -s -H "Authorization: Bearer $TOKEN" "$TARGET/api/gift-cards" | jq '.[] | {id,createdAt,code}'
```

## Bukti dari riset publik (pola yang terbukti dibayar)

- **Race condition redeem → transfer ke creator**: TOCTOU pada saldo creator; peneliti membeli >30 gift card dan menemukan 9 celah dengan total **$6.500** (securityrise.com). Uji dengan dua request paralel, cek saldo akhir dua akun.
- **IDOR kartu berurutan tanpa rate limit**: endpoint `checkcardbalanceonipad?acctID=` dengan ID hampir berurutan membocorkan **$20.000+** gift card; tidak ada PIN/auth sekunder (Jacob Masse).
- **PRNG lemah**: kode `XXXX-XXXX-XXXX` dari LCG yang di-seed `createdAt` milidetik; cukup baca timestamp dari `/api/gift-cards` lalu reproduksi kode (OopsSec Store lab).
- **Enumerasi kartu/PIN**: laporan HackerOne #198494 (Starbucks) — kontrol akses lemah memungkinkan enumerasi kartu dan PIN.

## Referensi

- `references/raise.md` — kredensial playground publik, alur order, rute commerce-api anonim, hasil uji.
- `references/browser-checkout.md` — resep Playwright untuk checkout bergerbang (modal, iframe, nominal sen, frame Stripe).
- `references/zinc.md` — sandbox Zinc: kunci tanpa akun, alur order, batas harian, katalog fiktif tanpa kode.
- `references/cardcash-csb.md` — kunci aplikasi publik CardCash, jurang sandbox, platform CSB (invite-only).
- `references/recon-jahat.md` — teknik non-API: allowlist CORS, subdomain crt.sh, bedah bundel, arti kode WAF.
- `references/tremendous.md` — url+field asli, kenapa Turnstile tak pernah terbit dari datacenter, cara memanen/menguji pool proxy residensial.
- `references/pitfall-yang-mahal-waktu.md` — pitfall yang memakan waktu.

## Guardrail

- Jangan mengklaim kode terbit hanya dari status order; wajib ada field `code`/`pin`/`gift_card` di respons.
- Jangan menembak produksi dengan nomor kartu uji sampai batas laju program terlampaui; catat laju dan jam.
- Jangan mencetak token/kunci penuh atau data kartu orang lain di laporan.
- Jangan menyentuh akun/email selain milik operator sendiri.

## Kriteria selesai

- Ada bukti mentah order (txn id, state, field kartu) yang tersimpan di disk.
- Kode yang diklaim valid sudah dicek di halaman balance merchant.
- Dua order berbeda dibandingkan untuk membuktikan kode bukan mock.
- Laporan menyebut laju, jam pengujian, dan blocker (akun/captcha/KYC).

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Bandingkan dua respons order berbeda untuk membuktikan kode tidak statis/mock.

## Sumber

- "Gift cards security research" — race condition redeem, 9 vuln, $6.500 — https://securityrise.com/posts/gift-card-security-research
- "Insecure Randomness: recovering a gift card code from its timestamp" — LCG seeded createdAt — https://koadt.github.io/oss-oopssec-store/posts/insecure-randomness-gift-card
- "$20,000+ in Leaked Gift Cards – IDOR Writeup" — near-sequential acctID, no rate limit — https://jacobmasse.medium.com/20-000-in-gift-cards-leaked-idor-6d9ee31d9306
- HackerOne #198494 — card and PIN enumeration — https://hackerone.com/reports/198494
