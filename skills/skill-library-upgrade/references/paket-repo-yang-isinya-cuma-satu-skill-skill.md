## Paket repo yang isinya cuma SATU skill (SKILL.md aslinya terlalu panjang)

Repo skill resmi pihak ketiga sering hanya memuat satu skill, dan `SKILL.md`-nya memakai deskripsi ratusan karakter
(yang menyebut seluruh permukaan API-nya). Deskripsi >60 karakter ditolak gerbang Hermes, jadi jangan pasang apa
adanya dan jangan memotong isinya:

1. `git clone --depth 1 <url>`, lalu inventaris SELURUH berkas — bukan hanya `SKILL.md` (validator, README, LICENSE,
   manifest plugin, workflow CI semuanya bagian dari paket).
2. Salin `SKILL.md` asli **verbatim** ke panduan-lengkap.md (belum dibuat) dan buktikan byte-identik dengan `wc -c`.
3. Tulis `SKILL.md` baru yang ringkas: frontmatter pendek + bagian **When to Use** + prosedur inti + jebakan.
4. Bawa sisa paket: validator ke `scripts/`, README/LICENSE/manifest ke `references/repo/`.
5. `SKILL.md` baru WAJIB menyebut jalur berkas yang dibawa (pointer), supaya sesi berikutnya tahu isi asli ada di mana.
6. Kalau skill itu memanggil API berbayar: kunci JANGAN di-inline — baca dari berkas 0600 (`~/.secrets/<layanan>.key`)
   dan sediakan skrip cek TANPA biaya (mis. `health_check`/`get_capabilities`) supaya kesiapan terbukti sebelum
   memicu tagihan GPU/kuota. Panggilan berbiaya hanya lewat flag eksplisit (`--jalan`) dan diumumkan lebih dulu.

Pitfall jalur ini:
- **Validator milik paket ditulis untuk tata letak paket, bukan untuk direktori skill terpasang** (ia mencari
  `ROOT/README.md` + `skills/*/SKILL.md`) — menjalankannya langsung ke skill terpasang gagal `FileNotFoundError`.
  Jalankan ke hasil klon (memvalidasi paket asalnya), lalu validasi salinan terpasang dengan `yaml.safe_load`
  pada blok frontmatter.
- **Deskripsi panjang menggagalkan SELURUH batch** operasi `skill_manage` (batch di-rollback), jadi penambahan skill
  baru yang butuh patch sekaligus harus dipecah: buat dulu, patch kemudian.


> Dipindah ke `references/ekspor-paket-untuk-agen-lain-zip-prompt-pemuatan.md` — detail topik ini tidak lagi memakan konteks tiap muat.

