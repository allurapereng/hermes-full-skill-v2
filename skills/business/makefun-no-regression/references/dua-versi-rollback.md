# Prosedur A/B: kirim versi baru, pulihkan otomatis kalau turun

Dipakai saat sebuah halaman sudah punya baseline kuat dan operator ingin tetap mencoba satu perubahan,
tapi tidak mau kehilangan posisi kalau percobaannya turun.

## Prinsip

- **A = baseline byte-identik**, bukan "versi lama yang mirip". Dibuktikan `sha256` sama + `diff bbox == None`.
- **B = satu perubahan** yang lolos `scripts/gerbang.py` (kelas `tulis_ulang_elemen`, prediksi > baseline).
- Skor B keluar → dibandingkan ke baseline; kalau lebih rendah, A dikirim tanpa menunggu perintah.
- Final pick dibiarkan di entri terbaik sampai skor B keluar, jadi tidak ada pemulihan yang perlu dikerjakan.

## Menyiapkan A (revert yang bisa dipercaya)

Repo entri make.fun sering hanya meng-commit `main.ts`, `entry.png`, `game/`, dan `.makefun/` —
folder `tools/` (renderer) tidak ikut. Akibatnya `git checkout <commit> -- tools/render.py` gagal
(`pathspec did not match`). Yang benar:

```bash
# 1. simpan PNG versi terbaik SEBELUM mengubah apa pun
git show <commit-terbaik>:entry.png > /tmp/v-baseline.png

# 2. setelah eksperimen, pulihkan halaman lalu buktikan
cp /tmp/v-baseline.png entry.png
python3 -c "from PIL import Image,ImageChops;print(ImageChops.difference(Image.open('/tmp/v-baseline.png').convert('RGB'),Image.open('entry.png').convert('RGB')).getbbox())"
# harus mencetak None
```

Kalau renderer-nya sendiri yang perlu dipulihkan, simpan salinan berkasnya per versi
(mis. `tools/render_v7.py`, `tools/render_v18.py`) SEBELUM menambal — jangan mengandalkan git.

## Variabel yang harus benar di skrip kirim

| Hal | Nilai yang bekerja | Kalau salah |
|---|---|---|
| kit | unduh ulang tiap submit: `curl -sSL https://make.fun/c/<slug>/kit \| tar xz` → folder `<slug>-kit` | `MODULE_NOT_FOUND` / level kit basi |
| session | `--session /root/.hermes/state.db` + `--session-id` per sesi repo | `bundle` menolak: "--session-id picks sessions of a store named with --session" |
| commit | `git rev-parse HEAD`, wajib 40 karakter | `expected the full 40-character sha` |
| bundle | `--bundle file.tar.gz`, bukan `--transcripts` | opsi tidak dikenal |
| judul | `--title "..."` | entri tanpa judul |

Daftar sesi repo untuk bundle:

```bash
python3 -c "import sqlite3;c=sqlite3.connect('file:/root/.hermes/state.db?mode=ro',uri=True);\
print('\n'.join(r[0] for r in c.execute('select id from sessions where cwd like ?',('%<repo>%',))))" > /tmp/sids.txt
```

Catatan: kolom waktu sesi bernama `started_at` (bukan `created_at`), dan membuka `state.db` dari dalam
skrip yang dijalankan gateway bisa diblokir — jalankan query di luar skrip kirim, simpan ke berkas.

## Pemantau

`scripts/pantau_skor.py` — loop PM2 5 menit:

```bash
pm2 start /bin/bash --name pantau-<slug> -- -c 'while true; do python3 scripts/pantau_skor.py ... >> log 2>&1; sleep 300; done'
pm2 save
```

Yang dijaga skrip: hanya satu notifikasi (state `dikabari`), hanya satu rollback (`a_dikirim`),
saklar berhenti berupa berkas, dan berhenti sendiri setelah rollback atau setelah skor B ternyata naik.

## Jebakan

- Endpoint `/api/competitions/<slug>/quota` bisa menjawab `{"success":false,"error":"sign in required"}`
  walau API key valid — jangan jadikan penentu kuota; hitung dari entri yang sudah terkirim.
- Skor di owner view (`/api/submissions/<id>`) berbentuk mikro: `973773` = 97,3773 %.
- Deadline yang jatuh tepat 00:00Z menutup hari bersamaan dengan reset kuota: jangan sisakan percobaan
  penting di menit terakhir.
