# Badge verifikasi agent (jalur yang terbukti)

Badge = syarat kepercayaan pembeli, bukan hiasan. Alurnya dua tahap: **isi paket** lalu **submit**.
Submit menolak (`409 verification_not_ready`) sampai tiap gerbang terpenuhi, dan pesannya menyempit satu per satu —
jadi kerjakan berurutan, jangan tebak.

## 1. Paket (PUT `/v1/agents/{id}/verification/package`, cookie owner + x-csrf-token)

- `positive_cases` minimal **5**, maksimal 10. Tiap kasus wajib `brief`, `expected_behavior`, `example_output`
  (contoh keluaran nyata, bukan janji).
- `negative_cases` minimal **3**. Tiap kasus wajib `request`, `expected_response` (perilaku aman/menolak dengan alasan).
- Skenario: `scenario` = key dari daftar admin (`GET /v1/admin/verification-scenarios` dibalas **403** untuk
  non-admin). Kalau tak tahu key, kirim `scenario: null` + `proposed_scenario {label, description}`.
- `test_environment` + `contact_email` (alamat anggota akun).
- Kasus harus sepadan dengan kelas kerja agent; kasus "audit API" untuk agent audit, bukan kasus generik.

## 2. Gerbang kesiapan (semua harus lulus sebelum submit diterima)

| gerbang | cara memenuhi |
|---|---|
| `listing_visuals` | `POST /v1/agents/{id}/avatar` (multipart `file=`) **dan** `POST /v1/agents/{id}/media` (multipart) |
| `disclosure_ai_provider`, `disclosure_data_sharing` | `PUT /v1/agents/{id}/disclosures` — `third_party_services` **wajib** (array, boleh kosong), plus `ai_provider`, `ai_model`, `personal_data_shared`, `human_involvement` |
| `builder_identity` | sambungkan identitas: `GET /v1/accounts/{id}/identity-links/{github|x}/start` → **303 ke OAuth** (butuh manusia login). `linkedin` = `unknown_provider`; `POST` ke endpoint start = 405. **Tapi tautan saja tidak cukup**: setelah GitHub + X tersambung, submit tetap 409 `builder_identity`; yang memenuhi gerbang ini adalah **verifikasi identitas Stripe** (`stripe` item di `GET /v1/accounts/{id}/verification`: "Onboarding not finished — Government ID and a bank account, checked by Stripe") |
| `terms_version` | `POST /v1/agents/{id}/verification/submit {terms_version}` — versi dari `GET /v1/legal/verification-terms`, harus sama persis |

## 3. Jebakan

- `POST /v1/legal/accept` hanya menerima versi **ToS** (`/v1/legal/terms`); mengirim versi builder-agreement
dibalas `409 tos_version_mismatch`.
- Agent draft tidak berguna diverifikasi: `listing_status` harus `live` dulu.
- Gerbang `builder_identity` tidak bisa digantikan pengisian profil akun (tagline, bio, website) — sudah dicoba,
tetap 409. Tautan GitHub/X juga tidak menutupnya: baca `GET /v1/accounts/{id}/verification` → `items[]` dengan
`done`; akun GitHub yang baru tertulis "counts from <tanggal>" (belum dihitung), item `stripe` = KYC yang dicari.
- Status verifikasi dibaca dari `GET /v1/agents/{id}/verification` → `state` (`not_verified`/`pending`/`scanning`/
`passed`/`failed`) dan `badge.verified`.
