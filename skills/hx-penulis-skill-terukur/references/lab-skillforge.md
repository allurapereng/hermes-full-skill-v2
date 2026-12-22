# Lab skillforge-a (tanpa docker, tanpa kunci)

Lab ini hanya butuh Python 3 + `pyyaml`; tidak ada kontainer sehingga tidak ada yang perlu dimatikan.

## Susunan

- `/root/.hermes/labs/skillforge-a/`
  - `validasi_kompat.py` — jembatan ke `quick_validate.py` upstream
  - `uji_trigger.py` — penembak pemicu lewat `hermes -z`
  - `draf-<nama>/` — folder kerja skill, `rusak/` untuk kontrol negatif
  - `eval2.json` — contoh set eval format upstream
- Sumber validator: `/root/.hermes/staging/skillforge/sources/anthropics-skills/skills/skill-creator/scripts/quick_validate.py`
  (clone commit `c82f95bc9d46711013adb11f692bcd915f559ce0`).

## Ambang lulus

- pemicu ≥4 dari 5 memilih target;
- prompt mirip 0 dari 3 memilih target;
- validator kompat exit 0 dan kontrol negatif exit 1;
- `yaml_check --berkas` bersih.

## Biaya dan waktu

`hermes -z` satu panggilan ±10–40 detik; 8 panggilan ±3 menit. Tidak ada rate limit jaringan.
Maksimal dua putaran perbaikan deskripsi, lalu ganti nama.

## Bila `hermes` tidak ada

Ganti `tanya()` di `uji_trigger.py` dengan `claude -p` atau `codex exec`; format keluaran tetap satu nama
skill, sehingga skor tetap bisa dihitung.
