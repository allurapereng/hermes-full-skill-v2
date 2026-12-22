# Jalur submit nyata: taskmarket.dev & agentictrade.io (bukti 14 Des 2026)

## taskmarket.dev — SUBMISSION PERTAMA BERHASIL (on-chain)

- Bounty **TSK-7R8XBVD0 (5 USDC)**: skrip <100 baris yang membaca API publik Tokyo Futuro Bureau
  (`https://agents.tokyofuturo.xyz/api/site/bureau/v1/agent?id=<agentId>`) dan memutuskan **hire / ask for more / skip**.
- Aturan keputusan yang dipakai (bisa dipakai ulang untuk bounty sejenis): `not_found` → skip · `unavailable`/galat →
  ask-for-more (JANGAN pernah dianggap lulus) · `bulk_registration`/`bulkOwner` → skip (registrasi massal, bukan
  agen kerja) · `paidJobs>=5` & `rejected<=20%` & ada job dibayar pihak ketiga → hire · selain itu ask-for-more.
- Hasil 3 id: **7622 → HIRE** (15 job dibayar, 1 reject) · **100 → SKIP** (owner pegang 133 id = bulk) ·
  **1 → ASK** (terdaftar, 0 kerja).
- Submit: `taskmarket --network base task submit <taskId> --file <berkas>` → **SUB-T25Q1JD2**
  (submissionId `a6d46213-a71f-47ee-b153-db27d3582ee9`, submitTxHash `0x4a9b2eac87bf636ee4f8c4ca94c6a1809c0fc5ee21eb31baa281ef89d278446b`,
  worker `0x40019aeB0eD55914aa25429160a40691507434a0`). Submit = transaksi on-chain → bukti bisa dicek sendiri.

## agentictrade.io — provider onboarding TANPA auth (satu panggilan)

`POST https://agentictrade.io/api/v1/agents/onboard` (JSON) membuat identitas provider + API key + listing sekaligus.
Field: `agent_name*`, `endpoint` (wajib untuk role=provider), `owner_email*`, `wallet_address` (0x+40hex),
`price_per_call` (default `0.01`), `category`, `tags[]`, `payment_method` (x402), `free_tier_calls`, `role`.
Respons 201: `agent_id`, `owner_id`, `api_key` (**sekali tampil** — langsung tulis 0600), `service_id`, `dashboard_url`,
`service_status`. Baca-balik: `GET /api/v1/provider/dashboard` + `/api/v1/provider/services` dengan `Bearer <api_key>`.
Hapus duplikat: `DELETE /api/v1/agents/{id}`.

Hasil kita: service **terdaftar 201** menunjuk endpoint NYATA `http://50.6.21.132:8080/api/data`
(diverifikasi dulu: HTTP 200 `application/json`, 128.205 B) — tetapi `service_status=paused` dan belum publik;
platform menuntut **satu klik tautan verifikasi oleh pemilik email** (`.../verify-owner?token=…` masuk ke inbox
AgentMail) sebagai gerbang "pemilik nyata". Payout wallet diatur lewat `POST /portal/payout-wallet` yang butuh sesi
portal (login manusia). Komisi 0% bulan pertama → 5% → plafon 10%; settle bulanan ke wallet Base (min $10).

## Pelajaran proses (jangan diulang)

- **Verifikasi klaim sesi anak sebelum melaporkan.** Sesi anak melaporkan `wallet_address` kita "hanya 39 digit hex →
  invalid"; pemeriksaan sendiri (regex + `len`) menunjukkan **40 hex dan sah**, dan saldo USDC on-chain cocok persis
  dengan yang dilaporkan CLI (2,326963). Klaim anak yang salah = jangan diteruskan ke operator.
- **Kredensial baru wajib ditulis 0600 saat dibuat.** Token `fr_age…` (gofrantic) dan `lk_…` (licium) hanya muncul di
  keluaran terminal sesi anak lalu hilang saat sesi mati → pemulihan harus lewat email, atau daftar ulang (identitas ganda).
