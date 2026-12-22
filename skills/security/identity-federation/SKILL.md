---
name: identity-federation
description: "Use when testing SAML, OIDC and OAuth SSO flows."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, saml, oauth, oidc, sso, jwt]
triggers:
  - "uji sso saml / oidc"
  - "audit oauth redirect_uri pkce"
  - "assertion signature wrapping"
dependencies: [curl, jq, python3, xmllint]
metadata:
  hermes:
    category: security
    tags: [sso, saml, oauth2, oidc, identity]
    related_skills: [api-security, windows-ad, cloud-k8s]
---

# Identity Federation (SAML / OIDC / OAuth)

Menilai alur SSO: dari IdP ke SP, bagaimana assertion/token dibuat, ditandatangani, dan dibaca.
Temuan yang dicari: validasi tanda tangan yang bisa dilewati, penanganan XML setelah validasi,
redirect_uri/state/PKCE yang lemah, dan kebingungan issuer multi-tenant.

## When to use

- Aplikasi klien memakai SSO (SAML 2.0 atau OpenID Connect) dan scope mencakup pengujian login.
- Ada endpoint `/acs`, `/callback`, `/.well-known/openid-configuration` dalam daftar target.
- Perlu memeriksa alur OAuth: authorization code, refresh, logout, account linking.
- Bukan untuk: pengujian JWT API murni tanpa alur SSO (pakai `api-security`; skill ini fokus pada
  transaksi federasi); menebak password akun nyata; serangan phishing ke pengguna.

## Pagar & batas

- Gunakan **akun uji** yang disediakan. Jangan menguncit atau brute-force akun korban.
- Jangan mengekstrak atau menyimpan assertion/token milik pengguna nyata; bila bukti diperlukan,
  redaksi nama/email dan simpan hanya klaim yang relevan.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Laporkan dampak dalam kerangka: siapa bisa login sebagai siapa, dengan asumsi apa.

## Langkah kerja

1. **Petakan alur.** Tentukan SP-initiated atau IdP-initiated. Catat: `AuthnRequest`, `SAMLResponse` /
   `code`, endpoint ACS/callback, cookie sesi, dan apakah POST binding (base64) atau redirect.
2. **Kumpulkan metadata.** `curl -s https://idp/.well-known/openid-configuration | jq` untuk `issuer`,
   `authorization_endpoint`, `token_endpoint`, `jwks_uri`, `acr_values_supported`. Untuk SAML: metadata
   SP/IdP (`EntityDescriptor`, `AssertionConsumerService`, `X509Certificate`).
3. **Uji permukaan SAML.**
   - Dekode `SAMLResponse`: `echo "$SAMLResponse" | base64 -d | xmllint --format -`.
   - Periksa apakah tanda tangan menutup seluruh assertion dan apakah SP memakai elemen yang sama
     setelah verifikasi. Signature wrapping (XSW) memindahkan elemen bertanda tangan sementara SP
     membaca assertion lain — uji dengan SAML Raider, satu perubahan per percobaan.
   - Cek penanganan algoritma (sha1, none), duplikat `ID`, dan `RelayState` sebagai vektor redirect.
4. **Uji permukaan OIDC/OAuth.**
   - `redirect_uri`: harus exact match. Coba variasi path, query tambahan, subdomain, dan URI
     terdaftar yang bisa di-redirect.
   - `response_type=token`/implicit ditolak? RFC 9700 mendeprekasi mode implicit; cek apakah masih diterima.
   - `state` harus diikat ke sesi; `nonce` harus ada dan divalidasi. Untuk public client, PKCE wajib;
     cek `code_challenge_method=S256` dan apakah `code_verifier` benar-benar diperiksa.
   - Token: validasi `iss`, `aud`, `exp`, `nbf`, `azp`, dan `nonce`. Cek `alg` (none, HS256 dengan
     kunci publik RS256), `jku`/`kid` injection.
   - Multi-tenant: issuer A bisa menukar token ke SP milik issuer B? Cek `iss` yang diterima.
5. **Sesi & logout.** Uji apakah logout mencabut refresh token/sesi di SP; apakah ada session fixation
   sebelum/sesudah login; apakah account linking berbasis email tanpa verifikasi.
6. **Dokumentasikan** setiap percobaan: request mentah (redaksi), response, perubahan, hasil
   (berhasil/gagal), dan dampak.

## Contoh

```bash
# OIDC discovery: endpoint dan kemampuan
curl -s https://idp.example.com/.well-known/openid-configuration \
  | jq '{issuer, authorization_endpoint, token_endpoint, jwks_uri, code_challenge_methods_supported}'

# Dekode SAMLResponse (POST binding) menjadi XML yang bisa dibaca
printf '%s' "$SAMLResponse" | base64 -d | xmllint --format - > /tmp/saml.xml
grep -E "Assertion|Signature|NameID|Audience" /tmp/saml.xml

# Cek apakah token membawa aud/iss/nonce yang diharapkan
python3 - <<'PY'
import base64, json, sys
t = sys.argv[1].split(".")[1]
print(json.dumps(json.loads(base64.urlsafe_b64decode(t + "==")), indent=1))
PY
```

## Edge case

- **IdP-initiated SSO:** sering tanpa `AuthnRequest`/nonce; `RelayState` bisa jadi open redirect.
  Jangan langsung menyimpulkan "tidak ada nonce" sebagai celah tanpa melihat apakah SP memvalidasinya.
- **Clock skew / exp:** verifikasi dengan jam yang benar; token kedaluwarsa sesaat bukan temuan.
- **Rotasi kunci & metadata:** `kid` tidak dikenal mungkin kunci baru, bukan serangan. Ambil JWKS terbaru.
- **Assertion terenkripsi:** tidak bisa dibaca dari klien; fokus ke validasi signature dan replay.
- **Account linking via email:** domain yang bisa diambil alih (subdomain takeover/takeover email)
  bisa menjadi jalur ATO — periksa verifikasi kepemilikan email.
- **Keycloak/ADFS/Okta quirks:** dukungan PKCE dan perilaku `redirect_uri` berbeda per versi; catat versi.

## Kriteria selesai

- [ ] Alur SSO lengkap (request → IdP → response → SP → sesi → logout) dipetakan dengan bukti.
- [ ] Setiap temuan punya request/response tereproduksi dan dampak yang dijelaskan.
- [ ] Pengujian signature/claim tidak merusak sesi pengguna lain; hanya akun uji.
- [ ] Rekomendasi: validasi signature atas seluruh assertion, exact redirect_uri, PKCE S256, state/nonce,
       validasi iss/aud, rotasi dan perlindungan refresh token.
- [ ] Data pribadi dari assertion/token diredaksi.

## Sumber

- OWASP WSTG — SAML Authentication (WSTG-ATHN-11):
  https://wstg.owasp.org/latest/08-Authentication/11-SAML_Authentication/ (dibuka 2026-12-21) —
  SP-initiated vs IdP-initiated, POST binding, kegagalan validasi signature dan pembacaan XML.
- RFC 9700 — Best Current Practice for OAuth 2.0 Security: https://www.rfc-editor.org/info/rfc9700/
  (dibuka 2026-12-21) — PKCE, redirect_uri, deprekasi mode tidak aman, token sender-constrained.
- OWASP OAuth2 Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html
  (dicari 2026-12-21).
- IBM — XML Signature Wrapping: https://www.ibm.com/think/topics/xml-signature-wrapping
  (dicari 2026-12-21).
- Checklist internal: `references/sso-flow-checklist.md`.
