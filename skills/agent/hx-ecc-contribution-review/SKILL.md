---
name: ecc-contribution-review
description: 'Use when reviewing an ECC skill contribution packet.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [ecc, skill-review, contribution, packet, validator]
triggers:
  - "menyusun paket review kontribusi skill ECC dari observasi lokal"
  - "kompilasi observation JSON jadi capsule review berisi bukti dan test"
  - "memeriksa kontradiksi atau klaim TDD sebelum maintainer review"
dependencies:
  - checkout ECC lokal dengan skills/ecc-contribution-review/
  - python3 + PyYAML untuk validasi input dan output packet
metadata:
  hermes:
    category: agent
---

# ecc-contribution-review

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/ecc-contribution-review/SKILL.md` (sumber asli).

# ECC Skill Contribution Review Packet

Use this workflow to prepare skill contribution observations for maintainer review.
This version supports `changeKind: "skill"` with canonical source under `skills/`.
It compiles supplied observations; it does not independently inspect Git,
files, CI, test results, coverage, or referenced evidence. Treat every imported
claim as unverified until a reviewer checks its evidence.

## Workflow

1. Start from the active ECC checkout. Record the branch, base and head, package
   lock, install manifests, catalog generator, skill placement policy, and a
   checkpoint.
2. Identify the canonical source under `skills/` for curated workflows. Keep
   generated, learned, and imported content outside shipped sources.
3. Record the change intent, artifact graph, install coverage, harness copies,
   catalog and registry counts, test phases, coverage, security review,
   budgets, and commit proposal with evidence references.
4. Run the required validators and tests separately. Record exact commands,
   results, and evidence. The compiler does not execute them.
5. Copy the template, then edit the copy to replace every placeholder with
   current observations and references to evidence you gathered. The template
   is intentionally incomplete and must not be treated as an observation.
   After editing it, compile the packet:

   ```bash
   mkdir -p .memory-kit
   cp skills/ecc-contribution-review/templates/contribution-review-observation.json \
     .memory-kit/contribution-review-observation.json
   python3 skills/ecc-contribution-review/scripts/compile_contribution_review.py \
     .memory-kit/contribution-review-observation.json \
     --output .memory-kit/ecc-contribution-review.json
   ```

   `--output` writes a new capsule file in the existing parent directory and
   refuses to overwrite any existing path. The compiler does not create
   directories, modify source files, run tests, update catalogs, commit, push,
   or open a pull request. Exit code 0 means a packet was emitted without
   reported faults or contradictions; review is still required. Exit code 2
   means validation faults, contradictions, or an input/output error. A
   diagnostic packet may still be emitted with exit code 2. Inspect the packet
   and stderr; the exit code alone does not establish whether output exists.

6. Review every reported contradiction and semantic page fault. The compiler
   returns `require_review` for structurally valid input and never approves a
   contribution. It does not prove that supplied claims are true or CI passed.
7. Recompile after changes to HEAD, policy, manifests, catalog, adapters, tests,
   coverage, security findings, or review evidence.

## Local Contract

The packet describes source ownership, generated-root exclusion, install
coverage, normalized harness identity, catalog reconciliation, TDD claims,
security review, validation gates, and a conventional-commit proposal. Runner
proposals are typed argument arrays and remain unexecuted. All generated
authority and external effects remain false.

See [the workflow](docs/WORKFLOW.md), [the design](docs/DESIGN.md), and [the
contract](references/contribution-review-contract.md). The JSON input is an
illustrative fixture, not a current repository observation.

## When to Use

- Menyusun paket review kontribusi skill ECC (`changeKind: "skill"`) dari observasi lokal sebelum maintainer review.
- Butuh kompilasi `contribution-review-observation.json` menjadi capsule `.memory-kit/ecc-contribution-review.json` berisi bukti, hasil test, dan commit proposal.
- Ingin memeriksa kontradiksi, klaim TDD, atau status `require_review` sebelum mengirim review.
- Mau membaca ulang kontrak packet agar review plan tidak salah klaim.

- Bukan untuk: review kode atau audit keamanan repo (pakai `code-review`/`security-audit`), review PR GitHub (pakai `github`), atau menjalankan test/commit/push atas nama compiler (compiler memang tidak mengeksekusi apa pun).

## Alur kerja

1. Kunci identitas checkout: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git merge-base HEAD origin/main`.
2. Siapkan observation dari template (jangan edit template aslinya):
   `mkdir -p .memory-kit && cp skills/ecc-contribution-review/templates/contribution-review-observation.json .memory-kit/contribution-review-observation.json`
3. Isi semua placeholder dengan observasi nyata; jalankan validator/test ECC terpisah dan catat perintah, exit code, serta path evidence.
4. Kompilasi:
   `python3 skills/ecc-contribution-review/scripts/compile_contribution_review.py .memory-kit/contribution-review-observation.json --output .memory-kit/ecc-contribution-review.json`
5. Periksa exit code dan stderr: 0 = packet terbit tanpa fault; 2 = ada fault/kontradiksi (packet diagnostik bisa tetap tertulis). Jangan simpulkan sukses hanya dari exit code.
6. Baca packet (`python3 -m json.tool .memory-kit/ecc-contribution-review.json | head -80`) dan tangani tiap kontradiksi / semantic page fault; status tetap `require_review`.
7. Setelah HEAD, policy, manifest, catalog, adapter, test, coverage, atau evidence berubah, kompilasi ulang ke path output baru.

## Jebakan

- `--output` menolak menimpa path yang sudah ada; pakai nama baru atau pindahkan file lama dulu.
- Compiler tidak membuat parent directory; `mkdir -p` dulu.
- Template sengaja tidak lengkap; jangan dikompilasi mentah sebagai observasi.
- Exit code 0 bukan approval; `require_review` selalu ada.
- Klaim CI/test/coverage tidak diverifikasi compiler; buktinya harus dari eksekusi terpisah.
- Generated, learned, dan imported content harus di luar shipped `skills/`.
- Jalankan dari root checkout ECC; path relatif akan salah bila dipanggil dari folder skill.

## Verifikasi
- Jalankan kompilasi 2× ke dua path output berbeda lalu `sha256sum` keduanya; input sama harus menghasilkan packet identik.
- Uji satu observation yang sengaja kosong/tidak lengkap: harus keluar fault (exit 2) atau pesan error jelas, bukan packet bersih.
- Periksa `stderr` dan `python3 -m json.tool .memory-kit/ecc-contribution-review.json`; exit code saja tidak membuktikan isi packet benar.
- Ulangi dengan satu klaim test yang sengaja dipalsukan; reviewer/validator harus menandainya, bukan meloloskannya.

## Sumber
- https://github.com/affaan-m/ECC
- https://github.com/affaan-m/ECC/tree/main/skills/ecc-contribution-review
- https://www.conventionalcommits.org/en/v1.0.0/
- https://docs.claude.com/en/docs/claude-code/skills
