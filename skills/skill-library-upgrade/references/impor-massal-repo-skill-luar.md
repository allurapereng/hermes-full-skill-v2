# Impor massal skill dari repo luar (pipeline unduh → tulis ulang → gate)

Dipakai saat operator menyuruh: "dork semua skill coding dari repo, tulis ulang/tingkatkan ke versimu".
Hasilnya skill Hermes yang lulus gerbang — bukan salinan mentah.

## Langkah

1. Cari repo lewat GitHub API (PAT di `/root/.secrets/gh-allura.key`, 1 token = 1 kuota):
   ```bash
   T=$(cat /root/.secrets/gh-allura.key)
   curl -s -G -H "Authorization: Bearer $T" -H 'Accept: application/vnd.github+json' \
     --data-urlencode "q=claude+skills" --data-urlencode "sort=stars" --data-urlencode "per_page=6" \
     https://api.github.com/search/repositories
   ```
2. Daftar seluruh `SKILL.md` satu repo dengan satu panggilan tree (bukan per-folder):
   `GET /repos/<R>/git/trees/HEAD?recursive=1` → saring path berakhiran `skill.md`.
3. Saring sebelum unduh: buang salinan bahasa (`/ja-JP/`, `docs/ja*`), buang keluarga bulk bermutu rendah
   (`/composio-skills/` = otomasi SaaS berulang), buang slug yang sudah ada di pustaka kita (nama folder = slug).
   Laporkan dua angka: total unik dan "belum ada di kita".
4. Unduh paralel (ThreadPool 10) lewat `https://raw.githubusercontent.com/<R>/HEAD/<path>` dengan header Authorization.
5. Tulis ulang ke bentuk Hermes di `~/.hermes/skills/agent/`:
   frontmatter `name`, `description` (≤58, satu baris, kutip tunggal, diakhiri titik), `vendor: impor-<repo>`,
   `version`, `author`, `license`, `metadata.hermes.category`; badan: `# <slug>`, blok `> Ditulis ulang dari <repo> :: <path>`,
   isi sumber dipangkas ±4.300 B, `## When to Use` (≥2 butir; ambil dari `When to Activate`/`When to Use` sumber bila ada,
   kalau tidak bikin dari deskripsi), baris `- Bukan untuk: ...` (dari `DO NOT USE FOR:` di deskripsi microsoft),
   `## Verifikasi` (≥2 butir) dan `## Rujukan` berisi path sumber.
6. Gate sesudah tulis: `yaml_check.py --laporan`, `skill_lint.py --laporan`, `benturan.py --atas 80`.
   Perbaiki lalu ulangi ketiganya sampai bersih / benturan turun.

## Deskripsi: aturan yang membuat gate lulus

- **Jangan potong kalimat sumber di 58 char.** Kalimat sumber berakhir di tengah frasa ("...applications with.") dan
  kehilangan nama layanan; kalau field sumbernya block scalar (`|`), hasilnya literal `Use when |` dan SEMUA skill itu
  jadi kembar satu sama lain (1076 benturan palsu).
- **Bentuk dari token pembeda**: `Use when <layanan> (<bahasa>).` — buang pengisi bersama (`use when`, `azure`, `aks`,
  `SDK`, `resource manager`). Contoh: `azure-ai-translation-text-py` → `Use when translation text (Python).`
- **`benturan.py` menghitung `difflib.SequenceMatcher(...).ratio()` atas `description.lower()`**; ambang lapor 0,86.
  Membuang satu token bersama (`SDK`) menurunkan pasangan 0,861 → 0,853 dan lolos. Bahasa di dalam kurung lebih buruk
  daripada tanpa kurung untuk pasangan yang hanya beda bahasa; jangan taruh bahasa di depan.
- **Apostrof** di kutip tunggal memutus YAML (`an Azure application's ...`) → ganti dengan `''` atau buang apostrof.
- **Selalu akhiri titik**; `skill_lint` menghitung `deskripsi:tanpa-titik` per berkas.

## Jebakan

- Nama skill Microsoft sudah unik lintas pustaka; nama ECC bertabrakan (`api-design`, `deep-research`) → beri prefiks
  `hx-` untuk sumber ECC, biarkan nama asli untuk Microsoft.
- Satu repo sering menduplikasi skill di beberapa root (`.agents/skills/<x>`, `skills/<x>`, `docs/ja-JP/skills/<x>`).
  Dedup per slug, pilih satu path (utamakan yang berbahasa Inggris dan punya `When to Activate`).
- Jangan buang `## When to Use` sumber saat memangkas 4 KB — potong dari ekor, atau pangkas per bagian.
- 22 benturan sisa (pasangan SDK Azure yang sangat mirip) tidak hilang otomatis; tulis tangan deskripsinya
  ("Use when MySQL Flexible Server (.NET)." vs "Use when Azure SQL Database servers (.NET).") — 20-an entri, satu putaran.
- Melaporkan "130 skill baru" tanpa menyebut bahwa itu output pipeline (bukan tulisan tangan) menyesatkan operator;
  sebut jumlah, contoh nama, angka gate, dan bedanya.
