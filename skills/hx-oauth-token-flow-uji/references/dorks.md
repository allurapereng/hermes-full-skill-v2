# Dork — endpoint token & metadata OAuth

Sumber: `dorks/04-otentikasi.md` (lane otentikasi). `$D` = domain program.

| dork | sinyal | sifat | catatan false positive |
|---|---|---|---|
| `inurl:/oauth/token` | endpoint token | aktif | butuh `grant_type` benar; 400 bukan berarti tidak ada |
| `inurl:/.well-known/oauth-authorization-server` | metadata OAuth | aktif | umum di IdP publik, bukan celah |
| `inurl:/.well-known/jwks.json` | kunci publik | aktif | `kty:"oct"` + `k` = rahasia HS256 bocor |
| `inurl:/authorize?response_type` | alur authorize | aktif | redirect ke halaman login |
| `site:$D "client_credentials"` | dokumentasi grant | pasif | sering di dokumen developer |
| `site:$D "invalid_client"` | pesan error token | pasif | konfirmasi endpoint hidup |
| `site:$D inurl:swagger "oauth2"` | skema Swagger | pasif | bocorkan tipe auth yang dipakai |

## Urutan pakai

1. Dork metadata (`oauth-authorization-server`, `jwks.json`) dulu untuk memastikan IdP-nya nyata.
2. Ambil `token_endpoint` dari metadata, jangan tebak path.
3. Baca JWKS: ada `oct`? salin `k`, uji apakah bisa dipakai menandatangani. Baru uji `none`/kunci bocor.

## Jebakan

- JWKS di domain lain (CDN/tenant) sering bukan kunci penerbit — cocokkan `kid` dengan token.
- Metadata 200 tapi `token_endpoint` 404 = konfigurasi setengah jadi, bukan temuan.
