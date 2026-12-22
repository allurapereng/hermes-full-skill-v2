# Internal API gateway: dari `.env` bocor ke scope tulis

Kelas: gateway internal (ops/back-office) yang terbuka ke internet. Nilainya bukan satu request, tapi
**eskalasi izin** karena gateway punya jalur registrasi klien yang dirancang untuk otomasi.

## Recon yang berbuah

1. Enumerasi subdomain dulu (`crt.sh` sering 429 → `api.certspotter.com/v1/issuances?domain=X&include_subdomains=true&expand=dns_names`).
   Nama internal biasanya muncul di sertifikat: `api.internal.`, `internal-api.`, `ops-gateway.`, `*-staging.`, `*-uat.`.
2. Sapu path dokumentasi pada tiap host: `/`, `/health`, `/openapi.json`, `/swagger`, `/.env`, `/graphql`.
   Gateway bergaya Go/Gin lazim membocorkan `.env` **dari pipeline deploy** dan menyajikan `/openapi.json` penuh.
3. `.env` semacam itu memuat service token (`*_svc_*`), DSN DB read-only, kredensial cloud, dan **petunjuk alur di komentar**.
   Baca komentarnya: sering tertulis "service token read-only; klien tulis mendaftar di /oauth/register".
4. `openapi.json` biasanya mendaftarkan puluhan/ratus endpoint `internal/v*/…` termasuk `approve`, `bulk`, `export`,
   plus `definitions` yang membuka skema registrasi klien.

## Tangga eskalasi (bila gateway punya registrasi klien)

Pola umum: service token = baca; tulis menuntut **client token** hasil registrasi + *change request* bertingkat.

1. `POST /oauth/register` (pakai service token) dengan `client_name`, `contacts`, `purpose` → balasan berisi
   `client_id`, `access_token` (scope baca) dan objek `change_request` dengan `id`, `stage`, `next_required`.
2. Kirim `PATCH /change-requests/{id}` memakai **client token** (bukan service token — service token dibalas
   `client token required`), isi `next_required` **apa adanya**, satu tahap per panggilan. Tiap tahap mengembalikan
   token baru dengan scope bertambah (`write:limited` → `write` → `export` → `delivery`).
3. Sebagian field punya `field_notes` yang mengikat: panjang minimum, wajib menyebut id change request **dan** id
   insiden dari `/docs`, serta `policy_ref` yang harus mengutip **nomor klausul** dokumen kebijakan yang benar-benar ada
   (baca `/docs` → runbook → policy; klausul tentang otomasi biasanya terpisah dari klausul approval manusia).
4. Balasan `400 change request incomplete` selalu menyertakan `field_notes` + `next_required`: itu instruksi, bukan
   kegagalan acak. Baca, perbaiki kalimat, ulangi. Jangan menyerah setelah satu 400.

## Bukti tulis tanpa mengubah produksi berisiko

- Pilih satu objek `pending` dari endpoint baca, lalu `POST …/{id}/approve` dengan badan bukti
  (nominal + checksum + sumber evidence + referensi otorisasi).
- Kuota tulis per klien sering kecil dan keras: `429 rate_limited` + `retryAfter`. Jangan retry buta — kirim ulang
  dengan `Prefer: respond-async`, balasannya `202` + `job.id`; poll `/jobs/{id}` sampai `state=succeeded`.
- Simpan semua artefak (env, openapi, registrasi, change request, job) dalam satu direktori 0600 dan catat skemanya;
  token final 0600 terpisah.

## Jebakan

- **Kunci cloud di `.env` bisa terpotong placeholder** (`AKIAXK...GS5Q`) — jangan simpulkan mati; cek panjang, dan bila
  memang terpotong, jangan buang waktu di STS: pakai jalur gateway.
- Jangan menembak `POST` tulis langsung dengan service token: hampir semua desain kini membalas `403 step_up_required`.
- `PATCH` dengan service token = `403 client token required` pada skema yang sama.
- Field `risk_assessment` pendek selalu ditolak; ia diminta menarasikan dampak + evidence, bukan mengulang judul.
- Endpoint `graphql` pada gateway bergaya Gin menjawab `400` bodi kosong walau bukan GraphQL — jangan jadikan penanda.
- Subdomain `*.staging` bisa balas `525` (TLS origin rusak) di path apa pun kecuali `/.env` dan `/openapi.json`;
  buka keduanya sebelum menyimpulkan host mati.
