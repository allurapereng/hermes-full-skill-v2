## Aturan kualitas

### Untuk skill (terverifikasi dari source Hermes di mesin ini)

| Aturan | Nilai nyata | Bukti |
|---|---|---|
| Deskripsi maksimum saat **menulis** | 60 char (`skills.index_desc_limit`, clamp 60..1024) | `agent/skill_utils.py:get_skill_desc_limit` |
| Deskripsi maksimum di **validator keras** | 1024 char | `tools/skill_manager_tool.py:MAX_DESCRIPTION_LENGTH` |
| Seksi yang benar-benar dituntut linter | hanya `## When to Use` | `tools/skill_linter.py` `_EXPECTED_SECTIONS` |
| Kunci top-level yang dibaca | `version`, `author`, `license`, `platforms` | `missing-metadata` + `skill_matches_platform` |
| Kunci di dalam `metadata.hermes` | `tags`, `related_skills`, `config`, `blueprint`, `requires_toolsets`, `fallback_for_toolsets`, `requires_tools`, `fallback_for_tools`, `session_platforms` | `extract_skill_conditions` |
| Kunci tak dikenal | **tidak ditolak** (inert) | `_validate_frontmatter` hanya menolak 8 hal |
| Nama skill | harus sama dengan nama folder, huruf kecil | `name-dir-mismatch` |
| Berkas pendukung | setiap berkas di `references/`, `scripts/`, `assets/` yang disebut badan skill harus benar-benar ada | `dangling-reference` |

Daftar lengkap 15 aturan linter + ambangnya (termasuk 24.000 char body, 60 berkas references, kata marketing, primitif POSIX, `_`-prefix sebagai pintu arsip) ada di `references/aturan-linter-hermes.md` — dipakai sebelum menulis atau merapikan skill.

Cara memecah skill gemuk (body > 24.000 char) jadi SKILL.md + `references/` tanpa kehilangan isi — termasuk uji tanpa-kehilangan dan dua jebakan yang pernah menggigit — ada di `references/ilmu-pecah-skill.md`.

Deskripsi yang baik: trigger dulu, satu kalimat, diakhiri titik, tanpa titik dua, ≤60 char, tanpa mengulang nama kategori.

### Untuk klaim (satu taksonomi, dipakai semua skill)

**Tangga bukti** — label tiap pernyataan load-bearing:
- `verified` — dijalankan/diambil di sesi ini, ada keluarannya.
- `likely` — keyakinan tinggi, belum diverifikasi di sesi ini.
- `unverified` — klaim satu sumber yang tidak bisa dibandingkan, atau ingatan model.

**Skala sumber (satu skala untuk riset & OSINT; skill lain merujuk ke sini, tidak membuat skala baru):**
- Reliabilitas sumber: **A** arsip resmi/first-party · **B** media mapan/agregator bereputasi · **C** pers industri/wiki terpelihara · **D** blog/forum · **E** klaim anonim · **F** sumber tak diketahui.
- Kredibilitas informasi: **1** dikonfirmasi sumber kedua independen · **2** mungkin benar · **3** belum terkonfirmasi · **4** diragukan · **5** tidak masuk akal · **6** tidak bisa dinilai.
- Format: `[B2]`, URL sesudahnya. Pemetaan label lama: `CONFIRMED`→`A1/B1`, `LIKELY`→`B2/C2`, `DISPUTED`→`4`, `UNVERIFIED`→`3`, `SPECULATIVE`→`6`.

> lanjut: `references/aturan-kualitas-2.md`
