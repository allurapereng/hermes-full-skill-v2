---
name: hx-m-azure-sdk
description: 'Use when memakai SDK Azure per bahasa.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: software-development
tags: ["azure", "sdk", "python", "java", "dotnet", "rust", "typescript"]
triggers: ["pakai SDK Azure bahasa tertentu", "DefaultAzureCredential", "azure-identity python", "azure sdk java client"]
dependencies: ["python3", "node", "java", "dotnet", "cargo"]
metadata:
  hermes:
    category: software-development
    tags: [azure, sdk, python, java, dotnet, rust, typescript]
    related_skills: [azure-ai-projects-py, azure-identity-dotnet, azure-identity-java]
  hermes_meta: {kind: router}
supersedes: [azure-ai-contentsafety-py, azure-ai-contentsafety-ts, azure-ai-contentsafety-java, azure-ai-projects-py, azure-ai-translation-text-py, azure-ai-translation-document-py, azure-ai-vision-imageanalysis-java, azure-ai-voicelive-java, azure-communication-sms-java, azure-communication-callingserver-java, azure-compute-batch-java, azure-containerregistry-py, azure-cosmos-py, azure-cosmos-java, azure-cosmos-db-py, azure-eventhub-py, azure-eventhub-java, azure-mgmt-apicenter-py, azure-mgmt-botservice-py, azure-mgmt-fabric-py, azure-microsoft-playwright-testing-ts, azure-monitor-opentelemetry-py, azure-servicebus-py, azure-servicebus-dotnet, azure-storage-queue-rust]
---

# SDK Azure — satu pintu, lima bahasa

## When to Use

- Tugas menyentuh SDK Azure: moderasi konten, Foundry/agent, terjemahan, vision/voice, Cosmos DB,
  Event Hubs/Service Bus/Queue, SMS/panggilan, resource manager (API Center/Bot/Fabric), Batch,
  Container Registry, Application Insights, Playwright Testing.
- Kode contoh harus dalam bahasa tertentu (python, typescript, java, .NET, rust) dan butuh
  kelas/paket/idiom yang benar untuk bahasa itu.
- Bukan untuk: memilih layanan Azure dari nol (kapasitas/arsitektur), atau CLI `az` murni.

Pilih **layanan**, lalu **bahasa** proyek. Pola sama di semua SDK Azure: buat klien sekali dari
endpoint + kredensial, panggil operasi, tutup/lepas resource, dan bedakan galat auth (401) dari galat
data (404/409). Bahasa menentukan nama kelas, paket, dan idiom async — bukan urutan langkahnya.

## Pilih jalur

| Layanan | py | ts | java | dotnet | rust | Berkas |
|---|---|---|---|---|---|---|
| Content Safety (moderasi teks/gambar) | ✓ | ✓ | ✓ | – | – | `references/ai-contentsafety.md` |
| AI Foundry (agent berversi, evaluasi) | ✓ | – | – | – | – | `references/ai-foundry.md` |
| Translator teks & dokumen | ✓ | – | – | – | – | `references/ai-translation.md` |
| Vision (caption/OCR/objek) | – | – | ✓ | – | – | `references/ai-vision-voice.md` |
| Voice Live (suara real-time) | – | – | ✓ | – | – | `references/ai-vision-voice.md` |
| Cosmos DB NoSQL | ✓ | – | ✓ | – | – | `references/cosmos.md` |
| Event Hubs (streaming) | ✓ | – | ✓ | – | – | `references/messaging-eventhub.md` |
| Service Bus (antrean/topik) | ✓ | – | – | ✓ | – | `references/messaging-servicebus.md` |
| Queue Storage | – | – | – | – | ✓ | `references/storage-queue-rust.md` |
| Communication SMS | – | – | ✓ | – | – | `references/comms.md` |
| Call Automation (pengganti Callingserver) | – | – | ✓ | – | – | `references/comms.md` |
| API Center / Bot Service / Fabric (mgmt) | ✓ | – | – | – | – | `references/mgmt.md` |
| Batch (kerja paralel) | – | – | ✓ | – | – | `references/ops-observability.md` |
| Container Registry | ✓ | – | – | – | – | `references/ops-observability.md` |
| Monitor + OpenTelemetry | ✓ | – | – | – | – | `references/ops-observability.md` |
| Playwright Testing | – | ✓ | – | – | – | `references/ops-observability.md` |

Cross-cutting: **`references/credentials.md`** (semua env, mode auth, role RBAC minimum).

## Prasyarat

- Bahasa + toolchain yang dipakai: `python3 -V`/`pip`, `node -v`/`npm`, `java -version`/`mvn`,
  `dotnet --version`, `cargo -V`. Ketergantungan dikelola per proyek (venv, `npm i`, `cargo add`,
  `dotnet add package`) — jangan instal global.
- Env terisi sesuai `references/credentials.md`. Uji dengan galat auth yang **benar**: 401 /
  `ClientAuthenticationError` = jalur kode benar, kredensial salah. 404 = endpoint/salah rute.
- Batas biaya & data: sebut resource, region, dan klasifikasi data sebelum menjalankan operasi
  berbayar atau menulis.

## Prosedur

1. Petakan tugas ke satu baris tabel; buka berkas referensinya, jangan meracik API dari ingatan.
2. Siapkan env + paket:
```bash
set -a; . ./azure.env; set +a            # berkas env lokal, jangan di-commit
pip install azure-identity               # atau npm i / mvn / dotnet add package / cargo add
```
3. Buat klien di satu tempat (modul/singleton), kredensial dari env:
```python
from azure.identity import DefaultAzureCredential
cred = DefaultAzureCredential()          # produksi; kunci hanya untuk dev
```
4. Jalankan **satu** operasi baca-saja dulu (list/get/peek) untuk membuktikan endpoint + auth hidup.
5. Baru operasi tulis; ikuti aturan idempoten referensi (upsert, batch, settlement, LRO).
6. Tutup resource (`with`/`async with`, `close()`, `await using`, `processor.stop()`) dan catat
   resource ID yang dibuat untuk pembersihan.
7. Untuk operasi mahal/berbahaya (hapus, suspend, kirim massal): tunjukkan rencana + jumlah target
   sebelum eksekusi, lalu verifikasi hasil dari API (bukan dari exit code).

## Jebakan

- **Tertukar generasi SDK**: `azure-ai-projects` v2 tidak memakai resep thread/run klasik; agen klasik
  ada di `azure-ai-agents`. Baca versi terpasang sebelum menyalin contoh.
- `DefaultAzureCredential` gagal berbeda-beda per lingkungan (`CredentialUnavailableError` vs 401) —
  jangan simpulkan "SDK rusak".
- Bahasa punya default berbeda: TS wajib `isUnexpected()`; Java sync vs `buildAsyncClient()`;
  .NET `await using`; Rust tanpa `DefaultAzureCredential`.
- Partisi/partition key, sesi Service Bus, dan consumer group Event Hubs menentukan urutan — salah
  pilih berarti pesan tidak berurutan, bukan sekadar lambat.
- LRO (`begin_*`) tidak selesai saat return; `.result()`/poller wajib.
- Sengaja salah: pakai kunci valid tapi endpoint region lain → 401, bukan 404. Kalau 404, yang salah
  endpoint.
- SDK Java memisahkan library management-plane dan data-plane; `DefaultAzureCredential` adalah rantai berurutan (coba kredensial pertama, lanjut bila gagal).

## Verifikasi

- Operasi baca-saja mengembalikan data nyata atau galat auth yang benar (kutip status + kelas galat).
- Ulangi perintah 2×; hasil harus sama (stabil).
- Kasus salah: kunci dikosongkan → harus gagal auth, bukan sukses diam-diam.
- Tulis: baca ulang resource setelah create/update dan bandingkan field yang diubah.
- Jangan klaim selesai tanpa keluaran alat (log/exit/JSON), bukan ringkasan.

## Rujukan

- `references/credentials.md` — blok env tunggal, mode auth, role RBAC.
- `provenance.md` — 25 sumber yang digabung, tipe merge, manifest arsip.
- `parity.csv` — peta kapabilitas sumber → tujuan di router ini.
- `verification.md` — hasil gerbang, ukuran, dan bukti eksekusi auth.
- `tembak-out.txt` — keluaran mentah uji tembak 25 pemicu + 3 prompt mirip.

## Sumber diperiksa

- `https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/credential-chains?tabs=dac` — Azure Identity Python: credential chain mencoba tiap mekanisme berurutan sampai dapat token (dibuka 2026-12-21).
- `https://learn.microsoft.com/en-us/azure/developer/java/sdk/overview` — Azure SDK Java: Java 8+, library management-plane vs data-plane terpisah (dibuka 2026-12-21).
