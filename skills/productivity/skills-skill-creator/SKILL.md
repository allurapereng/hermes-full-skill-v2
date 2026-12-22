---
name: skills-skill-creator
description: "Use when benchmarking a skill with eval-viewer."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [skill-creator, eval, benchmark, trigger-rate, viewer, anthropic]
triggers:
  - "jalankan eval-set skill lalu lihat benchmark"
  - "aggregate_benchmark.py atau generate_review.py"
  - "ukur trigger rate dan perbaiki description"
  - "skill-creator eval loop / iteration-N"
dependencies: [python3, claude CLI (claude -p), scripts/run_eval.py, scripts/aggregate_benchmark.py, eval-viewer/generate_review.py]
metadata:
  hermes:
    category: productivity
---

# Skill Creator — jalur evaluasi & benchmark

Port dari `skill-creator` Anthropic. Skill ini memegang **loop pengukuran**: bikin eval set,
jalankan trigger test, agregasi skor, buka viewer, perbaiki skill, ulangi.

Pembagian jalur (jangan tumpang tindih):
- Menulis/mengaudit SKILL.md Hermes native (frontmatter Hermes, gerbang lint) →
  `development/hermes-skill-creator`.
- Membuat workspace skill cepat → `agent/skill-creator`.
- Mengukur skill yang sudah ada dengan eval-set + benchmark → **skill ini**.

Fakta format dari dokumentasi resmi yang dipakai loop ini: `name` hanya huruf kecil, angka,
dan tanda hubung; `description` dimuat ke system prompt di awal sehingga harus memuat *apa* dan
*kapan* dipakai; body `SKILL.md` dijaga di bawah 500 baris; file pendukung dimuat on-demand
(progressive disclosure); skrip dijalankan lewat bash tanpa memuat isinya ke konteks.

## When to use

- Ada skill yang perlu diuji: apakah trigger tepat, apakah output lulus assertion.
- User minta benchmark/eval-set, atau menyebut `run_eval.py`, `aggregate_benchmark.py`,
  `eval-viewer`, `iteration-N`.
- Deskripsi skill terlalu generik dan perlu diukur false-positive/false-negative-nya.
- Mau membandingkan dua iterasi skill dengan bukti kuantitatif, bukan opini.

**Bukan untuk:** menulis SKILL.md Hermes dari nol (`development/hermes-skill-creator`);
membuat skill untuk proyek pengguna (`agent/skill-creator`); audit keamanan isi skill.

## Struktur folder

```
skill-name/
├── SKILL.md          (wajib: frontmatter + instruksi)
├── scripts/          (run_eval.py, aggregate_benchmark.py, package_skill.py, quick_validate.py)
├── references/       (asli.md, schemas.md)
├── agents/           (analyzer.md, comparator.md, grader.md)
└── eval-viewer/      (generate_review.py, viewer.html)
```

## Langkah kerja

1. **Tentukan pertanyaan ukur.** Tulis 1 kalimat: "apakah skill X trigger untuk query A dan
   tidak trigger untuk query B". Kalau tidak bisa dinyatakan begitu, eval set belum siap.
2. **Susun eval-set JSON** berisi pasangan query positif (harus trigger) dan negatif (harus
   tidak trigger). Campur yang dekat batas (mirip nama skill lain) — di situlah kegagalan nyata.
3. **Jalankan trigger eval.**
   ```bash
   python3 scripts/run_eval.py --eval-set evals.json --skill-path <dir-skill> \
     --runs-per-query 3 --trigger-threshold 0.5 --num-workers 10 --verbose
   ```
   `--description` menimpa deskripsi untuk eksperimen tanpa menyentuh file. `--runs-per-query`
   >1 diperlukan karena satu run tidak cukup untuk mengukur stabilitas.
4. **Agregasi.**
   ```bash
   python3 scripts/aggregate_benchmark.py <workspace>/iteration-1 --skill-name <nama> \
     --skill-path <dir-skill>
   ```
   Output default `benchmark.json` di folder itu; `--output` untuk path lain.
5. **Buka viewer** dengan hasil kualitatif + kuantitatif:
   ```bash
   python3 eval-viewer/generate_review.py <workspace>/iteration-1 --skill-name <nama> \
     --benchmark <workspace>/iteration-1/benchmark.json --port 3117
   # atau statis: --static review.html --previous-workspace <workspace>/iteration-0
   ```
   `--previous-workspace` menampilkan output + umpan balik iterasi sebelumnya.
   Port 3117 sudah terpakai → ganti `--port` atau pakai `--static`.
6. **Baca hasil, perbaiki skill**, lalu ulangi dari langkah 3 dengan `iteration-N+1`.
   Perbaikan yang sah: mempersempit/memperjelas `description`, memindah detail ke `references/`,
   menambah contoh masuk/keluar. Perbaikan yang tidak sah: menghapus kapabilitas atau menjanjikan
   hal yang tidak pernah dijalankan skrip.
7. **Validasi & paket.** `python3 scripts/quick_validate.py <dir-skill>`;
   `python3 scripts/package_skill.py <dir-skill>`; cek `scripts/improve_description.py` bila
   deskripsi masih gagal trigger. Target: trigger benar tinggi, false positive rendah, dan
   output lulus assertion — bukan skor aggregate saja.

## Contoh

```bash
# 1) eval trigger untuk skill pemetaan yang deskripsinya terlalu luas
python3 scripts/run_eval.py --eval-set evals.json --skill-path ~/.hermes/skills/productivity/maps \
  --runs-per-query 5 --trigger-threshold 0.5 --verbose

# 2) bandingkan dua iterasi di viewer
python3 eval-viewer/generate_review.py /tmp/skill-evals/iteration-2 \
  --skill-name maps --benchmark /tmp/skill-evals/iteration-2/benchmark.json \
  --previous-workspace /tmp/skill-evals/iteration-1
```

## Edge case

- **Eval set cuma 2 query** → skor tidak bermakna. Minimal belasan query, sertakan negatif.
- **`claude -p` tidak ada / belum login** → `run_eval.py` gagal total. Cek `claude --version`;
  pakai `--model` bila perlu. Jangan mengarang hasil eval.
- **Semua query trigger (atau tidak satu pun)** → deskripsi terlalu luas/sempit, bukan model
  yang salah. Perbaiki kalimat "Use when ..." lalu ukur ulang.
- **Skor naik tapi output rusak** → aggregate hanya angka; viewer tetap harus dibaca.
- **Skill > 500 baris** → pindahkan detail ke `references/`, sisakan pointer.
- **Menyebut JSON/assertion ke user non-teknis** → jelaskan dulu; jangan asumsikan paham istilah.

## Guardrail

- Jangan mengubah skill hanya karena skor aggregate; perubahan harus bisa ditelusuri ke query
  yang gagal.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Backup `SKILL.md` sebelum iterasi besar; simpan `benchmark.json` tiap iterasi sebagai bukti.
- Jangan mengklaim "terbukti lebih baik" tanpa dua angka: sebelum dan sesudah, dengan skrip sama.

## Kriteria selesai

- [ ] Eval set punya query positif dan negatif, dan dijalankan ≥1× dengan `runs-per-query ≥3`.
- [ ] `benchmark.json` + viewer dibaca; skor sebelum/sesudah dicatat.
- [ ] `quick_validate.py` lolos dan `package_skill.py` menghasilkan arsip.
- [ ] Perubahan skill dirangkum dalam 1-2 baris alasan yang merujuk query gagal.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- https://platform.claude.com/docs/en/build-with-claude/skills-guide
