# Jalur mandiri (OAuth sendiri) — bila `gws` tak ada

Selain dua backend di `references/pilih-backend.md`, ada jalur ketiga yang tidak butuh biner luar:
skrip Python bawaan arsip `productivity__google-workspace/scripts/` (`setup.py`, `google_api.py`).
Ia memakai OAuth milik Hermes dan boleh dipakai bila `hatch_gws_cli`/`gws-cli` tidak terpasang.

Shorthand (path arsip bisa berubah — sesuaikan):

```sh
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
```

Skrip tinggal di arsip, bukan di skill ini; jalankan dari sana dan jangan menyalin ulang ke sini.

## Triage sebelum OAuth

1. **Layanan apa?** Email saja → `himalaya` (App Password, 2 menit, tanpa Google Cloud). Email +
   Calendar atau lebih → lanjut, dan batasi `--services` (mis. `email,calendar` atau
   `calendar,drive,sheets,docs`) agar consent hanya meminta yang perlu.
2. **Advanced Protection?** Bila ya, admin Workspace harus mengizinkan client ID OAuth lebih dulu;
   beri tahu dari awal.

## Urutan

1. `$GSETUP --check` → `AUTHENTICATED` berarti selesai.
2. Buat kredensial OAuth di Google Cloud Console (sekali, ~5 menit), unduh JSON.
3. Otorisasi; refresh token disimpan Hermes, bukan diedit tangan.
4. `--revoke` untuk mencabut lalu ulangi bila scope kurang.

## Galat

| Gejala | Tindakan |
|---|---|
| `NOT_AUTHENTICATED` | ulangi langkah otorisasi |
| `REFRESH_FAILED` | token dicabut/kedaluwarsa → revoke lalu ulangi |
| `403 Insufficient Permission` | scope kurang → `--revoke` lalu ulangi dengan scope benar |
| `403 Access Not Configured` | API belum diaktifkan di Cloud Console |
| `ModuleNotFoundError` | `$GSETUP --install-deps`, restart, ulangi |
| Advanced Protection menolak | admin allowlist client ID |

`google_api.py` mempertahankan kontrak JSON lama dan memilih `gws` bila ada; bentuk perintahnya
mengikuti `usage.md` di arsip.
