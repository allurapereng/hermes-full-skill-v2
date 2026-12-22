---
name: arxiv
description: "Use when searching or fetching arXiv papers via API."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, arxiv, papers, api, citations, literature]
triggers: ["search arxiv for papers", "fetch an arxiv abstract by id", "find recent cs.AI papers", "get arxiv bibtex", "cari paper arxiv"]
dependencies: []
metadata:
  hermes:
    category: research
---

# arXiv Research

Search and retrieve academic papers from arXiv's free Atom API — no key, no
dependency, just curl — then read the abstract page or PDF.

## When to use

- "Find papers on X" / "latest in cs.AI" / "papers by author Y".
- You have an arXiv ID and need title, abstract, authors, version, or PDF.
- Building a reading list or BibTeX from arXiv metadata.

**Bukan untuk:** full-text scholarly search across publishers (→ Semantic
Scholar/OpenAlex via their APIs or `parallel-cli`); managing a Zotero library
(→ `zotero-skills` / `zotero-library-curator`); reading local PDFs (→
`ocr-and-documents`); reviewing a paper's claims (→ `paper-review`); citing web
sources (→ `grounded-citations`).

## Quick reference

| Action | Command |
|---|---|
| Search | `curl "https://export.arxiv.org/api/query?search_query=all:QUERY&max_results=5"` |
| By ID | `curl "https://export.arxiv.org/api/query?id_list=2402.03300"` |
| Helper script | `python3 scripts/search_arxiv.py "GRPO reinforcement learning" --max 10` |
| By author / category | `python3 scripts/search_arxiv.py --author "Yann LeCun" --max 5` |
| Abstract page | `web_extract(urls=["https://arxiv.org/abs/2402.03300"])` |
| PDF | `web_extract(urls=["https://arxiv.org/pdf/2402.03300"])` |

`scripts/search_arxiv.py` (verified 2026-12-21: `--id 2402.03300` returned
`2402.03300v3`, 9 authors, cs.CL/cs.AI/cs.LG in ~1 s) accepts `--max`, `--sort
date`, `--author`, `--category`, `--id` (comma-separated).

## Query syntax and paging

- Fields: `ti:` title, `au:` author, `abs:` abstract, `all:` all, `cat:` category.
  Group with parentheses and Boolean operators; quote phrases (`ti:"quantum
  criticality"`). Spaces must be `+` or `%20`; quotes `%22`.
- `sortBy`: `relevance` (default), `lastUpdatedDate`, `submittedDate`;
  `sortOrder`: `ascending` / `descending`.
- `start` is 0-based; `max_results` defaults to 10. **Keep pages small** and page
  with `start`; huge `max_results` values are slow and may be rejected/throttled.
  Do not request tens of thousands of records in one call.

```bash
# Latest 10 in cs.AI
curl -s "https://export.arxiv.org/api/query?search_query=cat:cs.AI&sortBy=submittedDate&sortOrder=descending&max_results=10"
# Multiple IDs at once
curl -s "https://export.arxiv.org/api/query?id_list=2402.03300,2401.12345"
```

## Rate limits (official)

arXiv's legacy API terms: **no more than one request every three seconds and a
single connection at a time**, across all machines you control. See
`https://info.arxiv.org/help/api/tou.html`. For bulk needs use the bulk-data or
OAI-PMH interfaces rather than hammering `/api/query`.

## Reading content

- `https://arxiv.org/abs/{id}` — metadata + abstract (fast).
- `https://arxiv.org/pdf/{id}` — full PDF; `https://arxiv.org/html/{id}` — HTML
  when the paper has one.
- The API returns Atom XML; use the helper script or parse with feedparser.
- Preserve the version suffix you actually read (see below).

## Versioning

- `arxiv.org/abs/1706.03762` resolves to the **latest** version.
- `arxiv.org/abs/1706.03762v1` is that immutable version.
- The API `<id>` element returns the versioned URL (e.g. `…v7`). Cite the version
  you read to avoid citation drift.

## Withdrawn papers

Submissions can be withdrawn/retracted after posting. The `<summary>` carries a
withdrawal notice, metadata may be incomplete, and the DOI/version behavior
changes. Check `https://info.arxiv.org/help/withdraw.html`; always read the
summary before treating a hit as a valid paper.

## Edge case

- **No results** → check field syntax, quote phrases, and whether `cat:` exists;
  arXiv's relevance ranking punishes overly long queries.
- **Old IDs** (`hep-th/0601001`) vs new (`2402.03300`) — both valid; do not
  "fix" one into the other.
- **Rate limit / timeout** → sleep ≥3 s, retry once; do not parallelize.
- **Missing abstract in PDF extraction** → fall back to the abs page/API.
- **Version mismatch** between abstract and PDF → note the version in the answer.
- **Withdrawn paper** → report the withdrawal; do not summarize it as current
  research.

## Guardrail

- Cite the arXiv ID with version and the URL you opened; never fabricate authors
  or dates from memory.
- Distinguish the abstract from the paper's claims — do not attribute results
  you did not read in the text.
- Do not present an unverified secondary summary as the paper's finding.

## Kriteria selesai

- [ ] Paper metadata came from the API or abs page this session.
- [ ] Version suffix recorded; withdrawn status checked.
- [ ] Links point to `abs/` (and `pdf/` where used).

## Sumber

- arXiv API User's Manual (query syntax, paging, sort):
  https://arxiv.org/help/api/user-manual.html
- arXiv API Terms of Use (one request / 3 s, single connection):
  https://info.arxiv.org/help/api/tou.html
- Version availability: https://info.arxiv.org/help/versions.html
- Withdrawal policy: https://info.arxiv.org/help/withdraw.html
- Local test: `scripts/search_arxiv.py --id 2402.03300` → `2402.03300v3`.
