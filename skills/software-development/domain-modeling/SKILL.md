---
name: domain-modeling
description: "Use when sharpening a project's domain model and glossary."
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- ddd
- domain-model
- glossary
- adr
triggers:
- istilah domain bentrok atau kabur
- mengubah GLOSSARY.md / bounded context
- menilai perlu ADR
dependencies:
- GLOSSARY.md
- docs/adr/
- GLOSSARY-FORMAT.md
- ADR-FORMAT.md
metadata:
  hermes:
    category: software-development
---

# Domain Modeling

## When to Use

Gunakan skill ini saat model domain sedang **diubah atau dipertajam**, bukan sekadar dibaca.

- Pengguna memakai istilah yang bertentangan dengan `GLOSSARY.md`, atau memakai satu kata untuk dua konsep (mis. "account" = Customer vs User).
- Sedang mendesain bounded context, aggregate, relasi entitas, atau aturan kapan suatu kejadian terjadi.
- Perlu memutuskan apakah sebuah keputusan layak menjadi ADR (sulit dibalik, mengejutkan, hasil trade-off nyata).

- Bukan untuk: membaca `GLOSSARY.md` sekadar untuk kosakata (itu kebiasaan satu baris skill lain), menulis spesifikasi API/README, atau dokumentasi implementasi; bukan pula pengganti sesi coding biasa.

## Alur kerja

1. Baca `GLOSSARY.md` (atau `GLOSSARY-MAP.md` + glossary per konteks) dan `docs/adr/` yang ada sebelum mengubah istilah apa pun.
2. Saat pengguna memakai istilah yang konflik, sebut konfliknya eksplisit dan minta pilihan: "Glossary mendefinisikan cancellation = X, Anda tampak memaksudkan Y. Mana yang benar?"
3. Pertajam istilah kabur menjadi istilah kanonik tunggal; jangan biarkan sinonim liar tumbuh.
4. Uji relasi dengan skenario konkret yang menekan edge case (pembatalan sebagian, refund sebagian, retry).
5. Cocokkan klaim pengguna dengan kode (`rg`), lalu angkat kontradiksinya.
6. Tulis istilah yang sudah disepakati ke `GLOSSARY.md` saat itu juga, mengikuti `GLOSSARY-FORMAT.md`; tanpa detail implementasi.
7. Uji tiga syarat ADR; hanya tulis ADR bila ketiganya benar, mengikuti `ADR-FORMAT.md`.
8. Verifikasi: cari sisa istilah lama atau definisi yang saling bertabrakan.

## Perintah kunci

```bash
rg --files -g 'GLOSSARY*.md' -g 'docs/adr/*.md'
rg -n "cancellation|refund|account" GLOSSARY.md docs/adr src | head -40
ls docs/adr | sort
sed -n 1,60p GLOSSARY.md
mkdir -p docs/adr   # hanya saat ADR pertama benar-benar dibutuhkan
```

## File structure

Most repos have a single [bounded context](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Create files lazily: only when you have something to write. If no `GLOSSARY.md` exists, create one when the first term is resolved. If no `docs/adr/` exists, create it when the first ADR is needed.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"

### Update GLOSSARY.md inline

When a term is resolved, update `GLOSSARY.md` right there. Don't batch these up: capture them as they happen. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

## Jebakan

- `GLOSSARY.md` bukan spec, scratch pad, atau gudang keputusan implementasi; hanya glossary.
- Jangan menunda pembaruan glossary sampai akhir sesi; tulis saat istilah disepakati.
- Jangan menawarkan ADR untuk keputusan yang mudah dibalik atau tidak mengejutkan.
- Repo multi-konteks memakai `GLOSSARY-MAP.md`; jangan menimpa glossary root sebagai pengganti glossary konteks.
- Satu istilah bisa sah berbeda antar bounded context; selalu sebut konteksnya.
- Jangan "merapikan" definisi lama yang masih dipakai kode tanpa menanyakan dampaknya.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menghapus entri glossary/ADR lama; tandai usang beserta penggantinya.
- Jangan mengarang keputusan arsitektur; ADR hanya merekam trade-off yang benar-benar terjadi.
- Bila pengguna hanya ingin penjelasan konsep, jawab tanpa memaksa perubahan file.

## Kriteria selesai

- Istilah baru/berubah tertulis di `GLOSSARY.md` dengan definisi yang bebas detail implementasi.
- Setiap kontradiksi istilah atau kode sudah dijawab atau dicatat sebagai pertanyaan terbuka.
- ADR dibuat hanya bila ketiga syarat terpenuhi; bila tidak, alasannya disebut.
- Pencarian istilah lama tidak menemukan sisa yang bertentangan.

## Sumber

- https://martinfowler.com/bliki/BoundedContext.html
- https://martinfowler.com/bliki/DomainDrivenDesign.html
- https://adr.github.io/
- `GLOSSARY-FORMAT.md` / `ADR-FORMAT.md` (berkas lokal skill ini)
