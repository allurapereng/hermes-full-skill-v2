---
name: feature-flags
description: "Release features safely behind runtime flags."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [feature-flags, launchdarkly, unleash, openfeature, rollout]
triggers:
  - merilis fitur di belakang flag atau melakukan progressive rollout
  - memasang SDK LaunchDarkly, Unleash, OpenFeature, atau flag berbasis database
  - mendesain targeting rule, kill switch, atau membersihkan flag debt
dependencies:
  - Akses ke akun/Layanan flag (LaunchDarkly/Unleash) atau tabel flag sendiri
  - SDK aplikasi untuk bahasa target
  - Aplikasi bisa membaca konfigurasi flag saat runtime
metadata:
  hermes:
    category: software-development
    tags: [feature-flags, launchdarkly, unleash, openfeature]
    related_skills: [ci-cd-and-automation]
---

# Feature flags — rollout bertahap, targeting, dan kill switch

Flag adalah **kontrol runtime**, bukan pengganti branch. Rancang tipe flag
(release, experiment, ops/kill-switch, permission), tentukan pemilik dan tanggal
kadaluarsa, lalu uji kedua variasi sebelum rollout.

## When to use

- Merilis fitur bertahap (1% → 10% → 50% → 100%) tanpa redeploy atau sedang menyiapkan rollback instan.
- Memasang/mengonfigurasi SDK LaunchDarkly, Unleash, OpenFeature, atau flag custom berbasis DB.
- Merancang targeting rule (beta users, plan, perusahaan, persentase) atau audit flag basi.
- Memisahkan deploy dari release, atau menguji kedua cabang kode di CI.

**Bukan untuk:** ganti konfigurasi statis yang tidak berubah per-user (pakai env/config);
mengelola branch merge/PR (pakai git workflow); A/B test statistik penuh tanpa sistem
eksperimen; menyimpan secret di flag value.

## Alur kerja

1. **Tentukan tipe & pemilik.** Release (sementara, ada tanggal bersih-bersih), experiment (perlu metrik), ops/kill-switch (permanen, default aman), permission (berbasis plan/role).
2. **Pilih backend.** LaunchDarkly (SaaS, SDK matang), Unleash (self-host, Postgres), OpenFeature (abstraksi vendor-neutral di atas provider), atau custom DB (tabel `feature_flags` + cache).
3. **Definisikan flag**: key unik `kebab-case`, deskripsi, owner, default/fallthrough, variasi.
4. **Pasang SDK di server** untuk evaluasi sensitif; client-side ID hanya untuk flag non-rahasia.
5. **Terapkan targeting**: individual targets → rule (email endsWith, plan in) → persentase → fallthrough.
6. **Rollout bertahap** sambil memantau error/latensi; siapkan kill switch (`on: false` atau ubah default).
7. **Bersihkan**: setelah 100% stabil, hapus cabang lama dan arsipkan flag.

## Contoh SDK

```javascript
// Node.js — LaunchDarkly
const LaunchDarkly = require('launchdarkly-node-server-sdk');

const client = LaunchDarkly.init(process.env.LAUNCHDARKLY_SDK_KEY);
await client.waitForInitialization();

const user = {
  key: 'user-123',
  email: 'user@example.com',
  custom: { plan: 'premium', company: 'acme' }
};

const showNewFeature = await client.variation('new-checkout', user, false);
if (showNewFeature) {
  // kode baru
} else {
  // kode lama
}
```

```javascript
// React — LaunchDarkly
import { withLDProvider, useFlags, useLDClient } from 'launchdarkly-react-client-sdk';

export default withLDProvider({
  clientSideID: 'your-client-side-id',
  user: { key: 'user-123', email: 'user@example.com' }
})(App);

function FeatureComponent() {
  const { newCheckout } = useFlags();
  const ldClient = useLDClient();
  const handleClick = () => ldClient?.track('checkout-started');
  return newCheckout
    ? <NewCheckout onClick={handleClick} />
    : <OldCheckout onClick={handleClick} />;
}
```

```yaml
# Bentuk targeting rule
flag: new-checkout
targeting:
  targets:
    - variation: true
      values: ['user-123', 'user-456']
  rules:
    - variation: true
      clauses:
        - attribute: plan
          op: in
          values: ['premium', 'enterprise']
    - variation: true
      rollout:
        variations:
          - variation: true
            weight: 20000   # 20%
          - variation: false
            weight: 80000   # 80%
  fallthrough:
    variation: false
```

```javascript
// Custom DB-backed flag (sketsa minimal)
async function isEnabled(key, userId) {
  const flag = await db.flags.findByKey(key);          // { enabled, rollout, allowlist }
  if (!flag || !flag.enabled) return false;
  if (flag.allowlist?.includes(userId)) return true;
  // hash stabil: persentase harus konsisten per user
  const bucket = stableHash(`${key}:${userId}`) % 100;
  return bucket < flag.rollout;
}
```

## Perintah nyata

```bash
# LaunchDarkly: buat flag boolean (off secara default)
curl -X POST "https://app.launchdarkly.com/api/v2/flags/${LD_PROJECT}/${FLAG_KEY}" \
  -H "Authorization: ${LD_API_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"name":"New checkout","key":"new-checkout","description":"Release 2026-Q1",
       "on":false,
       "variations":[{"value":true},{"value":false}],
       "defaults":{"onVariation":0,"offVariation":1}}'

# LaunchDarkly: matikan flag (kill switch)
curl -X PATCH "https://app.launchdarkly.com/api/v2/flags/${LD_PROJECT}/${FLAG_KEY}" \
  -H "Authorization: ${LD_API_TOKEN}" -H "Content-Type: application/json" \
  -d '[{"op":"replace","path":"/on","value":false}]'
```

```bash
# Unleash (self-host): buat toggle lalu aktifkan di environment dev
curl -X POST "${UNLEASH_URL}/api/admin/projects/default/features" \
  -H "Authorization: ${UNLEASH_API_TOKEN}" -H "Content-Type: application/json" \
  -d '{"name":"new-checkout","type":"release","impressionData":true}'

curl -X POST "${UNLEASH_URL}/api/admin/projects/default/features/new-checkout/environments/dev/toggle/on" \
  -H "Authorization: ${UNLEASH_API_TOKEN}"

# Cek status flag
curl -s "${UNLEASH_URL}/api/admin/projects/default/features/new-checkout" \
  -H "Authorization: ${UNLEASH_API_TOKEN}" | jq '.environments[] | {name, enabled}'
```

```bash
# Flags asli di LaunchDarkly CLI/API
curl -s "https://app.launchdarkly.com/api/v2/flags/${LD_PROJECT}" \
  -H "Authorization: ${LD_API_TOKEN}" | jq '.items[] | {key, on}'
```

## Komponen custom (bila tanpa vendor)

- Tabel `feature_flags(key, enabled, rollout, allowlist, owner, expires_at, last_evaluated)`.
- Cache lokal (TTL pendek) + invalidasi lewat pub/sub; evaluasi tidak boleh memanggil DB per request.
- Default **fail-closed** (false) saat backend tak terjangkau untuk fitur berisiko.
- Log saat flag dievaluasi bila perlu audit; jangan log seluruh data user.

## Jebakan

- **Rollout tanpa hash stabil** → user yang sama melihat variasi berbeda tiap request; pakai key+flag sebagai input hash.
- **Bobot rollout tidak berjumlah 100** atau `onVariation`/`offVariation` di luar indeks variasi.
- **Kill switch tidak benar-benar mematikan**: default/fallthrough harus aman dan SDK harus punya nilai fallback.
- **Cache basi** setelah flag diubah; durasi cache dan mekanisme propagasi harus diketahui.
- **Jangan pernah men-deploy ke produksi tanpa persetujuan eksplisit**; dokumen ini tidak membawa skrip/template upstream apa pun.
- **Flag debt**: flag sementara yang hidup > 30 hari harus ditinjau lalu dihapus; deteksi lewat `last_evaluated`.
- **Client-side SDK membocorkan aturan/segmen**: hanya untuk flag non-rahasia; evaluasi otorisasi di server.
- **Flag sebagai guard keamanan** bukan kontrol akses — server tetap harus memvalidasi otorisasi.
- **Menguji hanya jalur true**: CI harus menjalankan kedua variasi; skenario false harus tetap teruji.

## Verifikasi

- Uji dengan dua user palsu (allowlist vs non-allowlist) dan pastikan variasi berbeda; uji `false` berulang stabil untuk user yang sama.
- Perubahan flag di API terlihat oleh SDK dalam TTL cache; catat waktu propagasi.
- Kill switch diuji nyata: matikan flag → perilaku lama kembali tanpa redeploy.
- Jalankan test suite dengan flag on dan off sebelum rollout 100%.

## Sumber

- https://launchdarkly.com/docs/home/flags
- https://docs.getunleash.io/reference/feature-toggles
- https://openfeature.dev/docs/reference/intro
- https://docs.getunleash.io/

## Referensi lokal

- `references/asli.md`, `references/details.md` — mode flag, SDK setup, monitoring, stale flag detection, common issues
