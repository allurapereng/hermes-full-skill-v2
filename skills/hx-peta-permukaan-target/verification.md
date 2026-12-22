# Verifikasi (alur gabungan dijalankan utuh ke target nyata)

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Target: `data-bot.my.id`, 2026-12-19.
- Baseline `200 50703B 235458e5be`; kontrol negatif `404 b1e6a9c8f7`.
- Tahap 1 (pasif): certspotter `200` → **7 nama unik**, tanpa satu request ke target.
- Tahap 2: `/openapi.json` `200 110506B 2e79483f83` (beda kontrol = temuan sah) · `/.well-known/x402.json` `200 532039B de608617c3` (temuan sah) · `/api-docs` dan `/graphql` `404 153B` sha **b1e6a9c8f7 = sama dengan kontrol** → ditandai 404 palsu, tidak dilaporkan sebagai ada.
- Tahap 3: `?debug=1` dan `?admin=1` sha `235458e5be` = baseline → diabaikan (server statis).
- Tahap 4: `data-bot.s3.amazonaws.com` `200` `ListBucketResult` (bucket AEDA dan publik) · `data-bot-dev` `404 NoSuchBucket` (nama bebas).
- Kesimpulan terbukti: alur membedakan temuan sah vs 200/404 palsu pada keempat tahap.
