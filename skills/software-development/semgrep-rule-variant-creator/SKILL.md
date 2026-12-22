---
name: semgrep-rule-variant-creator
description: "Port Semgrep rules across programming languages."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [semgrep, sast, static-analysis, rule-porting, testing]
triggers:
  - mem-porting aturan Semgrep ke bahasa target baru (Go, Java, Python, dll.)
  - membuat varian rule per-bahasa dari pola vuln universal
  - memperluas cakupan rule di codebase poliglot
dependencies:
  - Semgrep CLI terpasang (semgrep --version)
  - File rule YAML asli + daftar bahasa target
  - Compiler/parser bahasa target untuk uji sintaks (opsional)
metadata:
  hermes:
    category: software-development
    tags: [semgrep, sast, rule-porting]
    related_skills: [hx-ast-grep]
---

# Semgrep rule variant creator — port rule lintas bahasa

Port aturan Semgrep yang sudah ada ke bahasa lain **lewat siklus 4 fase per
bahasa**: applicability → test-first → rule → validasi. Jangan menerjemahkan
YAML kata per kata; AST tiap bahasa berbeda.

## When to use

- Mem-porting aturan Semgrep ke satu atau lebih bahasa target (mis. Go dan Java).
- Membuat varian per-bahasa dari pola kerentanan universal atau memperluas cakupan di codebase poliglot.
- Menerjemahkan rule antar bahasa yang punya konstruk setara (query builder, ORM, sink library).
- Ingin memverifikasi apakah suatu pola keamanan benar-benar berlaku di bahasa target.

**Bukan untuk:** membuat rule Semgrep baru dari nol (pakai `semgrep-rule-creator`);
menjalankan rule yang sudah ada ke codebase (pakai `semgrep --config`); variasi
sintaks kecil dalam bahasa yang sama; bahasa yang polanya tidak punya padanan
semantis.

## Alur kerja

Kerjakan **per bahasa sampai tuntas** sebelum lanjut ke bahasa berikutnya.

```
FOR EACH target language:
  Phase 1: Applicability Analysis → verdict
  Phase 2: Test Creation (test-first)
  Phase 3: Rule Creation
  Phase 4: Validation
```

### Fase 1 — Applicability

Jawab tiga hal dan tulis verdict:
1. Apakah kelas kerentanannya ada di bahasa target?
2. Apakah konstruk/API/library padanannya ada?
3. Apakah semantiknya cukup mirip untuk deteksi bermakna?

Verdict: `APPLICABLE`, `APPLICABLE_WITH_ADAPTATION`, atau `NOT_APPLICABLE`
(catat alasannya dan lewati bahasa itu).

### Fase 2 — Test-first

Tulis file uji **sebelum** rule. Minimal 2 kasus rentan (`ruleid:`) dan 2 kasus
aman (`ok:`) dengan idiom bahasa target, plus edge case khas bahasa.

```go
// ruleid: sql-injection-golang
db.Query("SELECT * FROM users WHERE id = " + userInput)

// ok: sql-injection-golang
db.Query("SELECT * FROM users WHERE id = ?", userInput)
```

### Fase 3 — Rule

1. Dump AST target: `semgrep --dump-ast -l go test-file.go`.
2. Terjemahkan pola ke sintaks target (metavariable, `metavariable-regex`, `patterns`, `pattern-either`, `pattern-inside`).
3. Perbarui metadata: `languages:`, `message`, `id` unik, `severity`, `metadata`.
4. Adaptasi idiom: string interpolation vs `fmt.Sprintf`, `+`, parameterized query, ORM.

### Fase 4 — Validasi

```bash
semgrep --validate --config sql-injection-golang.yaml
semgrep --test --config sql-injection-golang.yaml sql-injection-golang.go
semgrep --test --config sql-injection-golang.yaml .   # cari *.yaml + fixture sejajar
```

Output wajib `All tests passed`; bila taint rule bermasalah:

```bash
semgrep --dataflow-traces -f sql-injection-golang.yaml sql-injection-golang.go
```

### Struktur keluaran

```
sql-injection-golang/
├── sql-injection-golang.yaml
└── sql-injection-golang.go
sql-injection-java/
├── sql-injection-java.yaml
└── sql-injection-java.java
```

## Perintah nyata

```bash
# Versi & lokasi CLI
semgrep --version

# Dump AST bahasa target (lihat bagaimana operator diparse)
semgrep --dump-ast -l java Example.java

# Uji rule sambil menampilkan dataflow taint
semgrep --config sql-injection-golang.yaml --dataflow-traces sql-injection-golang.go

# Bandingkan hasil rule asli vs varian pada fixture yang sama
semgrep --config rule-original.yaml --json fixture.py > /tmp/asli.json
semgrep --config rule-target.yaml  --json fixture.go > /tmp/varian.json
jq '.results | length' /tmp/asli.json /tmp/varian.json
```

## Pola YAML penting

```yaml
rules:
  - id: sql-injection-golang
    languages: [go]
    severity: ERROR
    message: User input digabung ke query SQL; gunakan placeholder parameter.
    metadata:
      category: security
      confidence: MEDIUM
    patterns:
      - pattern: $DB.Query($Q, ...)
      - pattern-either:
          - pattern: $DB.Query($Q + $X, ...)
          - pattern: $DB.Query(fmt.Sprintf($Q, ...), ...)
```

## Jebakan

- **Applicability wajib**: "struktur polanya sama" bukan bukti; AST dan semantik bisa berbeda.
- **Test dulu, rule belakangan**: rule tanpa fixture rentan sama dengan belum diuji.
- **Semua test harus lulus**: "hampir semua lulus" dicegah; satu `ok:` yang ikut match = false positive.
- **Satu bahasa satu siklus**: membuat semua varian lalu menguji sekaligus membuat error menumpuk.
- **Taint vs pattern matching**: pemilihan mode yang salah bikin rule terlalu luas atau buta.
- **Pola terlalu ketat pada nama**: library wrapper/alias butuh `pattern-either` atau metavariable.
- **`id` bentrok antar varian**: prefix dengan nama bahasa (`sql-injection-java`).
- **Fixture berisi kode berbahaya**: fixture adalah data tak tepercaya; jangan dijalankan.
- **Referensi upstream tidak dibundel**: `applicability-analysis.md`, `language-syntax-guide.md`, `workflow.md`, dan skill `semgrep-rule-creator` adalah material eksternal; jangan mengklaim langkahnya dijalankan tanpa membaca sumbernya.

## Verifikasi

- `semgrep --validate` bersih dan `semgrep --test` mencetak `All tests passed` (catat exit code).
- Jumlah `ruleid:` yang match = jumlah anotasi `ruleid:`; tidak ada `ok:` yang ikut match.
- Ulangi `semgrep --test` dua kali; hasil identik.
- Simpan versi Semgrep yang dipakai dan perintah persisnya di laporan.

## Sumber

- https://semgrep.dev/docs/writing-rules/rule-syntax
- https://semgrep.dev/docs/writing-rules/testing-rules
- https://semgrep.dev/docs/writing-rules/overview
- https://semgrep.dev/playground

## Referensi lokal

- `references/asli.md` — workflow lengkap, rasionalisasi yang ditolak, quick reference
- Panduan eksternal (tidak dibundel): `applicability-analysis.md`, `language-syntax-guide.md`, `workflow.md`, `semgrep-rule-creator`
