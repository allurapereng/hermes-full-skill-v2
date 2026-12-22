# Ilmu memecah skill gemuk ke `references/`

Prosedur ini dipakai nyata pada 10 skill (2026-12-14): 302.688 → **152.360** char body (−49,7%), 28 seksi pindah, 0 baris isi hilang.

## Kapan dipakai

- Linter memberi `oversized-body` → body > **24.000** char (`_BODY_SOFT_BUDGET_CHARS`).
- `skill_view` memuat seluruh body dan body itu menempel di konteks sepanjang sesi — jadi biayanya per-giliran, bukan sekali. Patokan authoring ~200 baris; 24.000 char sudah ~3× itu.
- Target kerja: ≤ **18.000** char, supaya ada ruang tumbuh tanpa menyentuh ambang lagi.

## Sebelum mulai

1. Backup: `tar czf ~/.hermes/backup/skills-pre-split-$(date +%Y%m%d-%H%M%S).tgz -C ~/.hermes skills`.
2. **Kunci daftar sasaran secara eksplisit** (10 nama skill, bukan pola). Dua insiden nyata terjadi karena pola yang terlalu lebar ikut menulis 705 dan 144 berkas di luar sasaran — semuanya harus dibalik manual.
3. Ukur body dengan parser **berbasis baris**, bukan regex non-greedy:

```python
lines = txt.split("\n")
assert lines[0].strip() == "---"
for i in range(1, len(lines)):
    if lines[i].strip() == "---":
        body = "\n".join(lines[i+1:]); break
```

Regex `^---\n.*?\n---\n(.*)$` berhenti di `---` mana pun di dalam badan (blok kode, garis pemisah) sehingga ukuran body yang dilaporkan bisa jauh lebih kecil dari kenyataan. Ini pernah membuat laporan antara-ku salah angka.

## Aturan pemilihan seksi

- **Selalu tinggal di SKILL.md**: frontmatter, paragraf pembuka, `## When to Use`, `## Procedure`/`## Quick Reference`, `## Verification`, `## Pitfalls`, dan seksi indeks (`## Detail references`, `## Indeks berkas pendukung`).
- **Pindah, terbesar dulu**: seksi kedalaman topik (triage, resep panjang, tabel angka, studi kasus) sampai body ≤ target. Contoh nyata: `## 3) Loop harian` (21.505 char) di `earn-makefun`, `## Cek beban & triage kesehatan VPS` (17.739 char) di `pm2-bot-ecosystem`.
- Seksi yang lebih pendek dari ~600 char tak perlu dipindah walau body masih sedikit di atas ambang — memecah terlalu halus membuat rujukan bertebaran.

## Bentuk berkas rujukan (verbatim)

```
# <Judul seksi>
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## <Judul seksi>
<isi seksi apa adanya>
```

Yang penting: **teks seksi asli (termasuk baris `## Judul`) boleh dicari byte-per-byte di dalam berkas rujukan.** Itulah dasar uji tanpa-kehilangan. (Jangan menulis ulang judul sebagai H1 saja — itu memutus pencocokan dan membuat judul asli "hilang" saat diuji.)

## Penunjuk di SKILL.md

Ganti blok yang dipindah dengan satu baris:

```
> Dipindah ke `references/<nama-berkas>.md` — detail topik ini tidak lagi memakan konteks tiap muat.
```

Jalur `references/…` yang benar **wajib ada berkasnya**, kalau tidak linter memberi `dangling-reference`. (Pengecualian: `scripts/` dan folder di luar `references|templates|assets` tidak diperiksa.)

## Untuk kasus `references-sprawl` (>60 berkas non-`_`)

Terjadi pada skill berisi 94 log recon per sesi. Dua jalan yang sah:

1. **Folder arsip**: pindahkan ke `arsip-recon/` (di luar `references/`), tulis `references/indeks-recon.md` berisi daftar berkas + ukuran, lalu **perbarui SEMUA jalur** di SKILL.md (kasus nyata: 95 baris jalur diperbarui) supaya tidak lahir 95 rujukan putus.
2. **Pintu `_`**: linter menghitung hanya `references/**/*.md` yang **tidak** diawali `_` → `references/_arsip-*.md` tidak dihitung dan tetap di dalam folder referensi.

Pilih (1) bila berkas memang log mentah; pilih (2) bila isinya masih tematik tapi banyak.

## Uji wajib setelah memecah

1. **Tanpa kehilangan** — setiap baris berkas lama harus ditemukan di (SKILL.md baru ∪ semua berkas rujukan baru). Nol baris hilang = lolos.
2. **Bentuk** — linter: `oversized-body` hilang, `dangling-reference` 0, dan skor skill itu sendiri 0 temuan.
3. **Muatan** — `yaml_check --laporan` lulus seluruh perpustakaan.
4. **Loader** — buktikan isi rujukan benar-benar terbaca lewat `skill_view(nama, "references/<berkas>")`, bukan hanya ada di disk.
5. Naikkan `version` skill yang berubah.

## Jebakan lain yang sudah menggigit

- `f.stat()` pada berkas yang baru dipindah → `FileNotFoundError`; catat ukuran **sebelum** `move`.
- Mencari pola `\S---$` **tidak** menemukan kasus delimiter yang menempel (`---Judul`); itu cacat loader, bukan cacat linter — lihat `references/aturan-linter-hermes.md`.
- Blok kode di dalam seksi yang dipindah ikut terbawa apa adanya — jangan pernah menyunting ulang isinya saat memindah.

## Hasil contoh (angka nyata)

| Skill | body |
|---|---:|
| software-development/pm2-bot-ecosystem | 40.744 → **15.627** (1 berkas 41.046 B → 15.929 B; 3 seksi) |
| trading/futures-binance-okx | 37.937 → 16.298 |
| makefun-winning-patterns | 33.414 → 16.186 |
| earn-makefun | 27.834 → **6.415** |
