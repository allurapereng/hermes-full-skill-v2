# Alur (urut — jangan lompat ke zip)

## Alur (urut — jangan lompat ke zip)

### 1. Ukur dulu, baru putuskan

```bash
df -h /; du -sh -x /*; du -sh -x /root/*          # sekali jalan, satu perintah
du -sh -x /root/.hermes/* | sort -h | tail -15    # turun ke folder terberat
```

Keputusan masuk/buang diambil dari ANGKA ini, bukan tebakan. Contoh bentuk temuan yang biasa muncul di VPS bot:
`.cache` (browser headless) 2,7G · `.hermes/tools/*-linux-x64` 1,6G · `.hermes/installs` 751M ·
`.hermes/hermes-agent` 922M · `<proyek>/.venv` 402M · `data/index.db` 106M · `lab/data/*.jsonl` 56M.

### 2. Klasifikasi 2 golongan

| Golongan | Contoh | Aksi |
|---|---|---|
| **DATA / IDENTITAS** | kode bot, `config/`, `.env`, `data/`, DB/dataset milik operator, `skills/`, `memories/`, `SOUL.md`, `config.yaml`, `/etc`, `~/.pm2/dump.pm2`, cron | **MASUK** |
| **RUNTIME / CACHE** | binari hasil install, `.venv`, `cache/`, `logs/`, browser headless, `installs/`, sumber yang bisa di-clone | **BUANG** + catat perintah pasang ulang di manifest |

Jangan buang seluruh `.hermes/tools/` — isinya CAMPURAN: binari runtime (`python-*`, `node-*`, `ffmpeg-*`,
`chromium-*`, `*-linux-x64`) yang harus dibuang, plus skrip custom (`manual_review.py`, `drainer-*`,
`bug-report-study/`, `out/`) yang WAJIB masuk.

### 3. Manifest ditulis KE DALAM zip

Backup tanpa manifest = arsip mati. Empat file di root arsip:
`MANIFEST-<nama>.txt` (daftar masuk + buang + perintah bangun ulang), `dpkg-selections.txt`,
`requirements-lock.txt` (`./.venv/bin/pip freeze`), `layanan-dan-cron.txt` (`ss -tlnp`, `crontab -l`, ringkas `pm2 jlist`).
Script di bawah menghasilkan keempatnya otomatis.

### 4. Build

```bash
OUT=/root/<nama-yang-diminta-operator>.zip bash scripts/backup-vps-zip.sh
# kalau ada folder data mentah berat yang sengaja dilewat:
OUT=/root/x.zip EXTRA_EXCLUDE="root/lab/data/*" bash scripts/backup-vps-zip.sh
```

Script: `scripts/backup-vps-zip.sh` (parametrik `OUT`, `EXTRA_EXCLUDE`; masuk = seluruh `/root` minus `.cache`/`.npm`, + `/etc`, + cron, + manifest).

### 5. Verifikasi — WAJIB, jangan lapor sebelum ini

```bash
unzip -t <file>.zip | tail -2                     # "No errors detected"
unzip -l <file>.zip | grep -c <file-kunci>        # file kunci ADA (kode, config, .env, DB akun)
unzip -l <file>.zip | grep -c '<runtime-berat>'   # harus 0 (tidak ikut)
chmod 600 <file>.zip; sha256sum <file>.zip
```

Tiga pemeriksaan berbeda: **arsip sehat** (`unzip -t`), **tidak kosong dari data penting**, dan **benar-benar bersih dari runtime berat**. Satu saja tidak cukup.

### 6. Serahkan + aturan ukuran

**Telegram Bot API mentok 50 MB per file** — zip di atas itu TIDAK bisa dikirim ke chat, jangan coba-coba.
Serahkan dengan perintah unduh + tawarkan pecah:

```bash
scp root@<ip-vps>:/root/<file>.zip .        # dari PC operator
split -b 38M <file>.zip <file>.zip.part-     # opsi kirim via Telegram (operator gabung ulang)
```

