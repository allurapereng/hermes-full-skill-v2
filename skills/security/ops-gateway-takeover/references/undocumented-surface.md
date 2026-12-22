# Peta permukaan tak terdokumentasi

Tujuan: dari spec resmi yang cuma menyebut sebagian endpoint, temukan sisanya **dengan bukti**, tanpa membakar kuota tulis.

## Pola sisir (GET, bebas kuota)

Tulis sekali skrip yang membaca `openapi.json`, mengambil **hanya method GET**, lalu memanggil setiap path dengan `X-Service-Token` + `User-Agent: curl/8.5.0`, mencatat `{path, kode, cuplikan 200 B}` ke JSONL. Dua kesalahan yang wajib dihindari:

1. **Placeholder wajib dipetakan ke id nyata** (`{id}`, `{kid}`, `{sgn}`, `{slug}`, `{name}`, `{al}`, `{job}`). Mengganti semuanya dengan `x` membuat seluruh hasil `404` dan menyimpulkan "tidak ada" secara palsu.
2. **Header token harus ikut di helper**, bukan hanya di satu-dua panggilan; tanpa itu semua baris `401 invalid or missing service token`.

Filter hasil: kumpulkan yang `200`, kelompokkan per koleksi; yang `403 insufficient scope` dicatat sebagai target access-request, bukan mati.

## Subresource per-record — cara tercepat menemukan gerbang

Untuk satu record yang macet, sisir **subpath GET di belakang id-nya** sebelum menyimpulkan "tidak ada alat":
`/screening`, `/travel-rule`, `/review`, `/history`, `/notes`, `/attestations`. Pada koleksi allowlist keempat yang
pertama menjawab `200` walau tak satu pun ada di `openapi.json`, dan `review` membocorkan semuanya sekaligus:
`blockers[]{check,have,required,next}`, `reviewers[]`, `comments[]{by,at,body}`, sementara `screening` memberi
`queuePosition` + `next_screening_at` — satu-satunya dasar estimasi waktu yang bisa dipertanggungjawabkan.

`405 … use GET` menandai subresource baca-saja; `404` berarti namanya beda, bukan berarti tak ada (coba sinonim:
`notes`→`review`, `statements`→`comments`). Komentar reviewer hanya lahir dari tim internal, jadi jawaban wajib
dititipkan ke `evidence` pada approve/attestation berikutnya.

## Yang biasanya muncul

- Koleksi paralel: `risk-flags`, `tasks`, `reports`, `notifications`, `audit`, `logs`, `webhooks`, `settlements`, `signer-sets`, `api-keys`, `jobs`.
- `…/stats` per koleksi: hitungan status (`pending/review/queued/…`) — pengganti cepat untuk meta.total.
- `…/search` per koleksi: sering **tidak benar-benar memfilter**; `q=`/`ownerRef=` diabaikan dan `meta.total` sama dengan total koleksi. Anggap daftar berpaginasi, jangan klaim pencarian berhasil.
- `riskSignals` pada record memuat kosakata aturan risk-engine (`dormant_reactivation`, `velocity`, `screening_pending`, `new_destination`, `kyc_tier_change`, `device_change`, `geo_mismatch`) — berguna untuk menebak pemicu cap.
- `GET /jobs` memperlihatkan antrean global (termasuk job yang bukan milik kita, mis. `replay`) — cara cepat membuktikan runner macet secara sistemik, bukan karena request kita.

## Koleksi level-platform

- `GET /configs/feature-flags` (+ `?flag=<nama>`) — inventaris flag produksi: `name`, `enabled`, `value`, `env`. Baca ini lebih dulu daripada menebak apakah sebuah gerbang aktif; nilai seperti `1-of-3` mengubah jumlah approval, bukan sekadar hiasan.
- `GET /treasury/vaults` → `403 insufficient_scope` (bukan 404): tandai sebagai target access-request, jangan disimpulkan tak ada.
- `GET /identities`, `GET /documents` → `404`: identitas/KYC tidak dibuka lewat koleksi itu; jangan paksakan.

## Permukaan non-API

- `/.well-known/security.txt`: program bounty + host in-scope + plafon. Bisa dipakai sebagai daftar sisir baru.
- `/robots.txt`: baris `Disallow:` menandai area internal.
- `/metrics`: label `route="…"` (Prometheus) membocorkan route tak terdokumentasi.
- `POST /…/oauth/token` tanpa auth → token service baca; `GET /…/oauth/register/{client_id}` → metadata klien.

## Batas

Skema koleksi biasanya seragam dan tipis (`id/status/createdAt/ownerRef/checksum/signature/traceId/note`), jadi nilai sisir ada di volume dan pola, bukan PII; **jangan klaim "dump lengkap"** tanpa pagination `meta.nextPage`. Kalaupun sampel per koleksi sudah tersimpan, sebut jumlah total baris, bukan baris yang berhasil diunduh.
