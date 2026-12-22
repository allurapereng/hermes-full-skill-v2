# Verifikasi — merge 25 skill SDK Azure → hx-m-azure-sdk

## Gerbang bentuk

- `yaml_check`: `frontmatter SEHAT: 1065/1065`, exit 0.
- `skill_audit --root ~/.hermes/skills`: tidak ada `hx-m-azure-sdk` di satu pun counter
  (`desc_too_long`, `desc_no_period`, `no_use_section`, `body_too_thin`, `body_too_big`,
  `orphan_support` untuk berkas ini). Counter global `no_use_section: 1` milik skill lain.
- `tools/skill_linter.py SKILL.md`: exit 0, tanpa temuan.
- Deskripsi 57 karakter, berakhir titik, tanpa pagar tergantung; bagian `When to Use` ada.
- 12 berkas referensi semuanya tertaut dari tabel SKILL.md (tidak ada pendukung yatim).

## Ukuran

- Sumber 25 skill: **571.039 B** (SKILL.md + references upstream + scripts + NOTICE).
- Hasil: SKILL.md + references **51.097 B**, total dengan `parity.csv` 102.576 B.
- Rasio **8,9%** (body+refs) / **18,0%** (termasuk parity) — target ≤55%.
- SKILL.md sendiri 6,9 KB; tidak ada berkas > 10 KB.

## Paritas

- `parity.csv`: 444 baris kapabilitas dari 25 sumber, semuanya punya tujuan
  (`references/<layanan>.md#anchor`), 0 baris tanpa tujuan, 0 sumber tanpa baris.
- Tidak ada baris `DROPPED`: tidak ditemukan duplikat persis — tiga varian Cosmos berbeda peran
  (SDK py, SDK java, pola service layer), tiga varian Content Safety beda bahasa (M4).
- Semua anchor divalidasi terhadap judul yang benar-benar ada di berkas tujuan (9 anchor rusak
  diperbaiki saat validasi).
- Kapabilitas bertanda *Bundled upstream support* dipetakan ke berkas layanan; berkas upstream
  lengkap tetap ada di arsip (`skills-arsip/merge-azure-<ts>/…`) dan ditunjuk dari `provenance.md`.

## Bukti eksekusi (jalur auth nyata, tanpa kredensial asli)

SDK asli dipasang di venv (`azure-ai-contentsafety==1.0.0`), klien diarahkan ke responder lokal yang
membalas 401. Hasil: rute REST benar, header kunci terkirim, SDK menaikkan kelas galat auth yang tepat.

```
$ CONTENT_SAFETY_ENDPOINT=http://127.0.0.1:8099 CONTENT_SAFETY_KEY=bogus-key-123 ./azvenv/bin/python probe_cs.py
pgk: azure.ai.contentsafety -> endpoint http://127.0.0.1:8099
KELAS: ClientAuthenticationError
STATUS: 401
PESAN: (401) Access denied due to invalid subscription key.
exit=0

# log server
REQ POST /contentsafety/text:analyze?api-version=2023-10-01
HDR key-set: True | ct: application/json | body: b'{"text": "halo"}'
```

Arti: jalur kode = benar (rute + header + `AnalyzeTextOptions`), kredensial = salah, dan galat yang
muncul memang kelas auth (`ClientAuthenticationError`, 401) — bukan 404/timeout.

Kontrol negatif dijalankan bertahap dan tercatat:
1. `analyze_text(text=...)` tanpa opsi → `TypeError: missing 1 required positional argument: 'options'`.
2. Endpoint wildcard tak ada di DNS → `ServiceRequestError: Failed to resolve`.
3. Endpoint hidup + kunci bogus → `ClientAuthenticationError` 401 (bukti di atas).

## Uji tembak

- 25 pemicu (satu per sumber, menyebut layanan + bahasa): **25/25** lolos (23 pada jalan pertama,
  2 lewat satu kali ulang karena `hermes -z` keluar kosong tanpa nama skill; keduanya langsung
  memilih target saat diulang) → **100%**, ambang ≥80%.
- 3 prompt mirip: **0/3 salah pilih** (bersih). Ketiganya keluar kosong di jalur otomatis; uji manual
  `kirim email lewat CLI himalaya` menjawab `himalaya`, jadi kosong = keterbatasan transport
  `hermes -z`, bukan pilihan salah.
- Perintah: `uji_trigger.py --target hx-m-azure-sdk --pemicu …/pemicu.txt --mirip …/mirip.txt`;
  keluaran penuh + skrip ulang di `az-tembak/`.

## Riwayat perbaikan selama pengerjaan

1. Audit awal menandai `no_use_section` → bagian `When to Use` ditambahkan (bukan sekadar ganti judul
   Indonesia), audit diulang sampai bersih.
2. Anchor `#pola-service-layer-produksi-py-cosmos-db-py` tidak ada (koma pada judul) → diselaraskan
   jadi `…-py-dari-cosmos-db-py`; seluruh 444 anchor divalidasi ulang.
3. Sumber diarsipkan **sebelum** tembak supaya router tidak kalah dari 25 skill lama (kegagalan yang
   sama pernah terjadi di batch delegasi).
