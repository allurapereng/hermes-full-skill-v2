# Lab lokal (Keycloak 26.6.2)

Semua bukti di `verification.md` diambil dari lab ini, bukan target vendor.

| Item | Nilai |
|---|---|
| Container | `kc-lab` (host network), dihapus setelah bukti |
| Image | `quay.io/keycloak/keycloak:26.6.2` (rentan, rilis 2026) |
| Port | https 8889, http internal 8891 (hindari 8080 host) |
| TLS | self-signed `cert.pem`/`key.pem` di `~/.hermes/labs/kc-ato`, mode 644 |
| Data | `~/.hermes/labs/kc-ato/data`, pemilik uid 1000 |
| Admin | `admin` / `LabAdmin!2026` (hanya lab) |
| Realm | `lab` — reset aktif, `verifyEmail=true`, SMTP ke `127.0.0.1:2525` |
| Korban | `victim` / `OldPass!123`, `emailVerified=false` |
| Client alur | `account-console` (publik, PKCE S256, redirect `/realms/lab/account/`) |
| Client uji | `lab-cli` (publik + direct access grant, untuk cek token) |
| SMTP | sink python di `127.0.0.1:2525`; email dikirim tapi tidak pernah dibaca |

Kenapa `emailVerified` dan `verifyEmail` penting: dengan `verifyEmail=false` langkah username
langsung menutup flow dan re-entry menampilkan form login, bukan selector.

Kenapa https: cookie sesi Keycloak ber-flag `Secure`; lewat http semua langkah 400.

Teardown:

```bash
docker rm -f kc-lab
rm -rf ~/.hermes/labs/kc-ato/data
```
