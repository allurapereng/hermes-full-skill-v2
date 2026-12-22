## Prasyarat

1. Lima profil sub-agent WAJIB terdaftar. Cek dulu, jangan asumsi:

```bash
python3 ~/.hermes/skills/security/cybersec-hub/scripts/dispatch.py profil
```

Semua harus `OK`. Kalau ada `HILANG`: `hermes profile create <nama> --no-alias --description "<wilayah singkat>"` — profil baru mewarisi config + model dari profil peluncur, jadi tidak perlu menyetel model lagi — lalu tulis `~/.hermes/profiles/<nama>/SOUL.md` (perintah `hermes profile describe <nama> --text "<teks>"`: teks posisional TIDAK diterima, hanya flag `--text`).
2. Otorisasi: sebut satu baris asumsi izin (scope program / "milik operator"). Tanpa itu, mulai pasif.
3. Alat domain opsional — cek ketersediaan sebelum menjanjikan hasil: lihat `references/alat-per-domain.md`.

