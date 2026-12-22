# Antrean, kuota, dan urutan kirim

Tujuan: kuota (5/bounty/hari UTC, 10/bounty total) tidak dipakai entri kecil saat entri besar menunggu, dan
tidak ada kiriman yang lolos tanpa gate 0 fail. Berlaku untuk semua kelas entri make.fun.

## Prinsip urutan

- Urutkan menurut **hadiah**, bukan menurut kesiapan: $1.000+ → $500 → $100 → mini $5.
- Satu skrip per entri (mis. `tr_kirim.py`, `flight_kirim.py`, `news_kirim.py`) dengan alur yang sama:
  baca `HEAD` → `check --kit . --repo <repo> --transcripts <tar>` → **hanya bila `0 failed`** → `submit` →
  catat `submission_id` + `judul` ke `hasil.jsonl`. Skrip yang sama dipakai manual maupun terjadwal.
- Karena hanya entri terakhir yang dinilai, satu kiriman gagal tidak merusak apa pun, tetapi satu kiriman
  **lemah** menyingkirkan entri terbaik. Tahan entri lama kalau versi baru tidak lebih baik di variabel utama.

## Menahan pengirim otomatis

- Antrean otomatis (`mf-antre`, pabrik entri, kurasi) bisa jalan lebih dulu dari jadwal kita. Sebelum reset
  kuota: kuras antrean dari entri yang **sudah dikirim** dan entri **belum diproduksi** (`check 0/0`), sisakan
  yang benar-benar siap.
- Proses yang di-`pm2 stop` bisa hidup lagi karena watchdog. Di host ini ada dua: `self_repair` (daftar
  `PIPELINE`) dan `jaga_mesin` (daftar `MESIN`). Patch keduanya agar melewati mesin yang ditahan:
  `if nama == "<mesin>" and os.path.exists("<penanda>"): continue`.
- Lepas penanda hanya setelah kiriman besar selesai (mis. di akhir skrip penjadwal), lalu `pm2 start` pengirim.
- Verifikasi setelah **satu siklus penuh** (15 menit), bukan segera setelah `pm2 stop`.

## Bundel dalam jendela kompetisi

```bash
IDS=$(python3 - <<'PY'
import sqlite3
d = sqlite3.connect('/root/.hermes/state.db')
print(' '.join(r[0] for r in d.execute(
    "select id from sessions where cwd like '%<repo>%' and id >= '<YYYYMMDD>_00' order by started_at")))
PY
)
ARGS=""; for i in $IDS; do ARGS="$ARGS --session-id $i"; done
python3 /root/makefun/bundle_pintar.py --repo <repo> --out <tar> --kit <kit> $ARGS
```

- `<YYYYMMDD>_00` = tanggal `opensAt`. Satu sesi sebelum pembukaan membatalkan seluruh bundel
  (`thinking_in_window`) walau semua sesi lain sah.
- Sertakan **semua** sesi dalam jendela (v1, v2, v3, …); hanya membundel sesi terakhir membuat berkas yang
  ditulis sesi lama kehilangan baris authored (entrypoint bisa jatuh ke 0).

## Lima cacat antrean yang wajib diperiksa

Sebelum mempercayai antrean — semuanya pernah lolos dan hampir membakar kuota:

1. **Klaim jumlah di judul vs isi.** Judul berbunyi "Seven Quotes" padahal `POSTS.json` berisi 5. `firewall`
   mencocokkan `\b(one|two|…|ten)\s+(quotes|replies|posts|answers)` dengan panjang daftar; hanya klaim
   eksplisit yang diperiksa, bukan kata biasa seperti "one code".
2. **Repo yang ditunjuk antrean harus repo yang berisi bukti** — bukan repo lama dengan `POSTS.json` kosong.
   Bandingkan `repo` di antrean dengan `repo` yang terakhir lulus `check`.
3. **Commit antrean == HEAD repo.** Beda satu commit = `thinking_reproduces` gagal walau kode benar.
4. **Bundel harus cocok dengan commit itu.** Bundel lama memberi 12/2; bundel baru dari dua sesi penulis → 14/0.
5. **Entri `check 0/0` dengan commit rusak** (mis. `"HEAD\nfat"`) = belum diproduksi. Keluarkan dari antrean;
   biarkan produsen entri mengerjakannya saat bounty buka, lalu gate ulang.

## Sapu sebelum kirim

1. `git -C <repo> status --porcelain` kosong dan `HEAD` = commit yang di-check.
2. `check` 0 fail memakai bundel yang memuat sesi penulis (bundel ulang bila ada sesi baru).
3. `expert_pack.py simulate` ≥75 dan `firewall` LULUS (bila alat tersedia untuk kelas itu).
4. `submit --bundle <tar>` → simpan `submission_id` + claim code.
5. Pantau `status`/`win_rate_micro`; jangan kirim ulang selama status belum `finished`.
