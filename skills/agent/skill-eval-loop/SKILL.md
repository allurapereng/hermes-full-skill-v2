---
name: skill-eval-loop
description: "Use when telemetry and gates promote skills reliably."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Skill Eval Loop (telemetri → gerbang → promote/rollback)

## When to Use

- Saat operator minta agent "belajar sendiri", menaikkan skill otomatis, atau mengeluh skill
  menumpuk tanpa mutu. Aturan inti: **yang memperbanyak skill bukan generator, tapi gerbang
  evaluasi**. Tanpa gerbang, kandidat sampah menang dan agent makin lambat.
- Saat loop sudah berjalan tetapi kandidat selalu skor 0, verdict promot/rollback tidak konsisten,
  atau laporan hanya mencetak biaya lalu berhenti.
- Saat perlu mengubah `PASS_MIN`, `MARGIN`, `cap` promote, golden set, atau jadwal `cycle.sh`.
- Bukan untuk: sekali menulis skill baru secara manual (pakai `hermes-skill-creator`); menilai
  kualitas skill manusia tanpa telemetri; menambah skill dari repo eksternal (pakai
  `skill-library-upgrade`).

## Bentuk yang wajib ada

Enam komponen, semuanya di satu direktori kerja (`~/.hermes/loop/`):

1. `telemetry.py` — catat tiap tugas: teks tugas, sig hash, ok/gagal, token, langkah, galat. CLI **dan** impor.
2. `mine.py` — klaster kegagalan 7 hari (min. 3 gagal), lewati slug yang sudah ada di skills maupun staging.
3. `synth.py` — tulis kandidat **hanya** ke `skills_staging/`, tidak pernah langsung ke `skills/`.
4. `evaluate.py` — uji kandidat pada set golden tetap vs baseline, lulus hanya bila `cand >= PASS_MIN` **dan** `cand >= base + MARGIN`.
5. `promote.py` + `rollback.py` — promote berversi + backup + cap harian; rollback mencabut yang memperburuk dalam 24 jam.
6. `cycle.sh` + timer — satu putaran, saklar STOP, dan guard anggaran harian.

Skema DB minimum: `task(sig,txt,ok,err,...)`, `cand(slug,cluster,base,cand,verdict)`, `promo(slug,ver,rolled)`, `spend(day,usd)`. Selalu simpan **teks tugas**; hanya sig hash membuat golden set tidak bisa dibangun ulang.

## Alur kerja

1. Buat direktori + skema, lalu isi 3–4 tugas nyata (gagal dan sukses) sebagai bibit.
2. Jalankan `mine` → pastikan klaster muncul, baru `synth`.
3. `evaluate` membangun set golden dari teks tugas tersimpan bila berkas golden belum ada; skor juri 0–2 dinormalkan ke 0–1.
4. Promote hanya verdict `promote`; rollback berkala wajib hidup sebelum promote pertama.
5. Laporan berkala ditulis ke berkas **dan** Telegram; laporan tidak boleh memanggil model (biar murah).
6. Ukur ulang sesudah promote: skor golden, jumlah kandidat, dan biaya harian harus terlihat di
   laporan; bila tidak turun setelah beberapa siklus, naikkan MARGIN sebelum menambah generator.

## Langkah

1. Salin skrip acuan dari `/root/.hermes/loop/` (lihat Berkas), jangan tulis ulang dari nol.
2. Isi DB dengan tugas nyata; pastikan `txt` tersimpan (bukan hanya hash).
3. Uji satu putaran manual dengan `bash -n cycle.sh` lalu jalankan tiap tahap terpisah.
4. Pasang `LOOP-STOP` untuk menghentikan loop dengan aman; cek laporan di `reports/`.
5. Pasang timer systemd hanya setelah putaran manual memberi verdict yang masuk akal.

## Perintah nyata

```bash
L=/root/.hermes/loop

# isi & inspeksi DB (sqlite3 CLI tidak wajib ada)
/usr/bin/python3 -c "import sqlite3;c=sqlite3.connect('$L/loop.db');\
print(c.execute('select sig,count(*),sum(1-ok) from task group by sig order by 3 desc limit 5').fetchall())"
/usr/bin/python3 -c "import sqlite3;c=sqlite3.connect('$L/loop.db');\
print(c.execute('select slug,verdict,round(cand,3) from cand order by rowid desc limit 5').fetchall())"

# satu tahap per satu waktu (tanpa flag; konfigurasi lewat env)
cd $L
/usr/bin/python3 ingest.py
/usr/bin/python3 mine.py && jq '.[0]' staging_queue.json
/usr/bin/python3 synth.py
HERMES_LOOP_PASS_MIN=0.55 HERMES_LOOP_MARGIN=0.1 /usr/bin/python3 evaluate.py
/usr/bin/python3 report.py && ls -t reports | head -3
/usr/bin/python3 promote.py
/usr/bin/python3 rollback.py

# kesehatan loop
bash -n $L/cycle.sh
systemctl list-timers --all | grep -i loop
journalctl -u hermes-loop.service -n 40 --no-pager
echo stop > $L/LOOP-STOP        # saklar, bukan kill
```

## Jebakan (pitfall yang mematikan loop)

- **sig hash dan slug adalah dua hal berbeda.** `sig` mengelompokkan tugas; `slug` menamai skill. Menyimpan slug di kolom cluster membuat kandidat tak pernah menemukan goldennya dan skor selalu 0. Simpan `{slug: sig}` di `meta.json` kandidat.
- **Jangan menilai dengan `max_tokens` kecil pada model ber-reasoning.** Balasan jadi string kosong karena jatah habis untuk thinking. Jawaban uji ≥ 800 token, **juri ≥ 200** (64 masih kosong pada model reasoning), dan retry sekali bila jawaban juri kosong.
- **Arah logika guard anggaran mudah terbalik.** Skrip guard keluar `0` bila anggaran HABIS dan `1` bila lanjut; di `cycle.sh` itu berarti `python guard && exit 0` — memakai `|| exit 0` membuat putaran berhenti setiap kali anggaran masih ada (gejala: log cuma mencetak biaya lalu selesai).
- **Sed massal `/usr/bin/python3` bisa menghasilkan `/usr/bin//usr/bin/python3`** bila pola yang diganti sudah absolut. Sesudah penggantian, jalankan `bash -n cycle.sh` dan cek baris interpreter sekali.
- **Kandidat yang ditulis ulang harus dinilai ulang.** Gerbang skip `SELECT 1 FROM cand WHERE slug=?` membuat kandidat hasil synth baru tak pernah diskor. Bandingkan `MAX(ts)` baris `cand` dengan mtime `SKILL.md`; hanya lewati bila baris lebih baru dari berkas.
- **Model sering membungkus JSON kandidat dengan fence atau memotongnya.** Strip fence, ambil `{...}`, dan retry satu kali dengan instruksi "balas satu baris JSON, body maksimal 40 baris"; baru menyerah setelah dua percobaan.
- **Generator `*(…) or [...]` bukan sintaks Python** di dalam literal list — bangun laporan dengan `list +=` lalu `or ['- tidak ada']`.
- **`python3` bisa menunjuk venv tanpa PyYAML.** Skrip loop dipanggil dengan `/usr/bin/python3`, dan modul pembaca config menambahkan `/usr/lib/python3/dist-packages` sebagai fallback.
- **Jangan promote tanpa rollback hidup.** Gate yang longgar tanpa pencabutan hanya memindahkan sampah dari staging ke produksi.
- **Golden set tidak bisa digantikan loop.** Minimal 8 tugas asli per domain; tanpa itu pengukurannya kosong dan semua kandidat tampak sama.

## Batas realistis

Service `Type=oneshot` yang selesai cepat **bukan bukti langkahnya berjalan**: `Deactivated successfully` juga muncul saat skrip langsung `exit`. Periksa `journalctl -u <unit>` untuk baris tahapan (laporan, klaster, verdict), bukan hanya status unit.

PASS_MIN hanya boleh punya satu sumber. Bila unit systemd memasang `Environment=HERMES_LOOP_PASS_MIN`, ubah juga nilai bawaan di `evaluate.py` — dua nilai berbeda membuat uji manual dan uji terjadwal memberi verdict berbeda untuk kandidat yang sama (default 0,55 dengan MARGIN 0,1 sudah memadai untuk golden yang dibangun otomatis).

Skill hasil model tanpa contoh nyata dangkal. Loop hanya sebaik golden set-nya: kalau angka tidak turun sesudah beberapa siklus, naikkan MARGIN (0,1 → 0,2) sebelum menambah generator.

## Berkas

Skrip acuan yang sudah terbukti berjalan ada di `/root/.hermes/loop/` (`mine.py`, `synth.py`, `evaluate.py`, `promote.py`, `rollback.py`, `report.py`, `cycle.sh`; pencatatan telemetri di mesin ini ada di `ingest.py`, bukan `telemetry.py`). Salin, jangan tulis ulang dari nol. Direktori ini juga memuat `ingest.py`, `lib.py`, `loop.db`, `golden/`, `skills_staging/`, `skills_archive/`, dan `reports/`; `cycle.sh` memanggil `ingest.py` dan `report.py` sebelum `mine/synth/evaluate/promote/rollback`.

## Sumber

- https://github.com/jon-devlapaz/skill-eval-loop
- https://arxiv.org/abs/2305.16291 (Voyager: iterated skill acquisition)
- https://arxiv.org/abs/2303.11366 (Reflexion: verbal feedback loop)
- https://github.com/EleutherAI/lm-evaluation-harness

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Jalankan `mine.py` dua kali berturut-turut: `staging_queue.json` harus stabil (slug yang sudah
  ada tidak muncul ulang).
- Periksa `journalctl -u hermes-loop.service` memuat baris tahapan, bukan hanya
  `Deactivated successfully`.
