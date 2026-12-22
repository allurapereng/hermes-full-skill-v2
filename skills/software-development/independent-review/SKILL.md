---
name: independent-review
description: "Use when a change needs an independent pre-ship review."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [review, release-gate, codex, claude-code, grok, verification]
triggers: ["before shipping or deploying this change", "get an independent review of this diff", "run a fresh reviewer on this branch", "check this fix before push", "review.py dry run"]
metadata:
  hermes:
    category: software-development
---

# Independent review — the gate before a change ships

**Sesi yang menulis kode tidak pernah membersihkannya.** Reviewer segar yang belum melihat build
membaca perubahan untuk apa yang akan memblokir atau merusak. Berlaku di semua ukuran: perbaikan satu
baris yang dikirim tetap dapat round singkat, bukan tanpa round.

## When to use

- Sebelum "ship it", deploy, atau rilis; sebelum push ke branch yang men-deploy.
- Saat user minta "independent review", atau setelah setiap perbaikan sampai satu round bersih.
- Bukan untuk: review gaya/format yang bisa dicek linter, review oleh penulis perubahan itu sendiri,
  atau review kepatuhan/legal. Untuk review kode biasa sebelum merge, `code-review-and-quality` cukup.

## Batas operasional

Jaga scope, sandbox, kredensial, dan approval dari user/host. Minta izin sebelum mendelegasikan,
mengekspos file proyek ke provider lain, mengaktifkan connector/hook, memakai layanan berbayar, atau
deploy. Contoh pakai input sintetis/redacted. Review keamanan bersifat statis dan defensif.

## Reviewer & isolasi

- `python <skill dir>/scripts/review.py --check` melihat CLI reviewer yang terpasang (Codex, Claude
  Code, Grok).
- Reviewer harus sesi segar, bukan resume/fork/subagent; tool read-only, MCP/connector mati, memori
  mati, effort tinggi ke atas.
- Instruksi repo (AGENTS.md/release docs) didahulukan untuk reviewer, fallback, bar, dan rentang rilis.
- Bila tidak ada CLI lain, sesi segar dari model yang sama tetap dijalankan; membangun sesi sendiri
  tidak boleh.

## Alur kerja

1. Tentukan subjek dari git (commit belum rilis + perubahan uncommitted).
2. Tulis brief ke file (bukan inline): subjek, batas, pertanyaan, format keluaran.
3. Jalankan `review.py` satu round; `--dry-run` untuk cek tanpa memanggil model.
4. Baca laporan: numbered list, klaim + `file:line` + perubahan yang diminta, diurutkan.
5. Perbaiki; round berikutnya memakai subjek yang sama sampai bersih.
6. Bila reviewer tak tersedia: `--subject-only` menulis subjek+prompt untuk sesi read-only segar.

## Perintah nyata

```sh
git log --oneline $RELEASED..HEAD               # commit yang belum rilis
git diff $RELEASED...HEAD --stat                # bentuk perubahannya
git status --porcelain -uall                    # perubahan uncommitted, per file

python3 scripts/review.py --check               # CLI reviewer mana yang ada
python3 scripts/review.py --help                # semua flag (--effort, --model, --exclude)

S="$(mktemp -d)"
python3 scripts/review.py \
  --brief "$S/review-001-brief.md" --cwd . \
  --subject "origin/PROD..HEAD" --out "$S/review-001.md" < /dev/null
echo "exit=$?"   # 2: round gagal (panjang/event check); 3: reviewer kehabisan kuota
```

```sh
# tanpa CLI reviewer: tulis subjek + prompt lalu berikan ke sesi read-only terpisah
python3 scripts/review.py --subject-only --subject "HEAD^!" --cwd . --out "$S/review-001.md"
```

## Aturan kerja

- Review sebelum setiap rilis, seberapa hijau pun test.
- Review sebelum setiap push ke branch yang men-deploy; push menutup round.
- Satu round berjalan beberapa menit pada effort tinggi; jalankan di background.
- Cari sequence konkret: langkah literal, apakah sistem mengizinkan, siapa pelakunya dan kenapa.
- Tulis brief dengan format: klaim, bukti `file:line`, perubahan; tanpa pujian, ranked.
- Jangan mengubah, melunakkan, atau menghitung ulang temuan; "no deal"/"tidak ada temuan" harus jujur.

## Jebakan

- Reviewer yang melanjutkan sesi builder mewarisi asumsinya — bukan review independen.
- Brief yang menyebut kesimpulan yang diinginkan ("tolong konfirmasi ini aman") membiaskan hasil.
- `--subject` harus A..B yang tepat; `--net` untuk rentang yang menulis lalu menghapus kode.
- Exit 2 bukan "review bersih"; itu round gagal — jalankan lagi, jangan diabaikan.
- Path yang tidak relevan (catatan kerja) perlu `--exclude` agar subjek tidak membengkak.
- Jangan mengekspos rahasia/pelanggan di brief atau output; redaksi dulu.

## Verifikasi

- `scripts/review.py` pada satu contoh: exit code 0 dan laporan nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Laporan memuat minimal satu klaim dengan `file:line`, atau secara eksplisit menyatakan ruang bersih.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/overlapping-phases.md
- references/reviewer-clis.md
- scripts/review.py, receipts.md, LICENSE

## Sumber

- [phuryn/product-engineering — independent-review](https://github.com/phuryn/product-engineering)
- [Reviewer CLI controls — reviewer-clis.md](https://github.com/phuryn/product-engineering/blob/main/ai-shipping/skills/independent-review/references/reviewer-clis.md)
- [review.py](https://github.com/phuryn/product-engineering/blob/main/ai-shipping/skills/independent-review/scripts/review.py)
