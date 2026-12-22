# Provenance

- source_url_verbatim: `https://github.com/jthack/ffuf_claude_skill/blob/main/ffuf-skill/SKILL.md`
- fetch_url: `https://raw.githubusercontent.com/jthack/ffuf_claude_skill/main/ffuf-skill/SKILL.md`
- retrieved_at: 2026-12-19T22:56:00Z
- snapshot: `/root/.hermes/staging/skillforge/evidence/B/src/ffuf-web-fuzzing.SKILL.md`
- sha256 sumber: `ddedfc6165b0b85a0fd84f032df7a9970d48a614b266485458e83bf8dc705cbc`
- lisensi sumber: **NO-LICENSE** (repo `jthack/ffuf_claude_skill` tidak punya berkas lisensi;
  API GitHub `license: null`)
- bintang saat panen: 217
- ditemukan lewat: `https://claudeskills.info/api/skills` (kartu `ffuf-web-fuzzing`, kategori security)
  → halaman kartu `https://claudeskills.info/skills/ffuf-web-fuzzing`
- mode derivasi: M1 SKILL-DIRECT

## Yang diubah

- Seluruh bagian dipadatkan ke bahasa Indonesia; frontmatter diganti ke skema skillforge
  (`vendor`, `version`, `metadata.hermes.category`) karena sumber hanya punya `name`/`description`.
- Ditambah yang tidak ada di sumber: lab soft-404 dua wajah, temuan artefak kalibrasi `.htaccess…`,
  larangan `-fc 404` pada soft-404, urutan bukti berbasis JSON + `curl` manual.
- Contoh asli sumber memakai `-fs 4242` tanpa peringatan jitter; di sini `-fs` diturunkan menjadi
  opsi rapuh dengan syarat jitter < 20 byte.
- Bagian instalasi sumber (apt/brew/Go) dipangkas jadi satu perintah rilis yang dipatok versinya.

## Catatan kejujuran

- Repo sumber menaruh skill di `ffuf-skill/SKILL.md`, bukan akar; URL akar 404.
- Tidak ada `scripts/` di repo; helper `ffuf_helper.py` tidak dipakai karena tidak perlu.
