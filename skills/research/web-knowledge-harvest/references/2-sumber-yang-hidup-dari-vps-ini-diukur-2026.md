# 2. Sumber yang hidup dari VPS ini (diukur 2026-11-30)

## 2. Sumber yang hidup dari VPS ini (diukur 2026-11-30)

| Sumber | Cara | Hasil ukur |
|---|---|---|
| arXiv (cs.CR) | Atom API `export.arxiv.org/api/query?search_query=cat:cs.CR&sortBy=submittedDate` | **15 item**, 0,1 dtk, terbaru 27 Nov |
| CISA KEV | JSON `known_exploited_vulnerabilities.json` | **40 item** terbaru (dari 1,9 MB), 0,3 dtk |
| GitHub Advisories | `api.github.com/advisories?per_page=30` | **30 item**, 0,9 dtk — **hari ini 200 tanpa token** (dulu 403 rate limit; perlakukan sebagai naik-turun) |
| oss-sec | `seclists.org/rss/oss-sec.rss` | 15 item, 0,1 dtk, terbaru **hari ini** |
| full-disclosure | `seclists.org/rss/fulldisclosure.rss` | 15 item, terbaru 19 Nov |
| CISA advisories | `cisa.gov/cybersecurity-advisories/all.xml` | 30 item — **403 dengan curl default, 200 dengan UA browser** |
| Project Zero | Atom blogspot | 10 item, 0,5 dtk |
| Trail of Bits | `blog.trailofbits.com/feed/` | 20 item, 0,3 dtk |
| Exploit-DB | DataTables JSON + `X-Requested-With` | **49.450 records**, tapi **dibatasi per-IP** setelah beberapa permintaan cepat |
| OSV.dev | `POST /v1/query` (bukan feed) | lookup paket, mis. `lodash:npm` → 10 vuln |

Mati/terbatas (jangan dianggap rusak alatnya):

| Sumber | Status terukur |
|---|---|
| `rekt.news/rss/` | **500** (sudah lama; pakai full-disclosure sebagai ganti) |
| `l2beat.com/blog/rss.xml` | **404** |
| `feeds.reuters.com/...` | DNS mati (Name or service not known) |
| `raw.githubusercontent.com/DeFiHackLabs/.../README.md` | **404** (path berubah; bukan 403 seperti dulu) |
| `github.com/advisories` (HTML) | 200 (223 KB) — untuk dibaca manusia, bukan diparse |

Total `harvest.py --uji`: **8/9 sumber sehat dalam 3,2 detik**.

