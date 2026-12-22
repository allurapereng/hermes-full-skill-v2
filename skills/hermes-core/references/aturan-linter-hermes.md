# Aturan linter skill Hermes — terverifikasi dari source

Semua angka di bawah dibaca dari source yang benar-benar dieksekusi mesin ini pada 2026-12-14.

- Linter: `/root/.hermes/hermes-agent/tools/skill_linter.py` (227 baris)
- Validator saat menulis: `/root/.hermes/hermes-agent/tools/skill_manager_tool.py`
- Batas deskripsi: `/root/.hermes/hermes-agent/agent/skill_utils.py`

Cara memanggil tanpa menebak:

```python
import sys; sys.path.insert(0, "/root/.hermes/hermes-agent")
from pathlib import Path
from tools.skill_linter import lint_skill
for f in lint_skill(Path("~/.hermes/skills/<kat>/<nama>/SKILL.md").expanduser()):
    print(f.severity, f.rule, f.message)
```

## Dua lapis yang berbeda (jangan dicampur)

| Lapis | Fungsi | Sifat |
|---|---|---|
| `lint_skill` / `lint_content` | 17 aturan gaya & struktur | Semua *warning* kecuali 2 (`name-format`, `name-dir-mismatch`) |
| `_validate_frontmatter` (skill_manager_tool) | Penolakan keras saat menulis | Menolak 8 hal: konten kosong, tanpa `---` awal, fence tak ditutup, YAML error, bukan mapping, `name` hilang, `description` hilang, deskripsi > 1024, body kosong |
| `get_skill_desc_limit()` | Batas tulis deskripsi | `skills.index_desc_limit`, clamp 60..1024, default **60** |

Konsekuensi praktis: deskripsi 61 char **lolos validator** tetapi **ditolak `skill_manage`**. Deskripsi 200 char lolos keduanya di lapis keras, tetapi linter beri `description-length` karena index hanya menampilkan 60.

## 17 aturan: pemicu, ambang, cara memperbaiki

| # | Aturan | Tingkat | Pemicu tepat | Perbaikan |
|---|---|---|---|---|
| 1 | `name-format` | error | `name` tidak cocok `[a-z0-9][a-z0-9_-]*` | huruf kecil, angka, `-`, `_` |
| 2 | `name-dir-mismatch` | error | `name` != nama folder | samakan persis |
| 3 | `description-length` | warning | `len(description) > get_skill_desc_limit()` (default 60) | satu kalimat, trigger dulu, akhiri titik |
| 4 | `description-marketing` | warning | memuat kata: powerful, comprehensive, seamless, advanced, cutting-edge, state-of-the-art, revolutionary, robust | sebut kemampuan, bukan kata sifat |
| 5 | `missing-metadata` | warning | `version` / `author` / `license` absen, atau `metadata.hermes` bukan dict, atau `tags` absen | lengkapi ketiganya top-level + `metadata.hermes.tags` |
| 6 | `author-caps` | warning | `author` ∈ {hermes, agent, hermes agent} tapi bukan `Hermes Agent` | tulis `Hermes Agent` atau nama kontributor nyata |
| 7 | `platforms-value` | warning | nilai `platforms` di luar {linux, macos, windows, darwin} | pakai kumpulan itu; `platforms` ditulis TOP-LEVEL (bukan di `metadata.hermes`) |
| 8 | `oversized-body` | warning | body > **24.000** char | pindahkan kedalaman topik ke `references/<topik>.md`, sisakan aturan selalu-aktif |
| 9 | `shell-utility-reference` | warning | prosa (setelah blok kode dibuang) memuat util dalam backtick | ganti ke alat native: grep/rg→`search_files` · cat/head/tail→`read_file` · sed/awk→`patch` · find/ls→`search_files (target='files')` |
| 10 | `missing-section` | warning | tidak ada heading `## When to Use` (atau `## When to use`) | samakan heading; **hanya seksi ini yang dituntut** — tidak ada urutan wajib |
| 11 | `incident-log-shape` | warning | ≥ **4** rujukan PR/issue DAN kepadatan ≥ **0,5** per 1.000 char prosa | tulis aturan umum + alasannya, buang nomor insiden |
| 12 | `dangling-reference` | warning | body menyebut `references/…`, `templates/…`, atau `assets/…` yang tidak ada | buat berkasnya, betulkan jalur, atau hapus janji di prosa. **`scripts/` DIKECUALIKAN** dari pemeriksaan |
| 13 | `platforms-gating` | warning | ada berkas di `scripts/` (`.py/.sh/.bash`) memuat primitif POSIX: fcntl, termios, `os.setsid`, `signal.SIGKILL`, osascript, `/proc/`, apt-get, systemctl — dan `platforms:` tidak dideklarasikan | tambah `platforms: [linux]` (atau [linux, macos]) |
| 14 | `forbidden-file` | warning | ada di akar skill: `README.md`, `CHANGELOG.md`, `install.sh`, `.env`, `.env.example`, `.gitignore` | pindahkan ke `references/` atau `scripts/` + baris penunjuk di SKILL.md |
| 15 | `references-sprawl` | warning | jumlah `references/**/*.md` (yang **tidak** diawali `_`) > **60** | gabung se-topik, atau pindahkan log per-sesi ke folder arsip, atau awali nama berkas dengan `_` |

Catatan penting yang sering salah diingat:

- Blok kode **dibuang lebih dulu** (`_strip_code_blocks`) sebelum pengecekan prosa → menyebut `grep` di dalam fence **aman**. Yang kena hanya backtick di prosa.
- Berkas `references/_*.md` **tidak dihitung** `references-sprawl` — awali `_` adalah pintu darurat resmi untuk arsip.
- Linter **bukan** change-detector: urutan seksi tidak diperiksa, hanya keberadaan `## When to Use`.
- `platforms` vs `metadata.hermes.requires_toolsets`: yang pertama = OS host (dibaca top-level oleh `skill_matches_platform`), yang kedua = gerbang toolset (dibaca di dalam `metadata.hermes` oleh `extract_skill_conditions`). Keduanya di level berbeda — salah tempat = hilang tanpa peringatan.

## Kelas positif-palsu `shell-utility-reference` (terbukti di perpustakaan ini)

Linter hanya melihat kata dalam backtick, tanpa konteks. Yang pernah kena:

| Backtick | Sebenarnya | Penyelesaian |
|---|---|---|
| `cat` | daftar **nama hewan** di prompt ASCII art | lepas backtick (jadikan teks biasa) |
| `head` | **nama field JSON** (`head`, `epoch_slug`) | tulis **head** (bold) |
| `find` | **subcommand CLI** milik skill itu sendiri (yuanbao) | tulis **find** (bold) |
| `rg` | **alat utama** skill ast-grep | tulis "ripgrep" tanpa backtick |

## Prosedur menyunting massal (wajib, pernah gagal)

1. Backup dulu: `tar czf ~/.hermes/backup/skills-pre-<nama>-$(date +%Y%m%d-%H%M%S).tgz -C ~/.hermes skills`.
2. Batasi sasaran secara eksplisit. **Jangan** pakai pola yang cocok di seluruh perpustakaan (dua insiden sesi ini: 705 dan 144 berkas di luar sasaran ikut tertulis).
3. Tulis frontmatter lewat `yaml.safe_load` → ubah → `yaml.safe_dump`, jangan merangkai string.
4. Kalau memindah isi: pertahankan blok **verbatim termasuk judul aslinya**, lalu uji: setiap baris berkas lama harus ditemukan di berkas baru. Kalau tidak — rollback.
5. Setelah semua: `yaml_check.py --laporan` lalu linter ulang, dan catat jumlah temuan sebelum→sesudah.
6. Naikkan `version` tiap berkas yang berubah.

## Bahaya bentuk lain (di luar linter, tentang loader)

Delimiter penutup frontmatter **harus baris sendiri**. `---## When to Use` (menempel) bikin seluruh frontmatter tak bisa di-parse: deskripsi terbaca `---`, skill **hilang dari index router**, sementara `yaml_check` tetap bilang lulus. Sesi ini menemukan 6 berkas begitu (`bug-bounty-disclosure`, `caveman`, `gmgn-contract-dd`, `gmgn-cooking`, `ponytail`, `research-paper-writing`).

Detektor yang benar (baris-per-baris, bukan regex malas):

```python
lines = p.read_text().split("\n")
assert lines[0].strip() == "---"
for i in range(1, 40):
    if lines[i].strip() == "---":      # delimiter tutup yang sah
        break
    if "---" in lines[i] and not lines[i].strip().startswith("<!--"):
        print("menempel di baris", i + 1, lines[i][:60])
```

Jebakan: pola `\S---$` (mencari teks sebelum delimiter) **tidak menemukan** kasus ini; dan blok kode bisa memuat `echo "--- $n ---"` sehingga pencocokan berbasis kata akan salah tuduh — verifikasi dengan cara menulis ulang dan mem-parse ulang, bukan dengan asumsi.

## Checklist sebelum menulis/menyimpan skill (target: 0 temuan)

- [ ] `name` = nama folder, huruf kecil.
- [ ] deskripsi ≤60 char, satu kalimat, trigger dulu, akhiri titik, tanpa kata marketing.
- [ ] `version` + `author: Hermes Agent` + `license` + `metadata.hermes.tags` ada.
- [ ] `platforms` top-level bila skrip memakai primitif POSIX / OS-spesifik.
- [ ] heading `## When to Use` ada (persis).
- [ ] body ≤24.000 char; sisanya di `references/`.
- [ ] setiap `references/…` yang disebut benar-benar ada (`scripts/` dikecualikan).
- [ ] tidak ada README/CHANGELOG/install.sh/.env di akar skill.
- [ ] `references/**` ≤60 berkas non-`_`.
- [ ] prosa menyebut alat native, bukan util shell dalam backtick.
- [ ] jalankan linter dan `yaml_check` sebelum bilang selesai.
