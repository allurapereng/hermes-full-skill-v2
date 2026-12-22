---
name: uncle-bob-craft
description: "Use when reviewing code for SOLID, smells and boundaries."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [clean-code, solid, architecture, code-review, refactoring, design-patterns]
triggers: ["Dependency Rule", "pelanggaran SOLID", "code smell rigidity fragility", "batas layer arsitektur", "Clean Architecture review"]
dependencies: ["git", "linter proyek (ruff/eslint)", "radon opsional"]
metadata:
  hermes:
    category: software-development
    related_skills: [code-review-and-quality, security-review]
---

# Uncle bob craft

## When to use

- Review diff/PR: cek **Dependency Rule**, arah dependensi, batas layer, dan pelanggaran SOLID di kode yang berubah.
- Refactor: putuskan apa yang diekstrak, di mana batas ditaruh, apakah design pattern benar-benar dibutuhkan.
- Diskusi arsitektur/proses: Clean Architecture, Clean Coder (saying no, sustainable pace, three-point estimates), Clean Agile (Iron Cross, TDD, pair programming).

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat. Untuk format/sintaks pakai linter proyek; untuk penamaan lokal pakai `@clean-code`; untuk celah keamanan pakai `security-review`.

## Alur

1. Baca diff dulu (`git diff --stat` lalu berkas yang berubah); tanpa itu review hanya tebakan.
2. **Dependency Rule and boundaries** — apakah dependensi mengarah ke dalam (domain/usecase) bukan ke framework/DB/HTTP? Cari import terlarang.
3. **SOLID in context**: Check Single Responsibility, Open/Closed, Liskov, Interface Segregation, Dependency Inversion where they apply to the changed code.
4. **Smells**: Scan for rigidity, fragility, immobility, viscosity, needless complexity/repetition, opacity; list them with file/area.
5. **Tests and craft**: Report observed test coverage and concrete deferred risks; do not infer an author's professionalism or work pace from TODO comments.
6. Prefer **small, single-purpose** functions and classes; use `@clean-code` for naming and structure.
7. Keep **dependencies pointing inward**; put business rules in the center, adapters at the edges.
8. Introduce **design patterns** only when duplication or variation justifies them.
9. Refactor in **small steps** with tests staying green.
10. Tutup dengan 1-2 refactor konkret (extract function, invert dependency) atau nyatakan tidak perlu.

- Interpretation boundary: temuan harus bisa ditunjuk baris/berkasnya; bukan penilaian pribadi atas penulis kode.

## Aturan kerja

- **Code review**: Apply Dependency Rule, boundaries, SOLID, and smell heuristics; suggest concrete refactors.
- **Refactoring**: Decide what to extract, where to draw boundaries, and whether a design pattern is justified.
- **Architecture discussion**: Check layer boundaries, dependency direction, and separation of concerns.
- **Design patterns**: Assess correct use vs cargo-cult or overuse before introducing a pattern.
- **Estimation and professionalism**: Apply Clean Coder ideas (saying no, sustainable pace, three-point estimates).
- **Agile practices**: Reference Clean Agile (Iron Cross, TDD, refactoring, pair programming) when discussing process.
- **Do not use** to replace or override the project's linter, formatter, or automated tests.
- **Use patterns** when they solve a real design problem (e.g., variation in behavior, lifecycle, or cross-cutting concern), not to look "enterprise."
- **Signs of misuse**: Pattern name in every class name, layers that only delegate without logic, patterns that make simple code harder to follow.
- **Rule of thumb**: Introduce a pattern when you feel the third duplication or the second reason to change; name the pattern in code or docs so intent is clear.
- ✅ Use `@clean-code` for naming, functions, comments, and formatting; use this skill for architecture, boundaries, SOLID, smells, and process.
- ✅ In review, name the smell or principle (e.g., "Dependency Rule violation: use case imports from the web framework").
- ✅ Suggest a concrete refactor only when an observed issue warrants it; a clean review may need none (extract, rename, invert dependency).
- ✅ Run the project linter and formatter separately; this skill does not replace them.
- ❌ Do not use this skill to enforce syntax or style; that is the linter's job.
- ❌ Do not add design patterns without a clear duplication or variation reason.

## Perintah kunci

```
Please review this change using Uncle Bob craft criteria (@uncle-bob-craft):
1. Dependency Rule and boundaries — do dependencies point inward?
2. SOLID in context — any violations in the touched code?
3. Smells — list rigidity, fragility, immobility, viscosity, needless complexity/repetition, or opacity.
4. Suggest one or two concrete refactors (e.g., extract function, invert dependency).
Do not duplicate lint/format; focus on structure and design.
```

```
def process(d):
    if d.get("t") == 1:
        d["x"] = d["a"] * 1.1
    elif d.get("t") == 2:
        d["x"] = d["a"] * 1.2
    return d
```

```
def apply_rate_multiplier(amount: float, rate_type: int) -> float:
    if rate_type == 1:
        return amount * 1.1
    if rate_type == 2:
        return amount * 1.2
    return amount

def process(order: dict) -> dict:
    order["x"] = apply_rate_multiplier(order["a"], order.get("t", 0))
    return order
```

## Perintah nyata

```bash
# 1) daftar berkas yang berubah + ukuran diff
git diff --stat origin/main...HEAD
git diff --name-only origin/main...HEAD

# 2) cari import yang mengarah ke luar (pelanggaran Dependency Rule)
grep -rnE "^\s*(from|import)\s+.*(web|http|flask|fastapi|django|sqlalchemy|infra|adapters)" --include=*.py src/domain src/usecases

# 3) kompleksitas & fungsi panjang (smell: needless complexity)
ruff check . --select C901,PLR0912,PLR0915
radon cc -s -n B src/

# 4) inventaris TODO/FIXME sebagai daftar, bukan penilaian penulis
grep -rnE "TODO|FIXME|HACK" --include=*.py src/ | wc -l
```

## Jebakan

- **Avoid cargo cult**: Do not add Factory/Strategy/Repository just because the codebase "should" have them; add them when duplication or rigidity justifies the abstraction.
- Jangan menyimpulkan profesionalisme/kecepatan penulis dari komentar TODO atau jumlah commit.
- `grep` import hanya heuristik: import di dalam fungsi (`import` lokal) atau string dinamis tidak tertangkap; verifikasi manual.
- Refactor besar dalam satu commit mempersulit review — pecah per langkah kecil dengan test hijau.
- Lite mode: kalau `radon`/`ruff` tidak terpasang, jangan mengarang angka; laporkan smell dari pembacaan kode dan sebut alat yang belum dijalankan.

## Rujukan

- references/asli.md
- references/clean-agile.md
- references/clean-architecture.md
- references/clean-coder.md
- references/design-patterns.md
- examples/code-review-checklist.md
- reference.md (versi panjang di direktori skill)

## Sumber

- https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html
- https://github.com/ryanmcdermott/clean-code-javascript
- https://refactoring.guru/design-patterns

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
