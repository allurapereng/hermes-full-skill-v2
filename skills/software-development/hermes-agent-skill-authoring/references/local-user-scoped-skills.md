# Local (user-scoped) skills

## Local (user-scoped) skills

This box's library lives at `~/.hermes/skills/<kategori>/<nama>/SKILL.md` and is loaded by plain directory scan — no repo, no PR, no tests, no docs generator. Anatomy that the owner demands, enforced by the local gates:

| Bagian | Aturan |
|---|---|
| Nama berkas | Harus `SKILL.md`, huruf besar semua |
| Lokasi | `skills/<kategori>/<nama-skill>/SKILL.md`; salinan project-scoped di `<repo>/.hermes/skills/<nama>/` MENIMPA salinan user bernama sama |
| `name` | ≤64 char, hanya `a-z 0-9 -`, WAJIB sama persis dengan nama folder |
| `description` | **Target ≤58 karakter, satu baris, dibungkus kutip tunggal**, diawali `Use when` + pemicu konkret. Batas kerasnya 60: 60–62 langsung ditandai dan memaksa patch berulang, jadi sisakan margin. Pemicu tambahan taruh di `## When to use`, bukan di deskripsi |
| Body | < ~500 baris. Detail panjang → `references/`, bukan body |
| Section | Pemicu dulu (`## When to Use`), lalu Prasyarat / Langkah kerja / Aturan keras / Format output / Contoh / Kalau gagal / Referensi |

Aturan operasional:

1. **Ambang deskripsi 60 karakter adalah gerbang, bukan saran.** `skill_lint.py` menandai >60 dan `skill_manage` menolak >60 saat `create`; jaga ≤58 supaya tidak bolak-balik menambal. Kalau satu deskripsi butuh lebih, pindahkan sinonimnya ke baris pertama `## When to use` dan pertahankan deskripsi tetap pendek — router memakai deskripsi, jadi jangan buang pemicu utamanya.
2. **Judul section harus memuat frasa harfiah `when to use`** — lint mencari teksnya, bukan maknanya. `## Kapan pakai` dan `## Use when` SAMA-SAMA gagal (yang kedua karena tidak ada kata "to"); `## When to Use` atau `## When to Use — kapan dipakai` lolos. Normalisasi judul seluruh berkas impor dalam satu sapuan sebelum menjalankan lint.
3. **Urutan gerbang sebelum dan sesudah tulisan massal:** backup `tar czf ~/.hermes/backup/skills-pre-<topik>-<stamp>.tgz -C ~/.hermes skills` → `yaml_check.py --laporan` → `skill_lint.py --laporan` → tulis → `yaml_check.py --laporan` → `skill_lint.py --laporan`. YAML rusak membuat skill hilang dari loader, dan gerbang bentuk tidak menangkapnya — validator YAML wajib terpisah.
4. **Bukti terpasang = bisa dipilih loader, bukan berkas ada di disk.** Setelah menulis: `hermes skills list | grep <nama>` harus memuat baris `enabled`, lalu muat benar-benar: `hermes -s <nama> -z "<tanya isi skill>" --yolo`.
5. **Delimiter penutup frontmatter `---` wajib di baris sendiri.** Kalau menempel di ujung baris terakhir (mis. `tags: [x]---`), loader menampilkan deskripsi `---` dan skill tak bisa dipilih router, padahal `yaml_check` lulus.
6. **Skill router hanya berguna kalau targetnya nyata.** Router yang menyebut sub-agent/profil wajib punya pengecek (`cek profil`) dan satu jalur uji nyata; daftar nama di tabel tanpa profil terdaftar = hiasan.

