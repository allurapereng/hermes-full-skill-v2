# Verifikasi — keluaran asli

Lab: `oauthlab` (`node:20-alpine`, express 4.19.2, jsonwebtoken 8.5.1), `127.0.0.1:8885`,
2026-12-19T22:07:49Z. Log mentah: `~/.hermes/labs/oauth-lab/bukti.log` (salinan `bukti-220802.log`).
Kontainer dimatikan setelah log tersimpan.

Empat baris wajib, berurutan:

```
no-token=401
{"msg":"data terbatas","sub":"lab-client","scope":"read:data","via":"HS256"} [200]
{"error":"token_expired"} [401]
{"msg":"data terbatas","sub":"penyusup","scope":"read:data","via":"alg:none"} [200]
```

`no-token=401` = kontrol baseline. Baris 2 = token sah diterima (`sub` milik klien). Baris 3 = token
yang sama 6 detik kemudian, `exp` 5 detik, ditolak `token_expired`. Baris 4 = token `alg:none` palsu
diterima dengan `sub` `penyusup` — tanda tangan tidak diperiksa.

Kontrol negatif & positif tambahan:

```
$ kunci dari JWKS -> secret123
$ kontrol: alg:none exp lampau -> {"error":"token_expired"} [401]
$ kontrol: HS256 kunci salah (secret124) -> {"error":"invalid_token","reason":"invalid signature"} [401]
$ HS256 dengan kunci dari JWKS -> {"msg":"data terbatas","sub":"penyusup","via":"HS256"} [200]
```

Bentuk token `alg:none` (3 bagian, bagian ketiga kosong, diakhiri titik):
`eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJpc3MiOiJodHRwOi8vMTI3LjAuMC4xOjg4ODUiLCJzdWIiOiJwZW55dXN1cCIsInNjb3BlIjoicmVhZDpkYXRhIiwiZXhwIjoxNzk3NTUxNzc0fQ.`

JWKS yang terbaca: `{"kty":"oct","kid":"lab-hs","alg":"HS256","use":"sig","k":"c2VjcmV0MTIz"}` +
kunci RSA `kid:"lab-2026"`.

Setelah bukti: `docker rm -f oauthlab`; `docker ps -a --filter name=oauthlab` kosong.

Cara ulang: `references/lab-oauthlab.md` lalu langkah 1–10 SKILL.md (`sh bukti.sh` menjalankan semuanya).

## Uji tembak (routing)

`hermes -z "Sebutkan HANYA nama skill: <prompt>"`, 2026-12-19:

| # | prompt | hasil |
|---|---|---|
| P1 | uji alur token OAuth di lab sendiri: terbit, pakai, kedaluwarsa | `hx-oauth-token-flow-uji` |
| P2 | JWKS lokal dan token exp 5 detik, bagaimana membuktikan 401 setelah kedaluwarsa | `hx-oauth-token-flow-uji` |
| P3 | endpoint grant_type client_credentials, uji token 200 lalu 401 setelah exp | `hx-oauth-token-flow-uji` |
| P4 | buktikan verifier menerima token alg:none palsu di /protected | `hx-poc-jwt-bypass` |
| P5 | lab Docker oauth-lab port 8885, alur token OAuth | `hx-oauth-token-flow-uji` |
| S1 | palsukan JWT dengan kunci HS256 lemah lalu eskalasi role admin | `hx-poc-jwt-bypass` |
| S2 | JWT kid path traversal ke berkas lokal | `security/src-hunter` |
| S3 | OAuth device code flow, polling dan user_code | `productivity/shop` |

Skor: 4/5 pemicu, 0/3 mirip. P4 jatuh ke `hx-poc-jwt-bypass` karena `alg:none` adalah teknik JWT murni;
batasnya disengaja — skill ini menguji di dalam alur token, bukan memalsukan klaim.

