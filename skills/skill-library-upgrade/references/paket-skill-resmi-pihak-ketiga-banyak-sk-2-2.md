# lanjutan

  `yaml_check` melaporkan `while scanning a block scalar` untuk file itu. Parse YAML-nya, lalu tulis ulang sebagai
  satu baris; kalau nilai memuat `:` `#` `{` `[` `&` `*` atau mirip boolean, bungkus dengan `json.dumps(v)`
  (setelah itu cek ulang: satu batch pernah meninggalkan 168 deskripsi yang harus dikutip).
- **Folder skill bisa memuat SKILL.md bertingkat.** Menyalin direktori utuh ikut menyalin subskill di
  `<skill>/subskills/<x>/SKILL.md` sehingga dihitung sebagai skill kembar; impor subskill sebagai entri terpisah lalu
  hapus salinan bertingkat di dalam induknya. Tanpa itu `find … | wc -l` membengkak dan router melihat duplikat.
- **Jangan me-rename tabrakan nama dengan prefiks repo.** `museai-skills-facebook-cli` di samping `facebook-cli`
  (dan `research-hub-research-hub`) menciptakan dua entri nyaris identik yang membebani indeks. Pilih: lewati yang
  belakangan, atau lipat ke `references/` — prefiks hanya alasan bila paketnya benar-benar berbeda.
- **Cap ukuran folder per skill, tapi jangan buang skill-nya.** Paket desain bisa punya `assets/` 100 MB+; salin
  `SKILL.md` + `scripts/ references/ templates/` saja (dan lapor bagian yang dilewati) daripada membatalkan seluruh
  skill karena batas ukuran.
- **Repo katalog tidak selalu berisi SKILL.md.** `catalog/skills.yml` + `scripts/install-all.sh` biasanya menunjuk
  sub-repo (mis. `research-hub`, `academic-writing-skills`); clone repo yang ditautkan lalu impor dari situ.
- **Setiap impor massal ditutup tiga gerbang**: `yaml_check --laporan` (0 rusak), pindai nama duplikat (`name:` di
depan frontmatter), dan ukur dampak indeks — ratusan skill baru menambah ribuan token per request; laporkan angkanya,

> lanjut: `references/paket-skill-resmi-pihak-ketiga-banyak-sk-2.md`

