# Lab audit spec — statis, tanpa kontainer

Lab ini tidak menjalankan server. Yang dibutuhkan hanya berkas, sha256, dan satu perintah audit.

## Tata letak

```
~/.hermes/cache/scratch/audit-spec/
  list.json              # snapshot katalog (8855894 byte, sha di provenance)
  retrieved_at.txt       # ISO UTC, satu baris
  spec/                  # 3–5 spec ber-sha, nama <provider>__<versi>.json
  spec.sha256            # kunci integritas; `sha256sum -c` harus lulus
  <berkas>.json.out      # keluaran --json untuk triase
  temuan.tsv             # spec, rule, sev, where, catatan
```

## Perintah kunci

```bash
python3 spec_audit.py --spec spec/x.json --min-sev MEDIUM   # triase
python3 spec_audit.py --spec spec/x.json --json > x.out     # arsip terstruktur
python3 spec_audit.py --spec ../references/bersih.json      # kontrol negatif
```

## Aturan jaringan

- Hanya `api.apis.guru` (katalog + unduhan spec): 1 req/detik, maks 5 spec, `-m 30`.
- Host API asli tidak disentuh. Bila `servers[].url` kebetulan sama dengan katalog, tetap tidak dipanggil.
- Tanpa kunci, tanpa cookie, tanpa sesi. Bila katalog 5xx: ulangi sekali, lalu pakai snapshot
  `evidence/K-apisguru/list.json` (jangan mengarang daftar).

## Pembersihan

`rm -rf ~/.hermes/cache/scratch/audit-spec` setelah laporan disimpan. Yang permanen hanya
`references/spec-*.json` dan `verification.md` di dalam skill.

## Batas

- `$ref` eksternal tidak diikuti; bundel dulu bila perlu.
- Aturan hanya membaca kunci OpenAPI standar; ekstensi gateway (`x-amazon-*`, `x-google-*`) diabaikan.
- Tidak ada verifikasi runtime: 429 yang didokumentasikan belum tentu ditegakkan server.
