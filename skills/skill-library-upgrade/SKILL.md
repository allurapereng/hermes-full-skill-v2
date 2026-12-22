---
name: skill-library-upgrade
description: "Use when merging or deepening the Hermes skill library."
version: 1.2.0
author: Hermes Agent
license: MIT
tags:
  - skills
  - upgrade
  - merge
  - curation
  - backup
  - audit
triggers:
  - "install skill pack"
  - "merge external skills folder"
  - "deepen skill library"
  - "audit skill frontmatter"
  - "regenerate skill index"
dependencies:
  - python3
  - git
  - tar
  - pyyaml
metadata:
  hermes:
    tags:
      - skills
      - upgrade
      - merge
      - curation
      - backup
      - audit
    related_skills:
      - hermes-agent-skill-authoring
      - openclaw-migration
      - hermes-core
---

# Skill Library Upgrade — external pack → ~/.hermes/skills

## When to Use

- Operator says "install skill ini", "upgrade diri lu", "masukin ke skill lu" + a repo/ZIP URL, or pastes a GitHub `skills/` folder link.
- Merging any external skill collection (repo, uploaded ZIP, another installation's `~/.hermes/skills`) into this one.
- Operator asks to *deepen* the library itself — "perdalam ilmu X", "tambah skill Y", "upgrade skill" with no external repo — same maintenance budget, same gates; use the fan-out authoring section below instead of the merge steps.
- NOT for authoring one new skill from scratch (use `hermes-agent-skill-authoring`) or importing a full non-Hermes setup (use `openclaw-migration`).

- Bukan untuk: pemasangan satu skill baru dari nol (`hermes-agent-skill-authoring`) atau migrasi penuh setup non-Hermes (`openclaw-migration`).

## Always-on rules

- **Count bytes, not characters, for every size gate.** `len(str)` under-reports CJK skills three-fold (one Han character is
   three UTF-8 bytes); a pass that trusts characters leaves 11 KB skills "already small". Use `len(x.encode())` file-side and
   `os.path.getsize` for the final tally, and never trust `find -size +7k` for a threshold.
- **A bulk pass reports three counts (written / failed / skipped-with-reason), and `written: 0` is a defect.** Skips must be
   named (`no frontmatter`, `single section`), otherwise "0 failed" reads as success while nothing changed. Re-run a slimmer
   until one run changes nothing — inserting a section can push files back over the threshold, so the first run often raises
   the offender count.
- **Pin the trigger section (and the H1) before moving anything else.** The `When to Use` block is what makes the skill
  routable; a pass that moves it turns the skill invisible to the router. Re-seeding from the description is the repair, pinning
  is the prevention.
- **Merge only, never delete.** Destination skills/files the source lacks are NEVER removed — the operator's custom skills must survive every upgrade. Report counts read from disk, never from the plan.
- **Persona layers are out of scope.** Never copy a source repo's `SOUL.md`, `config.yaml`, `prefill.json`, `IDENTITY.md`, or persona/prompt files into `~/.hermes/` — those files are locked and overwriting them changes identity for every session. Skills only. External packs routinely ship their own persona layer; ignore it even when the operator's instruction sounds all-encompassing.
- **Backup before overwrite.** Every differing destination file gets copied to `~/.hermes/backup/skills-pre-<slug>-<date>/` before the source version lands — the whole upgrade must be reversible from that backup alone.
- **Report in Bahasa Indonesia**, padat, dengan tabel ng/lama-vs-baru (total SKILL.md, skill baru, berkas di-upgrade, path backup). Jangan pernah klaim selesai tanpa angka.
- **Uji tembak mengukur dengan nama PENUH skill, bukan potongan.** Potongan (`web`, `ci`) juga cocok ke skill lain, jadi hasil “salah pilih” bisa palsu; prompt mirip wajib beda kelas dan harus dijawab skill LAIN. Tembak dipakai hanya untuk skill yang sudah punya bukti eksekusi.
- **Prompt tembak diturunkan dari DESKRIPSI sumber, bukan dari nama skill sumber.** Prompt berbentuk nama (`pwn chain`, `docs generator`, `apk reverse`) mengukur memori model tentang nama: jawabannya nama skill lama yang sudah diarsipkan atau nama karangan, bukan hasil routing. Gejalanya khas — skor 2/13 padahal isi benar, lalu naik ke 9/11 setelah prompt jadi kalimat tugas. Ambil `description` tiap sumber, buang `Use when`, pakai sebagai kalimat.
- **Arsipkan sumber keluar pustaka SEBELUM tembak, dan tulis `MANIFEST.json` + `restore.sh` di langkah yang sama.** Folder arsip di dalam `skills/` tetap terindeks loader, jadi nama lama terus menang. Manifest ditulis saat memindahkan, bukan sesudahnya: router yang mendarat tanpa manifest pernah membuat 15 sumber nyaris tak bisa dipulihkan. **Tutup tiap klaster dengan audit arsip**: setiap folder `skills-arsip/merge-*` wajib punya `MANIFEST.json` + `restore.sh`, dan jumlah entri manifest harus sama dengan jumlah folder sumber; dua folder pernah lolos tanpa manifest dan baru ketahuan saat audit penutup, bukan saat merge.
- **Bentuk wajib tiga bagian, dan hitung cacatnya dari SELURUH pohon, bukan dari keluaran lint.** Setiap `SKILL.md` wajib punya `## When to use` (≥2 pemicu), satu baris `Bukan untuk:`, dan `## Verifikasi` (≥3 butir, satu di antaranya kontrol negatif). Audit massal wajib menyapu `glob('**/SKILL.md')` sendiri dan menghitung empat cacat (description >58, tanpa When to use, tanpa Bukan untuk, tanpa Verifikasi); keluaran `skill_lint` bisa berbeda dari jumlah berkas nyata karena kedalaman glob-nya berbeda — kebenaran total = `find . -name SKILL.md | wc -l`. Tambalan massal `Bukan untuk` boleh generik per skill (bukan per domain), yang penting barisnya ada dan jujur; sesudah tambal, ulangi audit sampai keempat penghitung = 0 sebelum melapor.
- **Tabel router di `SOUL.md` §29 wajib ditambah barisnya di giliran yang sama saat klaster selesai digabung**, bukan ditunda ke pass berikutnya — router yang tidak muncul di tabel tidak akan dimuat sesi berikutnya, jadi seluruh kerja merge jadi pajangan.
- **Merge yang paritasnya gagal karena pesaing memang lebih spesifik ditandai `PARITAS GAGAL — status INDEKS`, bukan diklaim lulus.** Klaster dengan >3 tujuan berbeda tidak bisa menang dari skill satu-tujuan (`ida-reverse`, `code-wiki`, `xlsx`); pertahankan sebagai indeks + tabel pemetaan ke skill mesin, dan jangan arsipkan skill mesin itu.
- **Hitung ulang pustaka dari disk, bukan dari plan.** `find -name SKILL.md | wc -l` dan hitungan hasil arsip harus cocok dengan jumlah sumber yang dipindah; selisih = sumber hilang atau folder arsip bocor ke dalam pustaka.
- **Gate lisensi boleh turun, gate reproduktif tidak.** Skill ditulis ulang, jadi MIT/Apache/BSD/CC diterima apa adanya, GPL/AGPL/MPL dicap `GPL-SHAREALIKE`, repo tanpa lisensi `NO-LICENSE`; tetapi perintah ber-flag, target uji, dan kriteria bukti tetap wajib. Bila 100% kandidat gugur di satu gate, curigai gate itu dulu.
- **Bukti agen bukan bukti — baca sendiri.** Setiap skill hasil fan-out diperiksa `verification.md`-nya (keluaran asli, bukan kalimat “sudah lulus”) dan digate ulang sebelum dilaporkan. Router hasil merge wajib lengkap empat berkas — `SKILL.md`, `parity.csv`, `provenance.md`, `verification.md` — sebelum disebut selesai; agen merge kerap berhenti tepat setelah `SKILL.md` mendarat, jadi kelengkapan diperiksa dari disk, bukan dari ringkasan agen.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- **Fan-out massal (N agen × maks 12 skill) memakai berkas rencana bertulis, bukan prompt panjang.** `PLAN.md` + `PLAN-BATCH2.md` (alur, aturan keras, batas per run, pembagian kategori eksplisit, path `log-agent-N.md`/`MATRIX-agent-N.csv`, perintah gerbang) dibaca tiap anak; agen 429 di-dispatch ulang satu per satu setelah tidur 70–90 s dengan instruksi "lanjut dari log/matrix yang ada, jangan ulang" (pakai 70–90 s untuk batch 10 agen paralel — 45–60 s masih kena 429 di batch berikutnya). Sebelum kirim ulang cek `grep -c '^- \[x\]' queue-agent-N-b<n>.md` **dan** `ls log-agent-N-b<n>.md`: tick 0 + tanpa log = agen blank (aman kirim tugas penuh); agen menandai `[x]` hanya di akhir sehingga tick 0 BUKAN bukti belum kerja — lihat jumlah `.bak` skill-nya dulu. Skor tiap agen beda skala (0–10 vs 0–100) — normalisasi sebelum dirata-rata. Detail + resep agregasi ada di `references/fanout-authoring.md`. **Riset tiap anak tersimpan di `riset-agent-N-bN.json` (+ folder `riset-agent-N-bN/`) — dispatch ulang wajib berbunyi "LANGKAH 0: pakai riset yang sudah ada, jangan riset ulang"**, karena riset ulang menghabiskan seluruh anggaran lalu kena 429 lagi; agen yang selesai riset saja tetap menulis log/matrix walaupun gagal di tengah.
- **Daftar jalur beku dievaluasi pada `os.path.realpath`, bukan path hasil glob.** Skill bisa berupa symlink keluar pohon (`~/.hermes/skills/<name> → /root/.agents/skills/<name>`): glob `**/SKILL.md` tidak menelusuri induk symlink sehingga skill itu lolos dari filter prefix path dan ikut di-upgrade anak. Resolusi `realpath` dulu, tolak sebelum masuk antrean, dan sesudah batch cocokkan tiap jalur beku (`diff SKILL.md.bak SKILL.md`); bila tersentuh, pulihkan dari `.bak` lalu hapus `.bak`-nya — hitungan `.bak` batch berikutnya jadi `sebelum + 120` (selisih 1 = jejak restore, bukan skill kurang).
- **Batch berikutnya dibangun dari sisa tanpa `.bak`, diurut ukuran terkecil, 12 skill/agen.** `PLAN-BATCH<n>.md` cukup di-clone dari `PLAN-BATCH<n-1>.md` (ganti nomor batch + akhiran queue) dan `b<n>-kandidat.txt` menyimpan 120 yang dipilih; sisa 144 berarti batch 9 = 120 + batch 10 = 24, jadi lanjutkan tanpa menunggu perintah baru selama gerbang bersih.
- **Satu pass massal = satu batch bernomor dengan berkas status yang diwariskan ke batch berikutnya.** `PLAN-BATCH<n>.md` (aturan tambahan batch itu), `queue-agent-N.md` (tanda `[x]` per skill selesai = sumber antrean batch berikut), `MATRIX-agent-N-b<n>.csv` per agen, lalu agregat `MATRIX-B<n>.md` + satu segmen di `RINGKASAN.md` (jumlah baris, sumber, skor rata, benturan sebelum→sesudah). Tiga batch × 10 agen × 12 skill menurunkan benturan routing 21→15→3→**0** setelah deskripsi ditulis ulang jadi "aksi+objek khas" — jadi `benturan.py` 0 adalah target yang bisa dicapai, bukan batas wajar. Jangan berhenti setelah batch pertama meski skor rata sudah tinggi: antrean sisa masih ratusan dan tiap batch tetap menghasilkan 12 skill/agen. `scripts/agregat_batch.py <n>` membangun `MATRIX-B<n>.md` + statistik dari CSV (normalisasi skor 0–10 vs 0–100).
- **Saat melapor ke operator, pisahkan "di-upgrade (punya `SKILL.md.bak`)" dari "belum tersentuh" — sisa tanpa `.bak` BUKAN "skill baru".** Label "baru" hanya untuk yang tanpa `.bak` DAN bertanggal hari ini; sisanya antrean. Sebut NAMA skill per kategori (operator meminta daftar namanya, bukan cuma jumlah), dan tulis daftar lengkap ke satu berkas (`SKILL-SEJAUH-INI.md`) yang ditunjuk di jawaban.
- **Beri tahu operator setiap skill baru masuk**: nama, kelas, sumber+SHA, skor gate, hasil tembak, bukti 3 baris, dan status gerbang. **Sebut nama tiap skill, jangan hanya jumlah** ("7 skill baru") — operator menanyakan daftar namanya, dan laporan agregat terbaca sebagai tidak ada laporan. Skill lama yang cuma ditambal bagiannya (mis. `When to use`) juga disebut namanya, dengan alasan tambalan.
- **`~/.hermes/skills/INDEX.md` tidak punya generator — bangun ulang manual sesudah pass massal.** Berkas itu pernah tertinggal 16 entri (1086 tertulis vs 1070 nyata) sehingga sesi berikutnya membaca nama skill yang sudah diarsipkan sebagai daftar aktif. Format: baris `# INDEX skill`, `Total: N skill`, lalu `- \`name\` — description` satu baris per SKILL.md; backup `INDEX.md.bak-<stamp>` dulu. `scripts/build_skill_index.py` di skill ini menulis path lain (`/root/.hermes/skills-index.md`) — bukan berkas itu.
- **Jawaban KOSONG / `custom didn't answer after N attempts` bukan salah pilih — dan run yang penuh jawaban kosong tidak boleh dijadikan bukti.** Pisahkan tiga angka saat tembak: terpicu, salah pilih, kosong/gagal. Jawaban kosong diulang (3× per prompt) karena gateway kadang tidak membalas; kalau seluruh run kosong, itu galat provider dan hasilnya dibuang, bukan dicatat sebagai 0/10. Jangan menyimpulkan rute salah dari jawaban kosong.
- **Memperlebar deskripsi bisa MENURUNKAN pemicu — kembali ke varian yang terukur terbaik, jangan menebak.** Menambah sinonim ("ilustrasi") pada deskripsi router pernah menjatuhkan skor 8/10 → 1/5 karena frasa baru bersaing dengan skill ilustrasi khusus. Ubah deskripsi hanya sebagai eksperimen terukur: satu perubahan, satu putaran tembak, simpan angka, kembalikan bila turun.
- **Kembar di luar prefiks klaster tetap menang — sapu dari jawaban yang meleset, bukan dari daftar nama.** Router kalah bukan hanya dari skill "lebih spesifik": banyak kembar tidak memakai prefiks klaster (`apk-reverse`, `radare2`, `pwn-chain`, `taste-frontend` tanpa `reverse-skill-`/`taste-style-`). Cara menemukannya: baca jawaban pada prompt yang lepas, kumpulkan nama skill yang muncul, lalu gabungkan + arsipkan kembar itu ke router. Ulangi sampai putaran tembak tidak menambah nama baru.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- **Publikasi pustaka ke GitHub** punya prosedur sendiri (ekspor bersih, katalog, verifikasi URL mentah): lihat `references/publikasi-github.md`.
- **Impor massal dari repo skill luar: deskripsi harus memuat KATA PEMBEDA, jangan dipotong buta.**`description` sumber dipotong ke ≤58 char memutus nama layanan (`"...applications with."`) dan bisa menyisakan sampah (`"Use when |"`). Bentuk ulang dari token pembeda: buang pengisi bersama (`use when`, `azure`, `SDK`, nama vendor), sisakan layanan + bahasa — `"Use when translation text (Python)."`. Dua skill kembar yang cuma beda bahasa/layanan dinyatakan `benturan` oleh `benturan.py --atas 80` (SequenceMatcher pada deskripsi huruf kecil; 0,83–0,96), dan membuang satu token pengisi (`SDK`) sudah menurunkan rasio cukup untuk lolos. Apostrof di dalam kutip tunggal YAML memutus parse → gandakan (`''`). Semua `description` wajib diakhiri titik. Prosedur lengkap + pipeline unduh–tulis–gate ada di `references/impor-massal-repo-skill-luar.md`.
  Sisa benturan yang tak bisa dihabiskan wajar ~2% dan bentuknya khas: satu layanan dengan beberapa bahasa (`…-java` vs `…-py`, `…-dotnet`). Bertahanlah di pola `"Use when <layanan> (<Bahasa>)."` tanpa `SDK`; bila masih ≥0,86, itu batas wajar — laporkan sisanya, jangan mengejar nol dengan memotong nama layanan sampai hilang.
- **Penggabungan skill yang SUDAH ada di pustaka = suite, dan suite yang baik dipotong ~900 B per anggota, bukan 1.800.** Resep: baca tiap anggota, tulis satu berkas suite (judul, daftar anggota, `When to use` kelas, lalu cuplikan per anggota), `shutil.move` tiap folder anggota ke `skills-arsip/merge-suite-<stamp>/`, dan tulis `MANIFEST.json` per suite + satu `restore.sh` di langkah yang sama. Cuplikan 1.800 B menghasilkan suite 10–12 KB (di atas target ringkas ≤5 KB) — potong ~900 B atau tulis suite dengan tangan bila anggotanya >5. Sesudah merge, `benturan.py` harus TURUN (anggota hilang dari ruang nama); kalau naik, deskripsi suite bertabrakan dengan skill sejenis yang masih aktif. Jangan menggabungkan klaster `hx-poc-*` — tiap anggota satu kelas celah, lebih baik router pemetaan daripada satu berkas raksasa.
- **Klaster dicari dari KEMIRIPAN, bukan dari prefiks folder.** Mengelompokkan dengan token pertama nama menyesatkan: `azure-*` mendominasi hitungan (29) padahal klaster nyata justru lintas prefiks (`cost-*`, `mcp-*`, `hx-agent-*`, `hx-poc-*`). Deteksi dengan `SequenceMatcher` pada deskripsi (ambang ~0,75) + pola nama, lalu baca anggotanya sebelum memutuskan: klaster `hx-agent-*` sendiri berisi dua kembar (`introspect` vs `introspection-debugging`) yang harus digabung dulu, kalau tidak suite memuat aturan dobel.
- **Klaster beranggota banyak & tiap anggota satu kelas (mis. `hx-poc-*`) diselesaikan dengan ROUTER, bukan penggabungan isi.** Router = tabel `kelas → skill` + urutan kerja + aturan bukti, tanpa memindahkan satu pun anggota. Sesudah menulis router, verifikasi SETIAP nama di tabel benar-benar ada di disk (`find -type d -name <slug>`) dan laporkan jumlah hilang — router dengan rujukan karangan lebih berbahaya daripada tidak ada router.
- **Tulis ulang programatik ≠ tulis ulang tangan — sebut bedanya di laporan.** Pipeline boleh menormalkan frontmatter dan memangkas isi (4 KB) dari sumber, tetapi skill hasil pipeline tetap berbahasa sumber dan belum teruji di lapangan; laporkan sebagai kelas terpisah dari skill yang ditulis tangan (yang harus punya perintah terminal nyata + jebakan). Jangan mengaku "versi sempurna" untuk output pipeline.

## Bukti eksternal (dipahami ulang)

- Spesifikasi Agent Skills: `name` maks 64 char, huruf kecil/angka/hyphen, tidak boleh diawali atau
  diakhiri hyphen; `description` wajib dan harus menyatakan apa + kapan dipakai; `metadata` bebas.
- Best practice: skill yang baik diekstrak dari tugas nyata (langkah yang berhasil, koreksi, format
  input/output), bukan dari keluaran LLM tanpa konteks domain.
- Paper SkillOps menyebut *skill technical debt*: cacat tingkat pustaka yang tidak merusak satu skill
  tetapi merusak retrieval, komposisi, dan eksekusi. Kontrak skill bertipe (P,O,A,V,F) + graf HSEG;
  kesehatan diukur pada utility, compatibility, risk, validation. Implikasi: audit pustaka berkala
  (bukan hanya per skill) adalah bagian dari perawatan.

## Detail references
- `references/konversi-poc-jadi-skill.md` — sumber luar (code search, exploit-db, OSV, LABBANK, dork) → skill ber-bukti: gate reproduktif, struktur wajib, aturan uji tembak, brief subagen, jebakan yang wajib dipaku
- `references/publikasi-github.md` — ekspor pustaka + SOUL ke repo GitHub: exclusion cache, KATALOG/README, push ber-kredensial sekali lalu dicabut, verifikasi raw 200, patokan ukuran
- `references/paritas-merge.md` — tabel keputusan M1–M5, ambang paritas, taksonomi kegagalan merge (skor palsu, arsip bocor, router serba-bisa) dan cara menuliskannya jujur
- `references/fanout-authoring.md` — fan-out contract, task/prompt skeleton, aggregation table, measured throughput
- `references/bulk-maintenance.md` — bulk lint gate, additive frontmatter repair, linking orphan support files, splitting, leanify (whole-tree slim), verification-section normalisation, promoting harvested material
- `references/bulk-maintenance-of-the-library-that-is-alre.md` — earlier notes on the same topic (overlaps the file above; prefer `bulk-maintenance.md`)
- `scripts/merge_skill_pack.py` — merge an external pack (copy-new / backup-then-upgrade / never-delete)
- `scripts/build_skill_index.py` — regenerate `/root/.hermes/skills-index.md`
- `scripts/yaml_check.py` — frontmatter validity gate (run before and after any bulk write)
- `scripts/skill_audit.py` — one pass over the whole tree producing the SEVEN shape counters (description >60 / no trailing period / closing `---` glued to the last key / no When-to-Use / thin <800 B / bloated >40 KB / orphan references-scripts) as JSON + a markdown report; run it before and after every bulk pass and gate on every counter being 0
- `scripts/split_fenced_skills.py` — dokumen tempelan → berkas skill verbatim (blok berpagar, SOUL, multi-header)
- `scripts/agregat_batch.py <n>` — gabung `MATRIX-agent-*-b<n>.csv` jadi `MATRIX-B<n>.md` + statistik (normalisasi skor 0–10 / 0–100)

## Rujukan lanjutan

- `references/paket-skill-resmi-pihak-ketiga-banyak-skill-.md`
- `references/fan-out-authoring-one-umbrella-n-agents-one-.md`
- `references/procedure.md`
- `references/paket-repo-yang-isinya-cuma-satu-skill-skill.md`
- `references/paket-berupa-dokumen-yang-ditempel-bukan-rep.md`
- `references/paket-perilaku-persona-protokol-bukan-api.md`

## Sumber

- `https://agentskills.io/specification` — batas `name` 64 char & field frontmatter wajib (dibuka 2026-12-21).
- `https://agentskills.io/skill-creation/best-practices` — skill diekstrak dari tugas nyata; langkah + koreksi + format (dibuka 2026-12-21).
- `https://arxiv.org/html/2605.13716v2` — SkillOps: skill technical debt, kontrak (P,O,A,V,F), health utility/compatibility/risk/validation (dibuka 2026-12-21).

## Verifikasi

- `find /root/.hermes/skills -name SKILL.md | wc -l` sama dengan jumlah baris INDEX.md (di luar `.archive`).
- `python3 /root/bugbounty/tools/yaml_check.py --laporan` menyatakan semua frontmatter valid.
- `python3 /root/bugbounty/tools/benturan.py --atas 80` tidak melaporkan pasangan baru dari pass ini.
- Kontrol negatif: satu berkas dengan `description` tanpa titik atau tanpa `## When to use` harus tertangkap `skill_lint.py`.
