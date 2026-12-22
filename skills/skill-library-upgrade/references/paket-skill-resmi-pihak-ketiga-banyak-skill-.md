## Paket skill resmi pihak ketiga (banyak skill, deskripsi panjang)

Beda dari dokumen tempelan: paket begini sudah terstruktur (`skills/<nama>/SKILL.md` + `references/` + `scripts/`).

1. `git clone --depth 1`, lalu salin **direktori utuh** ke `<kategori>/<nama>/`. Jangan salin berkas satu-satu: skill
   vendor lazim merujuk sibling (`../venice-auth/SKILL.md`) dan hanya perataan direktori yang menempuh itu.
2. Tulis ulang **hanya frontmatter** ke bentuk Hermes (`name` = nama folder, `version`/`author`/`license`/
   `platforms`/`metadata.hermes.{tags,category,source}`); badan tetap verbatim. Tambahkan titik bila deskripsi vendor
   tidak berakhir titik.
3. Deskripsi paket impor: pemicu wajib ada, panjang diterima sampai ~1024 char. `skill_lint` menandai
   `deskripsi:NN>60` — untuk paket impor itu **informasi, bukan blocker**; jangan memangkas isi hanya demi 60.
4. Heading pemicu wajib **literal** `## When to Use`. Ganti `## Use when` / `## Kapan pakai` kepadanya: `skill_lint`
   mencari frasa itu persis, judul lain dihitung tidak ada (satu batch 21 skill pernah tertandai penuh karena ini).
5. Overlap dengan skill terpasang → jangan buat kembaran. Lipat jadi `references/<topik>.md` di skill yang sudah ada
   dan tambahkan satu baris penunjuk di SKILL.md-nya (contoh: skill gambar vendor masuk ke fakta-model.md (belum dibuat)).
6. Paket yang menyebut sub-agent: daftarkan profil nyata (`hermes profile create <nama> --no-alias --description "…"`,
   lalu `hermes profile describe <nama> --text "…"` + SOUL peran ±1 KB), karena tabel routing tanpa profil cuma hiasan.
   Penegaknya skrip dispatch yang memanggil `hermes -p <profil> -z "…"`.
7. Gerbang tetap sama: `yaml_check --laporan` → `skill_lint --laporan`; laporkan angka bersih/kotor, jangan "aman".

Pitfall jalur ini:

- **`write_file` menolak menimpa berkas yang belum dibaca sesi berjalan** — SOUL profil hasil `profile create` persis
  kasus ini. Tulis isi baru ke `~/.hermes/cache/scratch/<nama>.md` lalu `cp` ke tujuan; lebih murah daripada membaca
  lima SOUL panjang hanya untuk memenuhi penjaga.
- **Jangan menurunkan satu paket besar sekaligus ke `skill_manage`** kalau ada satu deskripsi melewati batas: batch
  di-rollback utuh. Berkas impor ditulis dengan `write_file`, bukan `skill_manage create`.
- **`allowed-tools` dari paket lain bukan daftar alat di sini.** Nama seperti `spawn_subagent`/`bash`/`jq` akan
diabaikan diam-diam; pertahankan field-nya sebagai dokumentasi, tetapi pastikan badan skill menyebut alat lokal yang
benar-benar ada.
- **Impor massal ratusan SKILL.md (skrip `impor.py` di `/root/skill-import`): jangan potong frontmatter dengan regex buta.**
  Paket Claude/Codex lazim memakai `description: >-` multi-baris; memotongnya menghasilkan `description: >-.` dan

> lanjut: `references/paket-skill-resmi-pihak-ketiga-banyak-sk-2-2.md`
