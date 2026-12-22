# Provenance — merge 25 skill SDK Azure

Klaster: 25 skill `software-development/azure-*` (SDK per bahasa: py/ts/java/dotnet/rust) untuk
17 layanan. Semua diarsipkan ke `skills-arsip/merge-azure-<ts>/` dengan
`manifest-<ts>.json` (entri `pulih` per sumber).

Tipe merge:
- **M4/M5** (bahasa beda, tujuan sama): `ai-contentsafety` py/ts/java, `cosmos` py/java,
  `eventhub` py/java, `servicebus` py/dotnet.
- **M3** (langkah saling melengkapi): `cosmos-py` (SDK) + `cosmos-db-py` (pola service layer);
  `translation-text` + `translation-document`.
- **M1** (duplikat): tidak ada duplikat persis; tiga varian `cosmos` (py, java, db-py) berbeda peran,
  sehingga dipetakan, bukan digabung buta.

Yang ditingkatkan saat digabung:
- Tabel layanan→bahasa sebagai satu-satunya titik masuk; tidak perlu menebak nama skill per SDK.
- **Satu blok prasyarat kredensial** (`references/credentials.md`) berisi semua env, mode auth, dan
  role RBAC minimum — sebelumnya tersebar di 25 berkas dengan nama variabel tak konsisten
  (`SERVICEBUS_*` vs `AZURE_SERVICEBUS_*`, `COSMOS_DATABASE_NAME` vs `COSMOS_DATABASE`).
- Prosedur kanonik seragam (petakan → env+paket → klien singleton → baca-saja → tulis → tutup →
  verifikasi) menggantikan 25 variasi "Verifikasi" boilerplate.
- Jebakan lintas bahasa dipaku di router (generasi SDK tertukar, default async per bahasa, partisi
  vs urutan, LRO) plus jebakan per layanan di berkas referensi.

Koreksi yang ditemukan saat bukti eksekusi (tidak ada di sumber):
- `azure-ai-contentsafety` Python 1.0.0: `analyze_text()` **wajib** `AnalyzeTextOptions`, dan rute
  REST-nya `/contentsafety/text:analyze?api-version=2023-10-01`. Sumber py hanya memuat pembuatan
  klien, tanpa contoh panggilan — router memuat bentuk yang benar.

Sumber upstream: paket `microsoft/skills` commit `fc164ba1d7a0c10377dbcc1c9ac07253b9329fdb`
(berkas `UPSTREAM-NOTICE.md`/`UPSTREAM-LICENSE.txt` di 6 sumber: ai-projects, cosmos, cosmos-db,
eventhub, servicebus). Lisensi MIT dipertahankan di arsip.
