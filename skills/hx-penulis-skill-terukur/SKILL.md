---
name: hx-penulis-skill-terukur
description: 'Use when skill baru: tembak pemicu, gerbang mutu.'
version: 1.1.0
author: kurasi-hermes
license: Apache-2.0
category: security
tags: [skill, authoring, evaluator, trigger, lint, hermes]
triggers: ["tulis skill baru dari nol", "ukur deskripsi skill dengan pemicu", "gabung skill kembar jadi satu"]
dependencies: [python3, yaml, skill_lint, yaml_check]
metadata:
  hermes:
    category: security
    tags: [skill, authoring, evaluator, trigger, lint, hermes]
    related_skills: [hermes-skill-creator, skill-library-upgrade]
---

# Skill terukur (kontrak → draf → validasi → tembak → bukti)

Skill yang tidak pernah ditembak adalah tebakan. Prosedur ini memaksa setiap draf melewati empat gerbang
nyata sebelum diakui: YAML sah, spec valid, trigger tepat sasaran, dan bukti tersimpan. Sumber: skill
`skill-creator` Anthropic, ditulis ulang total untuk Hermes (validator upstream menolak frontmatter Hermes,
jadi dipakai jembatan kompatibilitas).

## When to use

- Membuat skill baru dari nol, atau menulis ulang skill impor supaya patuh format Hermes.
- Menggabungkan beberapa skill kembar jadi satu skill router (lihat bagian Konsolidasi).
- Deskripsi skill lama sering salah pilih dan perlu diukur ulang dengan prompt pemicu.
- Sebelum menyerahkan skill ke pustaka bersama (butuh bukti lulus, bukan klaim).

Bukan untuk: mengedit isi skill yang sudah lulus tanpa mengubah pemicu (cukup `patch`), atau memaketkan
skill pihak ketiga tanpa menulis ulang (`skill-porter`).

## Prasyarat

- Folder kerja di luar pustaka: `/root/.hermes/labs/<lab>/draf-<nama>/`.
- `yaml_check.py` dan `skill_lint.py` ada di `/root/bugbounty/tools/`.
- `validasi_kompat.py` dan `uji_trigger.py` dari lab ini sudah disalin ke folder kerja.
- Tahu satu pekerjaan yang skill ini selesaikan dan tiga frasa yang biasa dipakai operator.

## Prosedur

1. Cari benturan sebelum menulis — skill kembar membuat routing ragu:
```bash
grep -ril "kata-kunci-utama" /root/.hermes/skills --include=SKILL.md | head
python3 /root/bugbounty/tools/skill_lint.py --benturan | head
```
2. Tulis kontrak ke `kontrak.md`: satu pekerjaan, 5 pemicu, 3 prompt mirip yang TIDAK boleh memilih skill ini,
   dan satu kontrol negatif (input yang seharusnya ditolak).
3. Susun `SKILL.md` dengan urutan baku: When to use → Prasyarat → Prosedur → Kriteria bukti → Jebakan →
   Verifikasi → Rujukan. Deskripsi satu baris, ≤58 karakter, berkutip tunggal, diawali `Use when`, diakhiri titik.
4. Validasi YAML berkas itu saja:
```bash
python3 /root/bugbounty/tools/yaml_check.py --berkas draf-<nama>/SKILL.md
```
5. Jalankan validator spec. Penolakan mentah karena `vendor/version/author` adalah normal; yang wajib lulus
   adalah jalur kompat:
```bash
V=/root/.hermes/staging/skillforge/sources/anthropics-skills/skills/skill-creator/scripts/quick_validate.py
python3 scripts/validasi_kompat.py --validator "$V" draf-<nama>     # harus: Skill is valid!
```
6. Tembak pemicu. Tulis `pemicu.txt` (5 baris) dan `mirip.txt` (3 baris), lalu:
```bash
python3 scripts/uji_trigger.py --target <nama-skill> --pemicu pemicu.txt --mirip mirip.txt
```
7. Bila skor < 4/5 atau ada prompt mirip yang terpilih: ubah kata kerja + objek di deskripsi, ulangi langkah
   4–6. Maksimal dua putaran; masih gagal → ganti nama skill, bukan menambah kata kunci.
8. Kontrol negatif wajib: rusak nama menjadi `Hx_Nama_Skill`, validator harus menolak kebab-case:
```bash
mkdir -p rusak && sed 's/^name: .*/name: Hx_Nama_Skill/' draf-<nama>/SKILL.md > rusak/SKILL.md
python3 scripts/validasi_kompat.py --validator "$V" rusak        # harus exit 1
```
9. Simpan bukti: 3 baris keluaran asli (yaml, kompat, skor tembak) + sha256 `SKILL.md` + waktu ISO ke
   `verification.md`; tulis `provenance.md` dengan URL verbatim, SHA sumber, lisensi, dan daftar perubahan.
10. Paket bila akan dibagikan (validator + zip, bukan ubah isi):
```bash
cd /root/.hermes/staging/skillforge/sources/anthropics-skills/skills/skill-creator
python3 -m scripts.package_skill /root/.hermes/labs/<lab>/draf-<nama>
```

## Kriteria bukti

- `yaml_check --berkas` mencetak `valid` dan tidak ada baris `GAGAL`.
- `validasi_kompat.py` mencetak `Skill is valid!` (exit 0) DAN kontrol negatif exit 1.
- `uji_trigger.py` mencetak `SKOR pemicu >=4/5 · mirip-bersih 3/3` dan exit 0.
- `verification.md` memuat tiga baris keluaran nyata; `provenance.md` memuat URL verbatim + SHA + lisensi.
- `skill_lint.py --laporan` tidak menyebut nama skill ini.

## Konsolidasi (merge) skill kembar

Menggabung N skill jadi satu gagal paling sering bukan di isi, tapi di urutan commit dan di nama. Alur yang terbukti:

1. Tulis `parity.csv` lebih dulu: satu baris per kapabilitas tiap sumber, kolom tujuan wajib berisi nomor langkah, berkas di `references/`, atau `DROPPED` + alasan. Baris tanpa tujuan = merge batal.
2. **Arsipkan sumber keluar dari pustaka dulu** — pindahkan dan tulis `MANIFEST.json` (path relatif, byte, sha256 per berkas) + `restore.sh` pada langkah yang SAMA, lalu cocokkan hitungan: jumlah folder yang dipindah = jumlah entri manifest. Arsip tanpa manifest adalah kehilangan senyap; jangan menunda manifest "nanti" karena sesi bisa terputus setelah `mv`. Baru setelah itu jalankan uji tembak. Menguji sambil sumber masih terpasang membuat router memilih nama lama dan skor jatuh palsu (pernah 5/15 padahal isinya benar).
3. Arsip harus **di luar** `SKILLS_DIR` (mis. `~/.hermes/skills-arsip/merge-<stamp>/`). Folder arsip di dalam pustaka tetap terindeks loader, jadi nama lama terus menang dan seluruh tujuan merge hilang.
4. Deskripsi hasil merge harus menyebut nama alat/sinonim konkret (`codex, agy, pi, oz`), bukan hanya kata kerja umum. Deskripsi yang hanya menyebut satu alat membuat pemicu alat lain lepas; sebaliknya deskripsi terlalu lebar memicu prompt mirip — ukur dengan `uji_trigger.py` dan perbaiki sekali. **Deskripsi yang diperluas dengan kata tema tetangga bisa menurunkan skor secara drastis** (8/10 → 1/5 saat "maskot, index, logo" diganti "ilustrasi"): kata baru menarik skill produksi, bukan skill arah. Simpan deskripsi lama, ukur, kembalikan bila turun.
5. Gagal setelah satu perbaikan → pulihkan dari manifest, tandai klaster `MERGE-ROLLBACK`, jangan ulangi di sesi yang sama.
6. Klaster >20 sumber dengan kelompok tujuan berbeda: jangan dipaksa satu router datar. Buat **tabel pemilihan kelompok** di SKILL.md (tanda awal → kelompok → berkas), isi setiap jalur dipindah ke `references/<kelompok>.md` (potong per jalur agar total ≤55%), dan sajikan aturan "satu jalur satu waktu".
7. Setelah klaster utama diarsipkan, tembak ulang akan menunjuk **kembar tema di luar klaster** — nama berbeda, isi sama (`apk-reverse`, `radare2`, `firmware-pentest`, `taste-frontend`, `reverse-browser-automation`). Itu bukan kegagalan router tetapi daftar kerja lanjutan: cari dengan `grep -ril "<kata kunci tema>" . --include=SKILL.md`, gabungkan body-nya ke `references/lama-<slug>.md`, arsipkan ke folder `merge-*-kembar*` ber-manifest. Ulangi tembak setelah itu; tanpa langkah ini skor mentok di bawah ambang meski klaster utama sudah benar.

Ambang merge lebih longgar dari skill baru (≥80% pemicu, 0 mirip) karena satu wajah mewakili banyak alat, tetapi token hasil wajib ≤55% total sumber — kelebihan dipindah ke `references/`.

**Kalau paritas tetap gagal karena pesaing memang lebih spesifik, jangan dipaksa dan jangan diklaim lulus.** Klaster dengan lebih dari tiga tujuan berbeda (mis. biner + riset + docs + TDD) tidak bisa menang dari skill yang satu tujuan: model akan selalu memilih `ida-reverse`, `code-wiki`, `xlsx`, `reportlab-security-pdf`. Untuk kasus itu tulis di `verification.md`: `PARITAS GAGAL — status INDEKS`, sebutkan pesaing per prompt, dan tambahkan di SKILL.md pemetaan jenis tugas → skill mesin yang harus dipanggil. Skill mesin (xlsx/docx/pptx/pdf) TIDAK diarsipkan hanya karena ada router.

## Jebakan

- **Setiap perubahan deskripsi wajib diikuti tembak ulang, dan hasil yang turun harus di-revert.** Menambah kata yang terdengar relevan bisa menurunkan pemicu secara drastis — mengganti deskripsi `arah Taste: poster, foto, maskot, index, logo` menjadi `arah visual: poster, foto, ilustrasi, logo` menjatuhkan skor dari 8/10 ke 1/5 karena kata baru menarik skill produksi gambar. Simpan deskripsi lama sebelum menyunting, ukur, dan kembalikan bila skor turun; catat percobaan yang gagal di `verification.md` supaya tidak diulang.
- **Prompt uji harus kalimat TUGAS, bukan nama skill sumber.** Prompt berbentuk nama (`"pwn chain"`, `"apk reverse"`, `"docs generator"`) mengukur memori model tentang nama, bukan routing: jawabannya nama skill lama yang sudah diarsipkan atau nama karangan, dan skornya jatuh palsu (2/13 → 9/11 hanya karena prompt diubah jadi kalimat tugas). Turunkan prompt dari deskripsi sumber (`Use when …` → kalimat tanpa prefiks), jangan dari nama berkasnya.
- Prompt uji juga butuh prefiks domain aslinya (`CTF: …`, `delegasi kode: …`). Tanpa prefiks, prompt mengukur kemampuan umum dan skill umum yang lebih spesifik selalu menang.
- **Jawaban yang menyebut skill yang TIDAK ADA di disk adalah halusinasi nama, bukan cache indeks basi.** Sebelum menyegarkan apa pun, periksa `~/.hermes/skills-index.md` untuk nama itu: tidak ada di sana + tidak ada folder = model mengarang. Obatnya dua: prompt jadi kalimat tugas, dan deskripsi hasil menyebut nama alat/kelompok konkret. Menyegarkan indeks atau mengubah config tidak menolong.
- Satu panggilan `hermes -z` yang menggantung membatalkan seluruh batch kalau tidak ditangkap. Bungkus tiap prompt dengan try/except ber-timeout 200 s, tandai `<timeout>`, konkurensi ≤8, dan **ulang hanya yang kosong** — skor akhir dihitung setelah putaran ulang.
- Uji tembak sebelum sumber diarsipkan = skor palsu rendah; router memilih skill lama yang masih terpasang.
- `_archive` di dalam `SKILLS_DIR` tidak menyembunyikan skill dari router — pindahkan ke `skills-arsip/`.
- Baris `parity.csv` dibiarkan tanpa tujuan hanya karena "isinya mirip" — itu cara merge diam-diam membuang fungsi.
- `run_eval.py` upstream memanggil biner `claude`; di VPS ini tidak ada, dan skripnya tetap **exit 0**
  dengan `trigger_rate 0.0` — prompt "mirip" jadi lulus palsu. Selalu cek `summary.passed`, jangan exit code.
- `run_eval.py` impor `scripts.utils`, jadi harus `python3 -m scripts.run_eval` dari folder skill-creator;
  `python3 scripts/run_eval.py` gagal `ModuleNotFoundError`.
- Validator upstream membuang `vendor/version/author`; jangan hapus dari berkas asli, cukup lewat jembatan.
- Deskripsi panjang (>60) dipotong lint dan kehilangan kata kerja pemicu; tulis ≤58 sejak awal.
- `package_skill.py` menyalin seluruh folder — buang `rusak/`, `eval/`, dan berkas uji sebelum memaketkan.
- Hanya **name + description** yang dimuat saat startup; seluruh isi SKILL.md dibaca belakangan. Jadi deskripsi adalah satu-satunya sinyal routing — kata kerja + objek konkret harus ada di situ, bukan di body.
- Skill upstream (`skill-creator` Anthropic) memakai loop eval: draf → jalankan prompt uji dengan/tanpa skill → bandingkan kualitatif + kuantitatif → tulis ulang. Validator upstream menolak frontmatter Hermes; jalur lulus ada di `validasi_kompat.py`, bukan di validator mentah.
- Dokumen authoring menekankan "concise is key": token body bersaing dengan konteks percakapan; contoh panjang lebih baik pindah ke `references/` daripada menambah paragraf.

## Gate wajib bentuk (gagal satu = tolak)

- Hitung populasi pustaka dengan `find . -name SKILL.md | wc -l`, bukan dari angka laporan `skill_lint` — lint membaca kedalaman glob yang berbeda, jadi angkanya menyimpang setelah merge/arsip dan membuat "1128 skill" terlihat sehat padahal populasi nyata berbeda.
- Sapu SELURUH pustaka dulu, jangan hanya skill baru:
```bash
cd /root/.hermes/skills && python3 -c "import glob,re;f=glob.glob('**/SKILL.md',recursive=True);m=[p for p in f if not re.search(r'(?im)^##+\s*(when to use|kapan dipakai)',open(p,errors='replace').read())];print(len(m));open('/tmp/miss','w').write('\n'.join(m))"
```
- Tambal yang hilang dari deskripsi skill itu sendiri (≥2 butir pemicu + `Bukan untuk:`), lalu sapu ulang sampai 0.
- Baris `Bukan untuk:` harus menyebut SKILL LAIN yang mengambil alih, bukan boilerplate ("tugas di luar cakupan"). Boilerplate membuat gate hijau tetapi router tidak belajar apa pun — 873 skill yang ditambal seragam tetap salah rute seperti sebelumnya.
- Tiga cacat yang paling sering lolos dan tambalannya: deskripsi 59–60 karakter (potong di batas kata + titik), bagian `## Verifikasi` hilang (tambah 3 butir: ulangi, kontrol negatif, simpan bukti), `verification.md` tidak ada (jalankan tembak dulu, jangan tulis dari ingatan).
- `## When to use` wajib ada, berisi ≥2 butir pemicu nyata dan satu baris `Bukan untuk: …`.
- Skill tanpa bagian itu dianggap pajangan dan gate menandainya `bagian:when-to-use`.
- Deskripsi ≤58 karakter, satu baris, berkutip, diawali `Use when`, diakhiri titik.
- Uji tembak 5 pemicu ≥4 dan 3 mirip 0 sebelum dianggap selesai.

## Verifikasi

- Ulangi `yaml_check --berkas` pada hasil akhir; harus tetap bersih setelah semua suntingan.
- Jalankan tembak dua kali berturut-turut; selisih skor >1 berarti deskripsi tidak stabil.
- Kontrol negatif nama rusak harus ditolak; bila lolos, validator tidak benar-benar dipanggil.
- Pastikan `verification.md` berisi keluaran yang bisa dicocokkan ulang, bukan ringkasan.

## Rujukan

- `references/dorks.md` — pola grep pencari skill kembar dan deskripsi lemah.
- `references/lab-skillforge.md` — susunan lab, berkas bantu, dan ambang lulus.
- `provenance.md` — sumber, SHA, lisensi Apache-2.0, dan perubahan.

## Sumber diperiksa

- `https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md` — alur skill-creator: draf, prompt uji, eval-viewer, tulis ulang berbasis feedback (dibuka 2026-12-21).
- `https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices` — hanya metadata (name+description) dimuat di startup, body dibaca saat relevan (dibuka 2026-12-21).
- `https://github.com/addyosmani/agent-skills/blob/main/evals/README.md` — contoh harness eval skill (hasil pencarian 2026-12-21).
