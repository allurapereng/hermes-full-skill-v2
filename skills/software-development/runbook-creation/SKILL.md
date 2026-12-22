---
name: runbook-creation
description: "Write testable runbooks with rollback and checks."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [runbook, sre, operations, incident, rollback, documentation]
triggers:
  - menulis runbook operasional untuk deploy, patch, atau perubahan DNS
  - prosedur insiden perlu langkah, verifikasi, dan rollback yang dapat diuji
  - meninjau runbook lama yang tidak cukup untuk operator baru
dependencies:
  - tidak ada dependensi runtime
  - akses ke sistem target dan tool yang disebut prosedur (kubectl/aws-cli/psql)
metadata:
  hermes:
    category: software-development
    tags: [runbook, sre, operations, incident, rollback]
    related_skills: [documentation-lookup, slo-implementation, disaster-recovery]
---

# Runbook creation — prosedur yang bisa dijalankan orang lain saat panik

Runbook adalah prosedur terdokumentasi yang menghasilkan keluaran pasti untuk
operasi rutin. Ujinya: orang yang tidak menulisnya, di bawah tekanan, bisa
mengikuti dan benar pada percobaan pertama.

## When to use

- Perlu mendokumentasikan aktivitas standar: deploy, patch, rotasi kredensial, perubahan DNS.
- Insiden berulang dan langkah mitigasinya belum tertulis/teruji.
- Runbook lama tidak punya prasyarat, kriteria sukses, atau rollback yang jelas.
- Ingin menyimpan prosedur di version control agar perubahan bisa ditinjau.

**Bukan untuk:** dokumentasi arsitektur/konsep (pakai `wiki-builder` atau
`architecture-diagram`); prosedur darurat yang belum dipahami sistemnya
(eskalasi dulu); instruksi yang bergantung pada pengetahuan tacit tanpa langkah.

## Langkah kerja

1. Jawab empat pertanyaan sebelum menulis: apa persis yang dilakukan (sistem + hasil), kapan dipakai/tidak, siapa pelaksananya, bagaimana tahu berhasil.
2. Kumpulkan prasyarat: role/IAM, tool + versi, akses jaringan/VPN, kanal komunikasi, jendela pemeliharaan.
3. Tulis pemeriksaan awal yang tidak mengubah apa pun (identitas sistem, status awal, kesehatan).
4. Tulis langkah bernomor: satu aksi per langkah, perintah persis, keluaran yang diharapkan, kapan harus berhenti.
5. Tentukan kondisi abort dan eskalasi (siapa, lewat kanal apa, dengan data apa).
6. Tulis verifikasi (check, bukan perasaan) dan rollback yang terpisah/teruji; tautkan runbook rollback.
7. Simpan di version control dengan owner, tanggal ditinjau, versi; minta orang lain menjalankannya sebagai uji.

## Contoh

```markdown
# Runbook: Deploy API gateway
**Owner:** Platform team · **Last reviewed:** 2026-12-21 · **Version:** 1.2
**Severity if skipped:** SEV2

## Prerequisites
- [ ] IAM role `deployer` (bukan admin)
- [ ] `kubectl` v1.30+, akses cluster staging/prod
- [ ] Kanal #ops-deploy terbuka
- [ ] Replica sinkron: lag < 1 MB

## Procedure
### Step 1 — Cek keadaan awal
`kubectl -n api get deploy gateway -o wide`
**Expected:** 3/3 ready, image tag sesuai rilis.

### Step 2 — Terapkan manifest
`kubectl -n api apply -f gateway.yaml`
**Expected:** `deployment.apps/gateway configured`
**Stop if:** error admission/validasi.

## Verifikasi
- [ ] `/healthz` 200 dalam 60 detik
- [ ] Tidak ada error 5xx baru selama 5 menit
- [ ] Metrik latensi p95 kembali ke baseline

## Rollback
`kubectl -n api rollout undo deploy/gateway`
Verifikasi: 3/3 ready dengan image sebelumnya.

## Eskalasi
Primary: @oncall-platform (#ops-deploy) · Secondary: @eng-lead
```

## Edge case

- **Operator kurang berpengalaman**: tulis untuk pembaca paling tidak berpengalaman; bila beda jauh, buat dua runbook.
- **Nilai berubah tiap run**: pisahkan bagian "Settings" (nama, path, alamat) dari langkah.
- **Langkah tidak idempoten**: tandai dan sediakan pemeriksaan sebelum menjalankan ulang.
- **Rollback tidak mungkin**: tulis "tidak ada rollback" + prosedur pemulihan (restore backup), jangan mengosongkan bagian.
- **Prosedur bercabang**: buat runbook terpisah dan tautkan; jangan menyisipkan cabang panjang di tengah langkah.
- **Rahasia**: jangan menulis password/token di runbook; rujuk secret manager.
- **Perubahan sistem**: review berkala; tandai "last tested" dan siapa yang menguji.

## Guardrail

- Jangan menulis perintah destruktif tanpa peringatan, kondisi abort, dan rollback.
- Jangan mengklaim rollback "sudah teruji" kecuali ada bukti uji.
- Jangan menyembunyikan prasyarat yang akan ditemukan di langkah 7.
- Jangan menempelkan kredensial nyata ke contoh.

## Kriteria selesai

- Runbook memuat owner, versi, prasyarat, langkah berurut, verifikasi, rollback, eskalasi, dan tautan terkait.
- Satu orang lain berhasil menjalankannya (atau uji kering) dengan hasil sesuai kriteria.
- Tersimpan di version control; tanggal review dan versi tercatat.

## Sumber

- https://docs.aws.amazon.com/wellarchitected/latest/framework/rel08-bp01.html
- https://sre.google/workbook/on-call/
- https://runbookbuilder.com/docs/design-guide
