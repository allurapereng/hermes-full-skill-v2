---
name: pipeline-self-repair
description: 'Use when pipeline berulang gagal dan perlu auto-heal.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, pipeline, self-healing, pm2, cron, observability]
triggers:
  - pipeline gagal berulang
  - auto-heal
  - self repair
  - pm2 errored
  - failure ledger
dependencies:
  - python>=3.10
  - pm2
  - cron
metadata:
  hermes:
    category: devops
---

# Pipeline self-repair — gagal sekali, jangan gagal dua kali

Loop untuk pipeline yang berjalan sendiri (PM2/cron, banyak mesin, saling menulis berkas): deteksi,
perbaiki **hanya yang aman**, lalu kunci polanya. Implementasi nyata di VPS ini:
`/root/makefun/self_repair.py` (PM2 `self-repair`, siklus 15 menit) dan aturan di
`/hermes-lab/04_hermes_core/self_repair/`.

## When to use

- Beberapa mesin periodik menulis state/antrean dan kegagalannya tidak terlihat di `pm2 list`.
- Muncul kegagalan berulang dengan pola sama (gate, bundle, format, kuota) yang pernah diperbaiki.
- Ingin angka kesehatan pipeline (`health_score`, `repeat_rate`) bukan kesan.
- Butuh ledger kegagalan yang bisa dibaca dan dijadikan aturan baru.

Bukan untuk: CI/CD yang memakai retry otomatis tanpa batas (itu buildkite/GitLab retry), atau
memperbaiki bug kode secara otomatis. Skill ini tidak pernah mengubah source code; untuk itu tulis
usulan dan biarkan manusia memutuskan.

## Langkah kerja

1. **Detect** dari sumber nyata: log kegagalan terstruktur, `pm2 jlist` (`errored`/`stopped`), ledger
   hasil, kecocokan commit/bundle, state basi, disk <10%. Beri `error_id` + sidik pola (hash jenis +
   sumber).
2. **Diagnose**: klasifikasikan A logika · B data/input · C lingkungan · D strategi · E belum jelas;
   severity CRITICAL/HIGH/MED/LOW dengan definisi tertulis (CRITICAL = nilai/pengiriman berhenti).
3. **Fix** hanya dari daftar aksi aman di bawah. Di luar itu → tulis ke `USULAN-*.jsonl`.
4. **Upgrade** wajib: setiap fix menambah satu butir pemeriksaan audit atau satu aturan skill.
5. **Verify** tiga cara: status proses, bukti log/ledger, angka sebelum vs sesudah.
6. **Lock**: pola yang sudah ditutup disimpan; kemunculan berikutnya ditandai REGRESI dan severity
   naik satu tingkat.

## Aksi aman vs terlarang

| Boleh otomatis | Batas |
|---|---|
| restart mesin `errored`/`stopped` | maks 1×/jam per mesin, hanya daftar mesin sendiri |
| pulihkan entri kerja yang hilang dari state | wajib lewat kebijakan penyaringan |
| sinkronkan referensi commit/berkas | hanya bila log verifikasi terakhir bersih |
| keluarkan item dengan artefak rusak/hilang | catat alasannya, jangan hapus diam-diam |

**Tidak pernah otomatis**: mengubah kode/skill, mengirim ke pihak luar, menghapus data pengguna,
mengubah kredensial, menyentuh proses orang lain, atau menaikkan tunnel/jaringan.

## Contoh

Eksekusi aman dengan batas laju (kerangka):

```python
import json, subprocess, time
from pathlib import Path

STATE = Path("/root/makefun/self_repair_state.json")
STOP = Path("/root/makefun/SELF-REPAIR-STOP")
state = json.loads(STATE.read_text()) if STATE.exists() else {"last_restart": {}}

def restart_once(app: str) -> bool:
    if STOP.exists():
        return False
    now = time.time()
    last = state["last_restart"].get(app, 0)
    if now - last < 3600:           # maks 1x/jam
        return False
    subprocess.run(["pm2", "restart", app], check=True)
    state["last_restart"][app] = now
    STATE.write_text(json.dumps(state))
    return True
```

```bash
pm2 jlist | python3 -c 'import json,sys; [print(a["name"], a["pm2_env"]["status"]) for a in json.load(sys.stdin)]'
pm2 logs self-repair --lines 80 --nostream
```

Ledger (satu baris per kejadian):
`error_id | waktu | TYPE | severity | pola | sumber | akar | fix | status`

## Edge case (pitfalls)

- **Restart masker**: PM2 dengan `restart_delay` kecil bisa loop dan menghabiskan kuota; pakai
  `max_restarts` + `exp_backoff_restart_delay` dan catat setiap restart.
- **Status `errored` tanpa proses**: `pm2 list` bisa menampilkan stopped; jangan menyimpulkan sehat
  hanya dari "ada nama di daftar".
- **Penyebab sebenarnya data**: restart berulang pada input rusak tidak akan menolong; hentikan di
  langkah diagnose dan keluarkan item dari antrean dengan alasan.
- **Dua penulis state**: pipeline konkuren dapat saling menimpa; pakai lock berkas atau antrean
  tunggal sebelum "memperbaiki" state.
- **Disk penuh**: prune log/cache hanya setelah memastikan berkas yang dihapus bukan state aktif.
- **Jangan `--cron-restart`**: restart berkala mengirim notifikasi ulang dan menandai `errored`;
  jalankan loop lewat wrapper.
- **CRITICAL palsu**: definisi severity harus tertulis; tanpa itu alarm kelelahan.

## Guardrail

- Batas keras: hanya mesin/daftar milik sendiri, maks 1 restart/jam, dan saklar berhenti
  `SELF-REPAIR-STOP` harus dihormati.
- Jangan pernah menghapus data pengguna atau kredensial; jangan menyentuh proses di luar daftar.
- Semua perubahan non-restart harus berupa usulan tertulis, bukan tindakan.
- Jangan menaikkan severity tanpa bukti ledger; jangan menutup pola tanpa verifikasi tiga cara.

## Kriteria selesai

- [ ] `HEALTH.md` memuat `health_score`, `repeat_rate`, `pola_locked`, `regresi`.
- [ ] Ledger punya entri untuk setiap kegagalan dengan `error_id` dan pola.
- [ ] Setiap fix disertai status/bukti/angka sebelum-sesudah.
- [ ] Tidak ada aksi di luar tabel aksi aman; saklar STOP diuji.

## Sumber

- https://github.com/buildkite/self-healing-pipeline-example (pola diagnosis + usulan fix oleh agen)
- https://arxiv.org/html/2608.01955v1 (arsitektur self-healing: policy check, approval, controlled remediation)
- https://pm2.keymetrics.io/docs/usage/application-declaration/ (ekosistem PM2, restart/env)

## Referensi

- `references/pitfall-yang-mahal.md`
- Implementasi lokal: `/root/makefun/self_repair.py`, `/hermes-lab/04_hermes_core/self_repair/`
