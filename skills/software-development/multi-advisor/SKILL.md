---
name: multi-advisor
description: "Use when a decision needs a multi-persona board."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [advisor, board, personas, decision, dissent, synthesis]
triggers:
  - "keputusan produk/investasi/teknis butuh beberapa sudut pandang"
  - "butuh sintesis konsensus dan divergensi antar-perspektif"
  - "ingin menantang rencana dengan lensa first principles, moat, UX, platform"
  - "menyiapkan board persona untuk topik yang spesifik"
metadata:
  hermes:
    category: software-development
---
# Multi advisor

## When to Use

- Keputusan yang perlu pareceres dari área berbeda (produk, investasi, teknis, strategis) lalu sintesis divergensinya.
- User bertanya "haruskah saya …?" dan jawaban satu lensa terasa datar; butuh konsensus + tensi yang dijaga.
- Butuh format keluaran dengan posisi tiap persona, risiko non-obvious, dan next action 0/30/90 hari.

- Bukan untuk: delegasi kode nyata atau orkestrasi subagent (`subagent-orchestrator`), riset pasar berbukti (`market-research`), atau nasihat hukum/medis/finansial mengikat. Untuk debat dua opsi saja pakai `agent-debate`; untuk penilaian ide awal pakai `idea-refine`.

## Alur kerja

1. **RECEBER**: tulis ulang pertanyaan user secara presisi (satu kalimat).
2. **CLASSIFICAR**: jenis pertanyaan — produto, investimento, tecnico, estrategico.
3. **SELECIONAR**: pilih board yang cocok (mis. PRODUCT_BOARD: Jobs + product-inventor + Karpathy; tambah sam-altman untuk timing, warren-buffett untuk sustainabilitas).
4. **CONSULTAR**: tiap anggota bicara dengan suaranya sendiri; persona adalah simulasi perspektif yang dinyatakan jelas, bukan kutipan nyata.
5. **IDENTIFICAR**: consensos, divergencias e tensões; jangan paksakan konsensus palsu.
6. **SINTETIZAR**: visão consolidada + recomendação final + risco não-óbvio + próximo passo.

## Perintah nyata

```sh
# cek apakah CLI delegasi tersedia (untuk menjalankan persona paralel)
command -v claude codex grok opencode 2>/dev/null || echo "tanpa CLI: lakukan lensa dalam satu respons"
```

```sh
# bila memakai file board lokal, kumpulkan dalam satu berkas sebelum disintesis
mkdir -p .board
ls .board/
```

## Template keluaran

```md
## Multi-Advisor: [Topico]

**Board Ativo:** [personas escolhidas]
**Questao:** [reformulada precisamente]

---

## [Persona 1] — [Angulo Principal]

[Perspectiva completa, como simulação claramente identificada da perspectiva]
**Posicao:** [Favoravel/Contrario/Neutro + por que]

---

## Sintese Do Board

**CONSENSO:**
- [ponto em que todos concordam]

**DIVERGENCIA PRINCIPAL:**
- [persona A]: [posicao]
- [persona B]: [posicao contraria]
- [por que e importante esta tensao]

**RECOMENDACAO FINAL:**
[1-3 paragrafos de sintese decisoria — o que um CEO inteligente faria]

**RISCO NAO-OBVIO:**
[o que o board viu que o usuario provavelmente nao viu]

**PROXIMA ACAO:**
1. [acao imediata]
2. [acao em 30 dias]
3. [acao em 90 dias]
```

Contoh pemakaian: `Usuario: "Devo adicionar IA generativa ao meu SaaS de contabilidade?"` → `Board: PRODUCT_BOARD (Jobs + product-inventor + Karpathy) + sam-altman (timing de mercado) + warren-buffett (sustentabilidade economica)`.

## Gaya persona (ringkas)

- **Jobs / product**: mulai "Qual e a experiencia que o usuario vai ter?"; tanya "Isso e bonito? Isso e simples?"; tekankan interseksi teknologi/humaniora.
- **First principles / engineer**: mulai "O problema real aqui e..."; tanya "Por que isso precisa ser assim?"; tekankan skala fisik, orde magnitudo, manufaturabilidade.
- **Buffett / investor**: mulai "Você compraria isso por 10 anos?"; tanya "Qual e o moat? Quem e Mr. Market aqui?"; tekankan free cash flow, durabilidade, psikologi.
- **Platform / scale**: mulai "Qual e o sistema aqui?"; tanya "Como isso escala para 1 bilhao de usuarios?"; tekankan platform, efek jaringan, feedback loop.

## Jebakan

- Persona adalah **simulasi perspektif**, bukan opini terkini atau endosemen orang nyata; tulis itu di keluaran dan jangan mengarang kutipan.
- Jangan mengirim konteks yang tak perlu atau rahasia ke agen lain; bila delegasi tidak tersedia, lakukan lensa dalam satu respons.
- Konsensus antar-jawaban model yang sama bukan validasi independen; keputusan finansial/hukum butuh bukti terkini dan review.
- Semua setuju = sinyal kurang menantang; cari tensi yang jujur.
- Jangan memilih 6 persona kalau 3 cukup — board gemuk mengaburkan sintesis.
- Divergensi harus disebut sumbernya (persona mana, alasannya), bukan diratakan diam-diam.

## Verifikasi

- Keluaran memuat sekurangnya satu konsensus, satu divergensi, dan satu risiko non-obvious.
- Tiap persona punya posisi eksplisit dan nada yang berbeda (bukan suara yang sama diulang).
- Jalankan ulang dengan topik sama: rekomendasi boleh berbeda, tetapi struktur dan bukti pendukung lengkap.

## Rujukan

- references/asli.md

## Sumber

- https://github.com/sickn33/antigravity-awesome-skills/tree/main/skills/multi-advisor
- https://github.com/sickn33/antigravity-awesome-skills/blob/main/skills/multi-advisor/SKILL.md
