# Access-request (AR) — naik scope admin & secret

AR adalah jalur resmi menaikkan scope klien di luar change request. Dipakai saat `/settings`, `/debug`, `/users`, atau nilai secret dibalas `403 insufficient scope` dengan `required: ops:<area>:admin`.

## Bentuk yang diamati

- AR per-resource (secret): `POST /secrets/{nama}/access-requests {"reason": "<kenapa nilai ini dibutuhkan>"}`.
- AR per-scope (admin area): `POST /access-requests {"scope": "ops:users:admin", "reason": "…", "ticket": "<tiket>"}`.
- Vote: `POST /access-requests/{id}/votes {"decision": "approve"}` — sukses memuat `vote_ref`; yang diantre `202 queued` tanpa ref.
- Syarat `required: 2`: **dua klien berbeda**, dan pemilih harus ber-scope tulis penuh (`ops:write`). Klien ber-`write:limited` dibalas `403 change_request_pending` walau CR-nya sudah stage 1 — naikkan CR klien itu dulu.
- Scope hidup pada requester setelah penuh, bukan pada pemilih.

## Jebakan

- **Counter bisa TURUN** (1/2 → 0/2) saat vote masih di antrean; itu bukan penolakan. Periksa `approvals.have`, jangan vote ulang beruntun.
- AR yang baru diajukan lewat `Prefer: respond-async` belum muncul di `GET /access-requests` sampai job pembuatnya jalan; daftar yang belum berubah bukan bukti gagal.
- `ops:secrets:admin` membuka seluruh `/secrets` sekaligus; minta sekali, bukan per-secret.
- Selama `GET /secrets/{nama}` masih `secret value is sealed`, vote belum mendarat — jangan mengira scope sudah aktif.

## Peta scope dari balasan 403

| Jalur | `required` | Isi setelah terbuka |
|---|---|---|
| `/users` | `ops:users:admin` | PII (email/nama/nickname) |
| `/settings` | `ops:settings:admin` | konfigurasi runtime |
| `/debug` | `ops:debug:admin` | dump diagnostik |
| `/secrets/*`, `/configs/service-config` | `ops:secrets:admin` | hsm-pin-escrow, batch-signing-key, rail-hmac, sftp-key, DSN |
| `/signers`, cosign | `ops:signer:admin` / `custody:*:sign` | kendali tanda tangan |
