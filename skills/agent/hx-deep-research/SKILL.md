---
name: deep-research
description: "Use when a topic needs cited multi-source research."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-ecc
tags: [agent, research, citations, firecrawl, exa]
triggers: ["deep research report", "multi-source synthesis", "cited research", "investigate topic", "competitive technology scan", "due diligence research"]
dependencies: ["firecrawl MCP atau exa MCP", "akses web"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-market-research", "research/grounded-citations"]
---

# deep-research

> Badan ECC dipertahankan; ditambah pembagian dengan market-research dan penanganan MCP tidak tersedia.

## When to use

- Diminta laporan riset mendalam bersitasi dari banyak sumber web.
- Evaluasi kompetitif/teknologi, uji tuntas perusahaan/investor, atau sintesis 15–30 sumber.
- Pengguna bilang "research", "deep dive", "investigate", atau "what's the current state of".
- **Bukan untuk:** lookup satu fakta cepat (`web_search`); memo keputusan ukuran pasar/kompetitor (pakai `hx-market-research`); review paper akademik (skill paper-review).

## Langkah kerja

1. Klarifikasi 1–2 pertanyaan (tujuan: belajar/keputusan/menulis; sudut pandang); lewati bila pengguna bilang "just research it".
2. Pecah topik jadi 3–5 sub-pertanyaan yang bisa dicari.
3. Cari tiap sub-pertanyaan dengan firecrawl/exa, 2–3 variasi kata kunci; target 15–30 sumber unik; prioritaskan akademik/resmi/berita kredibel.
4. Baca penuh 3–5 sumber kunci (`firecrawl_scrape` / `crawling_exa`), jangan hanya snippet.
5. Sintesis ke struktur: ringkasan eksekutif, tema, takeaways, sources, methodology.
6. Topik lebar: paralelkan 3 subagen (sub-pertanyaan 1–2, 3–4, 5+cross-cutting), lalu sintesis di sesi utama.
7. Serahkan: topik pendek di chat; laporan panjang → ringkasan + takeaways di chat, berkas untuk isi penuh.

## Deep Research

Produce thorough, cited research reports from multiple web sources using firecrawl and exa MCP tools.

### When to Activate

- User asks to research any topic in depth
- Competitive analysis, technology evaluation, or market sizing
- Due diligence on companies, investors, or technologies
- Any question requiring synthesis from multiple sources
- User says "research", "deep dive", "investigate", or "what's the current state of"

### MCP Requirements

At least one of:
- **firecrawl** — `firecrawl_search`, `firecrawl_scrape`, `firecrawl_crawl`
- **exa** — `web_search_exa`, `web_search_advanced_exa`, `crawling_exa`

Both together give the best coverage. Configure in `~/.claude.json` or `~/.codex/config.toml`.

### Workflow

#### Step 1: Understand the Goal

Ask 1-2 quick clarifying questions:
- "What's your goal — learning, making a decision, or writing something?"
- "Any specific angle or depth you want?"

If the user says "just research it" — skip ahead with reasonable defaults.

#### Step 2: Plan the Research

Break the topic into 3-5 research sub-questions. Example:
- Topic: "Impact of AI on healthcare"
  - What are the main AI applications in healthcare today?
  - What clinical outcomes have been measured?
  - What are the regulatory challenges?
  - What companies are leading this space?
  - What's the market size and growth trajectory?

#### Step 3: Execute Multi-Source Search

For EACH sub-question, search using available MCP tools:

**With firecrawl:**
```
firecrawl_search(query: "<sub-question keywords>", limit: 8)
```

**With exa:**
```
web_search_exa(query: "<sub-question keywords>", numResults: 8)
web_search_advanced_exa(query: "<keywords>", numResults: 5, startPublishedDate: "2025-01-01")
```

**Search strategy:**
- Use 2-3 different keyword variations per sub-question
- Mix general and news-focused queries
- Aim for 15-30 unique sources total
- Prioritize: academic, official, reputable news > blogs > forums

#### Step 4: Deep-Read Key Sources

For the most promising URLs, fetch full content:

**With firecrawl:**
```
firecrawl_scrape(url: "<url>")
```

**With exa:**
```
crawling_exa(url: "<url>", tokensNum: 5000)
```

Read 3-5 key sources in full for depth. Do not rely only on search snippets.

#### Step 5: Synthesize and Write Report

Structure the report:

```markdown
# [Topic]: Research Report
*Generated: [date] | Sources: [N] | Confidence: [High/Medium/Low]*

## Executive Summary
[3-5 sentence overview of key findings]

## 1. [First Major Theme]
[Findings with inline citations]
- Key point ([Source Name](url))
- Supporting data ([Source Name](url))

## 2. [Second Major Theme]
...

## 3. [Third Major Theme]
...

## Key Takeaways
- [Actionable insight 1]
- [Actionable insight 2]
- [Actionable insight 3]

## Sources
1. [Title](url) — [one-line summary]
2. ...

## Methodology
Searched [N] queries across web and news. Analyzed [M] sources.
Sub-questions investigated: [list]
```

#### Step 6: Deliver

- **Short topics**: Post the full report in chat
- **Long reports**: Post the executive summary + key takeaways, save full report to a file

### Parallel Research with Subagents

For broad topics, use Claude Code's Task tool to parallelize:

```
Launch 3 research agents in parallel:
1. Agent 1: Research sub-questions 1-2
2. Agent 2: Research sub-questions 3-4
3. Agent 3: Research sub-question 5 + cross-cutting themes
```

Each agent searches, reads sources, and returns findings. The main session synthesizes into the final report.

### Quality Rules

1. **Every claim needs a source.** No unsourced assertions.
2. **Cross-reference.** If only one source says it, flag it as unverified.
3. **Recency matters.** Prefer sources from the last 12 months.
4. **Acknowledge gaps.** If you couldn't find good info on a sub-question, say so.
5. **No hallucination.** If you don't know, say "insufficient data found."
6. **Separate fact from inference.** Label estimates, projections, and opinions clearly.

### Examples

```
"Research the current state of nuclear fusion energy"
"Deep dive into Rust vs Go for backend services in 2026"
"Research the best strategies for bootstrapping a SaaS business"
"What's happening with the US housing market right now?"
"Investigate the competitive landscape for AI code editors"
```

## Contoh

```
Research: "current state of open-weight coding models 2026"
Sub-questions: 1) model terbaru & benchmark 2) lisensi 3) biaya inferensi 4) adopsi industri 5) risiko
Queries: firecrawl_search("open weight coding model benchmark 2026", limit=8)
         web_search_exa("open-weight code model license comparison", numResults=8)
Report: Executive Summary -> 5 themes -> Key Takeaways -> Sources -> Methodology
```

## Edge case

| Gejala | Penanganan |
|---|---|
| MCP firecrawl/exa tidak terpasang | Jangan mengarang. Pakai `web_search`/`web_extract` yang tersedia, atau tulis "MCP tidak tersedia" dan minta konfigurasi. |
| Sumber konflik | Sajikan kedua angka + tanggal + atribusi; tandai belum terverifikasi. |
| Hanya 1 sumber untuk klaim penting | Tandai sebagai verifikasi tunggal, cari sumber kedua. |
| Data lawas | Sebut tahun data; cari sumber ≤12 bulan untuk klaim "saat ini". |
| Paywall/403 | Catat gagal, pakai abstrak/berita kredibel yang mengutip; jangan salin isi berbayar. |
| Buntu total | Tulis "tidak ada sumber relevan" untuk sub-pertanyaan itu. |

## Guardrail

- Setiap klaim penting punya URL sumber; jangan mengarang sitasi.
- Pisahkan fakta, inferensi, estimasi, opini.
- Kutip angka dengan periode dan satuan.
- Jangan mengklaim sudah membaca halaman yang gagal diambil.

## Kriteria selesai

- [ ] Laporan punya ringkasan, temuan bertema, sources, methodology (jumlah query & sumber).
- [ ] Setiap sub-pertanyaan dijawab atau ditandai gap.
- [ ] Klaim tak didukung minimal diberi label.

## Sumber

- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/deep-research/SKILL.md — SKILL.md ECC asal
- https://github.com/firecrawl/firecrawl-mcp-server — firecrawl MCP server
- https://github.com/firecrawl/firecrawl — firecrawl engine
