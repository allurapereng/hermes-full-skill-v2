---
name: hx-ci-gitlab-diagnosa
description: 'Use when pipeline GitLab CI gagal dan harus didiagnosa.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: devops
tags: [gitlab-ci, pipeline, debug, rules, artifacts, oom]
triggers: [pipeline gitlab gagal, job merah tanpa sebab, artifact tidak terbawa]
dependencies: [curl, jq, git, python3]
metadata:
  hermes:
    category: devops
    tags: [gitlab-ci, pipeline, debug, rules, artifacts, oom]
    related_skills: [github, gitlab-ci-patterns]
---

# Diagnosa pipeline GitLab CI yang gagal

Pipeline gagal hampir selalu di salah satu dari empat tempat: `rules`/`needs` yang salah, cache/artifacts
yang tidak terbawa antar-job, variabel CI yang tidak ada, atau skrip bash yang jalan di image salah.
Diagnosa = buktikan yang mana, bukan menebak.

## When to use

- Job merah dan penyebabnya tidak jelas dari log.
- Pipeline jalan padahal seharusnya tidak (atau sebaliknya).
- Job butuh artifact/cache dari job lain dan gagal "file not found".

Bukan untuk: menulis workflow baru (GitHub Actions), memasang runner, atau deploy Kubernetes.

## Prasyarat

- Akses baca ke definisi pipeline (`.gitlab-ci.yml` dan include-nya) serta log job.
- `GITLAB_TOKEN` + `CI_PROJECT_ID` diset (jalan lewat curl); bila `glab` ada, perintah glab boleh dipakai.

## Prosedur

1. Ambil daftar job dan statusnya, bukan hanya job yang merah:
```bash
curl -s -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "https://gitlab.com/api/v4/projects/$CI_PROJECT_ID/pipelines?ref=$(git branch --show-current)&per_page=3" | head -c 600
```
2. Ambil log job gagal dan cari baris galat pertama (bukan yang terakhir):
```bash
curl -s -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "https://gitlab.com/api/v4/projects/$CI_PROJECT_ID/jobs/<job-id>/trace" | grep -nE 'error|not found|denied|exit code' | head -20
```
2b. Bila ragu apakah YAML-nya sah, lint lewat API sebelum menyalahkan runner:
```bash
curl -s -X POST -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "https://gitlab.com/api/v4/projects/$CI_PROJECT_ID/ci/lint" \
  --data-urlencode "content@.gitlab-ci.yml" | head -c 400
```

3. Periksa `rules`/`when` job itu — apakah ia memang dimaksudkan berjalan pada branch ini:
```bash
grep -n -A4 -B2 'rules:' .gitlab-ci.yml
```
4. Periksa ketergantungan artifact/cache antar-job: job yang membaca berkas wajib menyebut `needs`/`dependencies`:
```bash
grep -n -E 'needs:|dependencies:|artifacts:|cache:' .gitlab-ci.yml
```
5. Periksa variabel yang dipakai skrip job ada di CI/CD Variables (nama saja, jangan cetak nilai):
```bash
curl -s -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "https://gitlab.com/api/v4/projects/$CI_PROJECT_ID/variables" | /usr/bin/python3 -c "import json,sys;print('\n'.join(v['key'] for v in json.load(sys.stdin)))"
```
6. Bekukan sebab dalam satu baris (`sebab: <rules|artifact|variabel|image|skrip> — bukti: <baris log>`), baru perbaiki satu hal.
7. Ulangi langkah 1 setelah perbaikan; job yang sama harus hijau, dan job lain tidak boleh jadi merah.

## Kriteria selesai

- Ada satu baris sebab yang menunjuk baris log konkret.
- Job yang gagal berubah hijau pada pipeline berikutnya.
- Tidak ada job lain yang ikut merah karena perbaikan.
- Endpoint pipeline menampilkan status `success` untuk commit perbaikan.

## Jebakan

- Memperbaiki skrip padahal job berjalan di image yang tidak punya bash — cek `image:` lebih dulu.
- `needs` yang menunjuk job di stage lebih akhir = pipeline tidak pernah start.
- Cache bukan artifact: berkas hasil build harus `artifacts`, bukan `cache`.
- Variabel protected hanya ada di branch protected; job di branch fitur akan kosong nilainya.
- `rules: changes` selalu bernilai benar pada pipeline baru (branch/tag baru) dan pipeline terjadwal — jangan pakai itu untuk menyangka job "seharusnya tidak jalan".
- Variabel dengan garis miring di ujung (`"path/to/"`) menjadi `path/to//*` saat di-expand di `changes:` — buang slash-nya.
- `exit code 137` = 128 + 9 (SIGKILL), biasanya OOM; cek memori runner/executor sebelum menyalahkan skrip.
- Menambah `allow_failure: true` menyembunyikan masalah, bukan menyelesaikannya.

## Guardrail

- Hanya membaca konfigurasi, log, dan daftar variabel (nama saja); nilai rahasia tidak pernah dicetak ke laporan.
- Perbaikan satu sebab per pipeline; tidak menonaktifkan job, tidak menambah `allow_failure`, tidak force-push untuk "melewati" CI.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Token akses tidak ditulis ke berkas atau argumen yang terlihat di `ps`.

## Verifikasi

- Jalankan langkah 2 dua kali; baris galat pertama harus sama.
- Uji kasus sengaja salah: jalankan job yang butuh variabel dalam branch non-protected dan buktikan gagal.
- Bandingkan jumlah job merah sebelum vs sesudah; perbaikan sah bila turun dan tidak ada korban baru.
- Catat pipeline id, job id, dan baris log (3 baris) sebelum menyebut selesai.

## Rujukan

- `references/ci-kasus-gagal.md` — pola log khas per sebab dan cara membedakannya.
- `provenance.md` — sumber (gitlab-ci-handbook) beserta SHA dan perubahan.

## Sumber diperiksa

- `https://docs.gitlab.com/ci/jobs/job_troubleshooting/` — `rules: changes` benar pada branch/tag baru dan pipeline terjadwal; slash di ujung variabel menjadi `//` (dibuka 2026-12-21).
- `https://docs.gitlab.com/ci/jobs/job_rules/` — urutan evaluasi `rules`: berhenti di kecocokan pertama, keputusan include/exclude (dibuka 2026-12-21).
- `https://mergebell.app/blog/gitlab-ci-exit-code-137` — exit 137 = 128+9 SIGKILL, umumnya OOM pada runner (dibuka 2026-12-21).
