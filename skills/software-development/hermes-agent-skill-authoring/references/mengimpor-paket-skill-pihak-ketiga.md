# Mengimpor paket skill pihak ketiga

## Mengimpor paket skill pihak ketiga

Paket skill orang lain (repo `skills/<nama>/SKILL.md`) diadopsi sebagai skill lokal, bukan ditempel mentah:

1. Klon dangkal, hitung `find . -name SKILL.md`, baca `LICENSE`. Satu direktori = satu skill.
2. Tulis ulang frontmatter ke skema lokal: `name` = nama folder, deskripsi diambil dari sumber apa adanya (jangan dikarang), tambah `version`, `author` (nama sumber), `license`, `platforms`, `metadata.hermes.{tags,category,source}`.
3. Normalisasi judul pemicu (`## Use when`, `## Kapan pakai`) jadi `## When to Use`; skill tanpa judul itu disisipi satu blok pemicu yang diturunkan dari deskripsinya.
4. Salin seluruh direktori (termasuk `references/`, `scripts/`, `assets/`) supaya tautan relatif antar-skill tetap hidup; jangan menyalin `.git`.
5. Jalankan gerbang + bukti loader (lihat aturan 3 dan 4 di atas). Sisa temuan `deskripsi:N>60` pada skill impor = informasi, bukan alasan memangkas pemicu.
6. Sumber yang isinya kosong (market/katalog belum terisi) dilaporkan sebagai honest zero — bangun satu skill protokol panen yang memuat endpoint teramati dan gejala gagalnya, bukan mengarang isi.
7. **Paket dari agen lain datang sebagai PROSA, bukan SKILL.md.** Pecah saat pasang: identitas + aturan + alur → body skill; tabel per-model/domain → `references/`; skrip yang disebut paket → `scripts/`. Nama tool asing (mis. `generate_image`, `spawn_subagent`) dipetakan ke tool lokal (`terminal`/`vision_analyze`, `delegate_task` atau `hermes -p <profil>`) dan pemetaannya DITULIS di skill — kalau tidak, agen memanggil tool yang tidak ada. Bagian yang tidak punya padanan tapi masih berisi ilmu (mis. tabel model + batasnya) digabung ke skill ber-topic yang sudah ada, jangan dibiarkan jadi skill kembar.
8. Jangan menyalin klaim paket tentang kapabilitas tanpa cek: "tool X tidak ada di sini" sering basi. Verifikasi ke mesin (registry model, `--help`, daftar proses) lalu tulis koreksinya di skill, bukan mengulang klaim paket.

