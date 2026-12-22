---
name: boring-marketing-meta-ads
description: 'Use when preparing paused Meta ad campaigns safely.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [meta-ads, facebook, instagram, marketing-api, campaigns, pixel]
triggers: [Meta ads preflight, buat campaign PAUSED, ads_management token, meta pixel test events]
dependencies: [node, meta-marketing-api, curl]
metadata:
  hermes:
    category: software-development
    tags: [meta-ads, facebook, instagram, marketing-api, campaigns, pixel]
    related_skills: [boring-marketing-creative, boring-marketing-ads-incrementality-check, boring-marketing-first-screen-check]
---

# Boring marketing meta ads

## When to use

- Menyiapkan campaign/ad set/ad Meta lewat Marketing API dari nol: preflight akun, budget, creative, lalu create **PAUSED**.
- User menyebut `ads_management`, system user token, Pixel/CAPI Test Events, atau minta struktur campaign lengkap sebelum ada yang menyalakan.
- Perlu memverifikasi pelacakan (browser `fbq` + server CAPI) sebelum campaign dibuka.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: review hasil/kill-scale-iterate cell (`boring-marketing-ads-incrementality-check`), produksi aset kreatif (`boring-marketing-creative`), atau audit halaman mendarat (`boring-marketing-first-screen-check`).

## Alur kerja

1. **Preflight (tanpa menulis)** — token, scope, ad account aktif, mata uang, payment method, Page, pixel, status app.
2. **Putuskan struktur** — objective, Special Ad Category (immutable setelah dibuat), budget di minor units, bid strategy.
3. **Siapkan config** — salin `scripts/campaign.example.json` ke `./campaigns/<name>/meta-campaign.json`, isi manual.
4. **Dry-run** — `campaign.mjs --config ...` (tanpa `--apply`) harus lolos tanpa error.
5. **Create PAUSED** — `--apply` membuat campaign/ad set/ads dengan `status: 'PAUSED'`.
6. **Verifikasi creative** — preview per placement, cek potongan gambar, Advantage+ creative enhancements off.
7. **Verifikasi pelacakan** — `fbq.callMethod` adalah fungsi, event konversi `Processed` di Test Events, server path `sent:N`.
8. **Serahkan ke manusia** — catat siapa yang menyalakan dan kapan; agent tidak menyalakan campaign.

### Aturan yang tidak bisa dinegosiasikan

- **Create everything PAUSED.** Turning a campaign on spends money and is a person's decision.
- **Never handle passwords, 2FA codes or payment details,** and never accept terms or billing changes.
- **A never-expiring `ads_management` token can spend money.** Environment only, never in files or CLI args.
- **Budgets go in minor currency units** (3000 is $30.00 in a USD account) and are validated by `preflight.mjs`.
- **A Meta app.** Reuse the business's existing one. A second app means a second review.
- **The system user has a role on the app.** Business Settings > Apps > the app > Add people.
- **The system user has the assets.** System Users > the user > Assign assets: ad account ("Manage campaigns"), Page ("Ads"), pixel.
- **The token.** System Users > Generate token > the app > expiry **Never** > `ads_management` (+ `ads_read`, `business_management` bila perlu).

## Perintah nyata

```bash
# preflight: read-only, tidak menulis apa pun
META_ACCESS_TOKEN=... META_AD_ACCOUNT_ID=act_123 META_PIXEL_ID=... \
  META_PAGE_ID=... META_APP_ID=... \
  node ${CLAUDE_SKILL_DIR}/scripts/preflight.mjs

# siapkan config lalu dry-run (check) dan apply (create PAUSED)
cp ${CLAUDE_SKILL_DIR}/scripts/campaign.example.json ./campaigns/<name>/meta-campaign.json
node ${CLAUDE_SKILL_DIR}/scripts/campaign.mjs --config ./campaigns/<name>/meta-campaign.json
node ${CLAUDE_SKILL_DIR}/scripts/campaign.mjs --config ./campaigns/<name>/meta-campaign.json --apply

# verifikasi pelacakan di browser (butuh halaman yang sudah deploy)
node ${CLAUDE_SKILL_DIR}/scripts/verify-tracking.js
```

```js
// CAMPAIGN
{ objective: 'OUTCOME_LEADS', status: 'PAUSED', special_ad_categories: [],
  buying_type: 'AUCTION', is_adset_budget_sharing_enabled: false }  // required when budget sits on the ad set

// AD SET
{ daily_budget: 3000,                       // CENTS: $30.00
  billing_event: 'IMPRESSIONS',
  bid_strategy: 'LOWEST_COST_WITHOUT_CAP',  // required; a cap throttles a pixel with no history
  optimization_goal: 'OFFSITE_CONVERSIONS',
  promoted_object: { pixel_id, custom_event_type: 'LEAD' },
  targeting: { geo_locations: { custom_locations: [{ latitude: 32.7767, longitude: -96.7970,
    radius: 20, distance_unit: 'mile' }] }, age_min: 18, age_max: 65, genders: [1, 2] } }
```

```bash
# cek token & scope langsung ke Graph API (read-only)
curl -s -G "https://graph.facebook.com/v26.0/me" \
  -d "fields=id,name" -d "access_token=$META_ACCESS_TOKEN" | python3 -m json.tool

# baca insight (conversions ada di array actions, bukan field 'conversions')
curl -s -G "https://graph.facebook.com/v26.0/act_123/insights" \
  -d "fields=spend,actions,attribution_setting" -d "date_preset=last_7d" \
  -d "access_token=$META_ACCESS_TOKEN" | python3 -m json.tool
```

## Prasyarat akun

- **Instagram connected to the ad account.** Advantage+ placements include Instagram, so the Page/IG asset must be assigned.
- **The app is Live, not Development.** Development mode blocks creative creation only.
- **The system user has the assets.** Tanpa ini, error `(#200) Permissions error` atau "object does not exist".
- **Special Ad Category** diputuskan dan di-set saat create; tidak bisa diubah setelahnya.

## Jebakan

- **Budget dikirim dalam dollar, bukan sen** → terjadi over/underspend 100×. Cek `currency` di preflight: USD memakai sen; beberapa mata uang tanpa desimal (mis. JPY) memakai unit utuh.
- **Token sistem user tampak tanpa scope** → `me/permissions` sering kosong untuk system user; preflight menandainya `not reported` dan mengecek lewat pemakaian nyata. Jangan langsung regenerate.
- **`special_ad_categories: []` salah** → untuk kredit, perumahan, ketenagakerjaan, politik/sosial, isi kategorinya; keputusan ini immutable.
- **`bid_strategy` kosong** → API menolak; `LOWEST_COST_WITHOUT_CAP` aman untuk pixel tanpa riwayat, cap akan men-throttle.
- **Creative tidak bisa diedit** → untuk iterasi, hapus dan buat ulang ads; jangan coba PATCH creative.
- **Image 1:1 dipotong di placement tertentu** → konten kritis (wajah, teks, logo) di dalam y 420-1500 pada kanvas 1080×1920; simulasikan crop per placement.
- **"Fbq is not a function"** → snippet pixel termuat dua kali atau `fbq.callMethod` belum tersedia; cek di console, jangan asumsikan dari kode.
- **Event `Processed` tapi server belum** → browser menerima, CAPI tidak; cek respons server `events_received` / `sent:N`.
- **Attributed is not caused** → Meta menghitung yang bisa dicocokkan dalam jendela atribusi; jangan laporkan sebagai sebab absolut.
- **Test lead masih di CRM** → hapus sebelum melapor; kalau tidak, data kotor masuk ke optimasi.
- **Campaign dinyalakan otomatis** → melanggar aturan PAUSED; tidak ada alasan untuk agent menyalakan.

## Verifikasi

Preflight pass: `token identity` ok, `account status` 1, `payment method` attached, Page ada, pixel terakhir menerima event (`pixel last fired`).
- [ ] Special Ad Category decided and set (immutable after creation)
- [ ] Copy checked against the category's content rules; guards pass
- [ ] Creative critical content inside y 420 to 1500; crops simulated
- [ ] Created PAUSED; previews checked per placement; Advantage+ creative enhancements off
- [ ] `fbq.callMethod` is a function on the deployed site
- [ ] Conversion event shows **Processed** in Test Events
- [ ] Server path confirmed `sent:N` through its own response
- [ ] Test leads deleted from the CRM or database
- [ ] A person turned the campaign on, and the log says who and when

Laporan akhir memuat:
- `## META LAUNCH: <campaign>` dan satu baris tanggal + tujuan launch.
- **What exists,** all PAUSED: campaign, ad set dan ads per nama, budget, category.
- **Open items,** berurutan, dengan siapa pemiliknya dan siapa yang menyalakan, kapan.
- **Proof:** previews per placement, status Test Events, respons server path.

## Rujukan

- references/asli.md
- references/browser.md
- references/creative.md
- references/meta-facts.md
- references/publishing.md
- references/setup.md
- references/tracking.md
- scripts/campaign.example.json
- scripts/campaign.mjs
- scripts/preflight.mjs
- scripts/verify-tracking.js

## Sumber

- https://developers.facebook.com/docs/marketing-api/overview/ — struktur campaign/ad set/ad, status `PAUSED`/`ACTIVE`, dan izin `ads_management`.
- https://developers.facebook.com/docs/marketing-api/insights/ — field `actions` dan `attribution_setting`; metrik konversi bukan field terpisah.
- https://developers.facebook.com/docs/marketing-apis/ — versi Graph API, token system user, error umum, dan base path Graph.
- https://www.facebook.com/business/help/298000447747885 — Special Ad Categories dan aturan kontennya (referensi kebijakan Meta).
