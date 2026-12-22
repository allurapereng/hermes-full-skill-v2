---
name: cron-doctor
description: Use when a 5-field cron expression is parsed or debugged.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [cron, scheduler, crontab, kubernetes-cronjob, github-actions]
triggers:
  - "user writes, edits, reviews, or deploys a cron expression"
  - "debug a job that didn't fire or fired at the wrong time"
  - "explain what a cron expression means, next runs, or fires per year"
dependencies: [node]
metadata:
  hermes:
    category: software-development
    tags: [cron, scheduler, devops]
    related_skills: [pm2-bot-ecosystem, gitlab-ci-patterns]
---

# Cron doctor

Cron gagalnya **senyap**: ekspresi valid tetapi tidak pernah jalan, atau jalan
jauh lebih sering dari niat. Skill ini mendeteksi lima death-trap sebelum production,
dengan engine zero-dependency `scripts/cron-engine.js`.

## When to use

- User **menulis, mengedit, me-review, atau men-deploy** cron expression — crontab, Kubernetes `CronJob`, GitHub Actions `schedule`, Airflow DAG, Celery beat, systemd timer.
- Debug job yang **"didn't fire"** atau **"fired at the wrong time"**.
- User bertanya **"what does this cron expression mean?"**, **"when will this run next?"**, **"how often per year?"**.
- Review CI/CD pipeline atau config infra yang punya field `schedule`.
- User menempel 5-field cron dan minta sanity check.

Bukan untuk: jadwal systemd `OnCalendar` (dialect beda, bukan 5-field cron); Quartz 6/7-field dengan detik/tahun; masalah container/entrypoint saat job jalan → `docker-expert`; validasi `CronJob` manifest menyeluruh → `kubernetes-deployment`.

## Alur

1. **Parse** — 5 field: minute 0–59, hour 0–23, day-of-month 1–31, month 1–12 (JAN–DEC), day-of-week 0–7 (0 dan 7 = Sunday; SUN–SAT).
2. **Describe** — sebut apa yang user *kira* vs apa yang *sebenarnya*, eksplisit soal OR vs AND untuk dom+dow.
3. **Run the trap checklist** — lima death-trap di bawah, tandai yang kena.
4. **Hitung next runs + annual fire count** — 5 tanggal konkret; selisih 365×/tahun vs 12×/tahun itu ~30× beban/biaya.
5. **Cek scheduler & timezone** — engine memakai timezone lokal proses Node, bukan `CRON_TZ`/`spec.timeZone`; scan maks 600.000 menit (~416 hari) → hasil lebih sedikit = parsial, bukan bukti mustahil.
6. **Konfirmasi di scheduler asli** — `kubectl`/GitHub Actions punya delay/jitter dan aturan sendiri.

Lima death-trap:

1. **Impossible dates** — `0 0 30 2 *` valid tapi tak pernah jalan (Februari tak punya 30). Juga `31` di bulan 30 hari (`4,6,9,11`). Fix: `0 0 28-31 * *` + guard di script, atau `L` bila didukung.
2. **OR-semantics** — `0 0 1,15 * 1` = "tanggal 1, 15, **atau** tiap Senin" (~6×/bulan, bukan ~2×). Bila dom **dan** dow sama-sama dibatasi (bukan `*`), cron pakai OR. Fix: jalankan harian + guard `[ "$(date +\%d)" = "01" -o "$(date +\%d)" = "15" ] && cmd`.
3. **Midnight spike** — semua job di `0 0` berebut resource; stagger (`17 2 * * *`, `43 3 * * *`).
4. **Uneven steps** — `*/7` berarti 0,7,14,...,56 lalu reset → gap 4 menit. Pakai pembagi 60: `*/5`, `*/10`, `*/15`, `*/20`, `*/30`.
5. **Leap-year Feb 29** — `0 0 29 2 *` hanya tahun kabisat; untuk "akhir Februari" jalankan 28 dan 29 + guard next-day-is-March.
   - **Valid syntax does not mean it fires** — validasi sintaks tidak membuktikan eksekusi.

## Perintah kunci

```bash
node scripts/cli.js describe "*/5 * * * *"
node scripts/cli.js validate "0 0 30 2 *"
node scripts/cli.js next "0 9 * * 1-5" 5
```

Keluaran nyata (diuji di VPS ini):

```text
$ node scripts/cli.js validate "0 0 30 2 *"
valid: true
description: At 00:00, on day-of-month 30 in FEB
warnings:
  - No specified day exists in any selected month; this schedule never fires.

$ node scripts/cli.js validate "0 0 1,15 * 1"
valid: true
description: At 00:00, on day-of-month 1 and 15 OR on MON
warnings:
  - Both day-of-month and day-of-week are restricted. Cron uses OR semantics for these fields ...

$ node scripts/cli.js next "*/7 * * * *" 4
+7m   2026-12-21T08:14:00.000Z
+14m  2026-12-21T08:21:00.000Z
+21m  2026-12-21T08:28:00.000Z
+28m  2026-12-21T08:35:00.000Z
```

Programmatic:

```javascript
const { describe, validate, nextRuns, formatNextRuns } = require('./scripts/cron-engine.js');
console.log(describe('0 0 30 2 *').text);
console.log(validate('0 0 1,15 * 1').warnings.map(w => w.message));
console.log(formatNextRuns(nextRuns('0 9 * * 1-5', new Date(), 5), new Date()));
```

Cek scheduler nyata:

```bash
kubectl get cronjob <name> -o jsonpath='{.spec.schedule}{"\n"}{.spec.timeZone}{"\n"}'
systemctl status crond || systemctl status cron
crontab -l | sed -n '1,20p'    # hanya daftar; BUKAN validator
```

## Jebakan

- **`crontab -l` bukan validator** — hanya menampilkan crontab terpasang.
- **Timezone**: Kubernetes pakai timezone controller kecuali `spec.timeZone`; JANGAN taruh `TZ=`/`CRON_TZ` di string schedule (invalid). GitHub Actions memakai UTC + delay.
- **File crontab tanpa newline di akhir** → baris terakhir diabaikan; cek ownership/perm.
- **Daemon mati** → cek `systemctl status crond` sebelum menyalahkan ekspresi.
- **Engine scan 416 hari** → "0 runs" bisa berarti mustahil atau di luar jendela; baca `warnings` vs `observations`.
- **Quartz/systemd** bukan 5-field; `@reboot`, `L`, `#` adalah ekstensi — tandai bila dipakai.
- **Annual count** dihitung pada tahun non-kabisat; Feb 29 di-flag terpisah.
- **OR-semantics + midnight spike** sering muncul bersamaan; perbaiki keduanya.
- Jangan percaya "sudah valid di library" sebagai bukti jalan — bukti = next run di scheduler asli.

## Rujukan

- references/asli.md — penjelasan lengkap 5 trap + presets + limitations
- scripts/cli.js — wrapper (`describe` / `validate` / `next`)
- scripts/cron-engine.js — parser, validator, next-runs (zero dependency)

## Guardrail

- Read-only: engine hanya parse/hitung, tanpa tulis file/jaringan/mutasi.
- Jangan mengubah crontab produksi tanpa menunjukkan diff ke user.
- Selalu sertakan plain-English description + trap checklist; jangan hanya "valid".
- Jangan menyimpulkan "never fires" dari sample <416 hari tanpa membaca warning.

## Kriteria selesai

- [ ] Ekspresi di-parse jadi 5 field dengan rentang tervalidasi.
- [ ] Description yang benar (termasuk OR/AND) diberikan ke user.
- [ ] `node scripts/cli.js validate` dijalankan; warnings disebut semua.
- [ ] 5 next run konkret + perkiraan fire/tahun dihitung.
- [ ] Scheduler & timezone dikonfirmasi (bukan diasumsikan lokal).

## Verifikasi

- `next` 2× → urutan tanggal identik.
- Uji `0 0 30 2 *` → harus muncul warning "never fires"; tanpa warning berarti gate terlalu longgar.

## Sumber

- https://github.com/vixie/cron/blob/master/crontab.5
- https://man7.org/linux/man-pages/man5/crontab.5.html
- https://www.crongen.com/blog/cron-day-of-month-day-of-week
- https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/
