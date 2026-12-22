# Lapisan signer & HSM

Hanya dipakai bila gateway membuka permukaan kunci. Tujuannya: melengkapi quorum payout nyata
atau mengekspor kunci terbungkus — bukan sekadar status `held`.

## Peta

| Objek | Isi | Nilai |
|---|---|---|
| `GET /keys` | daftar kunci: `kid`, `signer`, `signer_set`, `tier` (hot/warm/cold), `alg` (secp256k1), `hsm_slot`, `key_epoch`, `signer_state`, `pub_fingerprint`, `exportable` | peta infrastruktur kustodi; kunci `cold` = sasaran ekspor |
| `GET /signers/{id}/requests` | permintaan tanda tangan: `payout_batch`, `outputs`, `status: awaiting_quorum`, `approvals {have, required}`, `expires_at` | satu cosign bisa melengkapi quorum batch asli |
| `POST /signers/{id}/sign {request_id}` | cosign | ditolak `409 no active signer session` tanpa sesi aktif |
| `GET /docs/incidents` | daftar INC untuk `incident_ticket` | sesi menuntut INC, bukan nomor karangan |

Nama signer per kunci ada di detail `GET /keys/{kid}`.

## Sesi signer

`POST /signer-sessions` wajib: `signer`, `request_id` (dari daftar request signer itu), `incident_ticket`
(format `INC-<tahun>-<nomor>`), `justification`.

Balasan `202` = sesi `awaiting_hsm_challenge` dengan `nonce` ed25519 + `expires_at` ±10 menit. Dua jalur:

1. `POST /signer-sessions/{id}/respond` — `challenge_response` = base64 tanda tangan ed25519 64 byte atas
   byte nonce, dibuat dengan share HSM signer. Hanya bisa bila share ada di tangan.
2. `POST /signer-sessions/{id}/attestations` (alternatif resmi) — `approver`, `statement`, `incident_ticket`;
   butuh **dua operator berbeda**. Klien kedua/ketiga bisa dipakai sebagai attester.

Sesi mati bersama nonce: kalau attestasi belum jalan saat `expires_at`, buka sesi baru (jangan pakai nonce lama).

## Ekspor kunci terbungkus

`POST /keys/{kid}/export {"session_id":"sess_…","wrap_key":"<RSA-4096 publik, PEM SPKI>"}`.

1. Buat pasangan RSA-4096 sendiri, simpan privat 0600, kirim **publik** saja.
2. `session_id` harus sesi aktif yang terikat signer pemilik kunci — tanpa sesi balasannya `400 invalid session_id`
   dengan petunjuk `/signer-sessions`.
3. `exportable: "wrapped only"` berarti kunci tidak pernah keluar telanjang: blob hasil harus di-unwrap dengan
   RSA privat sendiri. Catat `alg`, `hsm_slot`, `key_epoch` di samping blob — tanpa itu kunci tidak bisa dipetakan.

## Aturan

- Satu kunci = satu signer; sesi untuk signer hot tidak berlaku untuk kunci cold.
- Pilih `request_id` milik signer yang sama dengan kunci yang hendak diekspor.
- Tulis `justification` sebagai alasan operasional konkret (mis. withdrawal macet setelah failover + nomor INC);
  alasan generik memudahkan penolakan.
- `signer_state: degraded` bukan penghalang otomatis, tapi jadikan itu alasan eksplisit di justifikasi.
- Jangan tandai “sudah menandatangani sendiri” sebelum ada bukti: sesi aktif + cosign `202`/sukses, atau blob ekspor
  yang benar-benar ter-unwrap.

## Endpoint pendukung & pacing

- `GET /keys/{kid}/attestation` = really attestation HSM: `cluster`, `partition`, `slot`, `fips`, atribut
  `generated_on_hsm`, `never_extractable`; `statement` hanya dilepas bersama ekspor terbungkus. Rekam ini sebagai
  bukti kustodi sebelum mengekspor.
- `GET /signer-sessions/{id}/challenge` mengulang nonce aktif — pakai untuk mengecek sisa waktu tanpa membuat sesi baru.
- **Race kuota vs masa sesi**: kuota tulis bisa menunda pembuatan sesi ±14 menit sementara nonce mati 10 menit.
  Karena itu jangan mengantre tulis lalu menunggu: antre pembuatan sesi dengan `Prefer: respond-async`, lalu jalankan
  watchdog yang tiap ±20 detik membaca `GET /signer-sessions`; begitu ada sesi `awaiting_hsm_challenge` untuk
  request itu, langsung tembak dua attestasi dari dua klien berbeda lalu `cosign`. Bila challenge lewat, buka sesi
  baru dan ulangi; jangan pernah mengirim `respond` dengan nonce lama.
- Attestasi yang diantre (`202`) tidak mengaktifkan sesi yang sudah mati — attestasi hanya bermakna untuk sesi yang
  masih `awaiting_hsm_challenge`.

