## Peta otak per peran (model per sub-agent)

Satu provider saja, tapi **pilih model per peran**: lebih murah dan lebih akurat daripada menjalankan semua agent
di model terbesar.

- `hermes --profile <nama> -m "<model-id>" -z "<tugas>" --yolo` — `-m` berlaku per sesi; agent tanpa pemetaan
  memakai otak utama (`hermes config set model.default <id>`). Ada juga `-p`? Tidak: yang ada `--cpu-profile`.
- Pemetaan yang terbukti dipakai: riset (konteks panjang) → model konteks besar · komando/mutu (audit kritis) →
  model penalaran · pasar/berita (klasifikasi, ringkasan) → model kecil cepat · kreatif (gambar/screenshot) →
  model vision · sisanya (koding, teknik, onchain, lapangan) → otak utama.
- Simpan peta di SATU berkas (mis. `/root/.hermes/MODEL-ROUTING.md`) **dan** salin tabelnya ke SOUL koordinator.
  Peta yang hanya hidup di kepala orkestrator membuat sesi lain memilih model acak.
- Uji tiap model dengan satu permintaan pendek (`"jawab satu kata: OK"`) SEBELUM dipakai kerja: nama model di
  provider sering berbeda dari nama publik (`zai-org/GLM-5.3` → 404, `GLM-5.3` → hidup). Ambil daftar sah dari
  `GET /v1/models` provider itu.
- **Model penalaran menjawab dengan `content` KOSONG saat `max_tokens` kecil** (reasoning menghabiskan jatah) —
  gejalanya "model balas kosong" padahal HTTP 200. Obat: `max_tokens` ≥2000 atau pakai varian flash-nya.
- **Cadangan berlapis milik provider LAIN bisa membunuh sesi panjang**: saat fallback menunjuk provider yang
  saldo/kuotanya habis, sesi `hermes -z` berhenti di tengah kerja dengan pesan billing dan pekerjaan separuh jadi.
  Kalau operator meminta satu provider saja, hapus rantai fallback (`hermes fallback clear`; perintah ini minta
  konfirmasi, jadi jalankan dengan stdin terisi: `printf 'y\n' | hermes fallback clear`) lalu buktikan
  `hermes fallback list` kosong.

