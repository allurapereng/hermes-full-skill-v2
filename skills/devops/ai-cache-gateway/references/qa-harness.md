# Harness QA gateway (tanpa credit)

Jalankan di salinan `gateway.qa`; produksi tidak disentuh sampai suite hijau.

## Setup
1. `cp -r /root/.hermes/gateway /root/.hermes/gateway.qa`
2. DB & media QA sendiri: `GATEWAY_DB=…/qa.db`, `GATEWAY_MEDIA_DIR=…/qa-media`.
3. Mock dua label di 9911 (venice) dan 9912 (river); gateway QA di 8788.
4. Override upstream lewat `GATEWAY_UP_VENICE=http://127.0.0.1:9911` dan `GATEWAY_UP_RIVER=http://127.0.0.1:9912`.
5. Token sama, tapi port/DB terpisah.

## Cakupan wajib
- Auth (401/200), routing model `river/x` dan path `/river/v1`, provider tak dikenal 500.
- Cache: miss→hit, normalisasi spasi, max_tokens beda, TTL temperature/timestamp, bust, refresh, 402/500 tidak cache, JSON rusak, SSE identik, 10 paralel = 1 upstream, tool_calls di-replay.
- Media: hit biner identik, seed/width beda miss, queue→retrieve hit, queue tak dikenal diteruskan, content-type utuh, endpoint non-media tidak cache.
- Disk: melebihi plafon turun di bawah batas, hit>=MIN_HIT dilindungi, kuota per jenis, reserve memaksa store `""` tapi respons 200, stats benar, purge menghapus file+baris, file hilang tidak crash.
- Keamanan: kunci tidak muncul di stats/galat, file media di dalam direktori, bust tanpa token 401.

## Aturan
- Setiap FAIL baru: tulis tes dulu, perbaiki, ulangi SELURUH suite (bukan hanya tes itu).
- `tests/REPORT.md` wajib memuat baseline, temuan per tingkat, tes pembuktian, sisa FAIL beralasan, verdict.
- Jangan pakai kunci asli di tes; satu-satunya panggilan berbayar adalah smoke setelah deploy.
