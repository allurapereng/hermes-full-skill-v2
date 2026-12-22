---
name: page-agent
description: "Use when embedding an in-page AI copilot in your app."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [page-agent, gui-agent, copilot, dom, llm]
triggers:
  - "user ingin menempelkan copilot AI di dalam aplikasinya sendiri"
  - "ingin modernisasi aplikasi lama tanpa menulis ulang frontend"
  - "butuh demo atau evaluasi page-agent dengan LLM lokal/hosted"
  - "ingin agen membaca DOM sebagai teks dan menjalankan instruksi UI"
dependencies: [node, npm, llm-endpoint]
metadata:
  hermes:
    category: web-development
    tags: [page-agent, gui-agent, copilot]
    related_skills: [agent-browser, browser-testing-with-devtools, web-artifacts-builder]
---

# page-agent

alibaba/page-agent (https://github.com/alibaba/page-agent, 17k+ stars, MIT) is an in-page GUI agent written in TypeScript. It lives inside a webpage, reads the DOM as text (no screenshots, no multi-modal LLM), and executes natural-language instructions like "click the login button, then fill username as John" against the current page. Pure client-side — the host site just includes a script and passes an OpenAI-compatible LLM endpoint.

## When to use

- **Ship an AI copilot inside their own web app** (SaaS, admin panel, B2B tool, ERP, CRM) — "users on my dashboard should be able to type 'create invoice for Acme Corp and email it' instead of clicking through five screens".
- **Modernize a legacy web app** without rewriting the frontend — page-agent drops on top of existing DOM.
- **Add accessibility via natural language** — voice / screen-reader users drive the UI by describing what they want.
- **Demo or evaluate page-agent** against a local (Ollama) or hosted (Qwen, OpenAI, OpenRouter) LLM.
- **Build interactive training / product demos** — let an AI walk a user through "how to submit an expense report" live in the real UI.

**Bukan untuk:** Hermes sendiri yang harus mengemudikan browser (pakai tool browser bawaan / `agent-browser`); otomasi lintas-tab tanpa embed (Playwright, browser-use, atau ekstensi Chrome page-agent); grounding visual berbasis screenshot (page-agent hanya teks DOM); scraping halaman orang lain tanpa izin.

## Prerequisites

- Node 22.13+ atau 24+ (repo mendeklarasikan `^22.13.0 || >=24`; Node 20 gagal `npm ci`), npm 10+ (dokumen menyebut 11+, npm 10.9 jalan).
- An OpenAI-compatible LLM endpoint: Qwen (DashScope), OpenAI, Ollama, OpenRouter, or anything speaking `/v1/chat/completions`.
- Browser with devtools (for debugging).

## Langkah kerja

1. Tentukan jalur: **CDN demo** (evaluasi), **npm install** (produksi, di app sendiri), atau **clone repo** (kontribusi).
2. Untuk produksi: `npm install page-agent`, lalu
   `import { PageAgent } from 'page-agent'` dan buat instance dengan `model`, `baseURL`, `apiKey`, `language`.
3. Bungkus API key di backend sendiri (proxy) — jangan kirim key langsung dari bundle.
4. Batasi kemampuan: pakai allowlist aksi dan data masking bila tersedia, dan injeksi knowledge khusus aplikasi.
5. Verifikasi di devtools: panel muncul, Network menunjukkan request ke `baseURL`, instruksi sederhana berjalan.

## Path 1 — 30-second demo via CDN (no install)

Fastest way to see it work. Uses alibaba's free testing LLM proxy — **for evaluation only**, subject to their terms.

Add to any HTML page (or paste into the devtools console as a bookmarklet):

```html
<script src="https://cdn.jsdelivr.net/npm/page-agent@1.12.4/dist/iife/page-agent.demo.js" crossorigin="anonymous"></script>
```

A panel appears. Type an instruction. Done. Tambahkan `?autoInit=false` bila ingin memuat skrip tanpa membuat agen demo otomatis, lalu buat sendiri dengan `new window.PageAgent({...})`.

Bookmarklet form (drop into bookmarks bar, click on any page):

```javascript
javascript:(function(){var s=document.createElement('script');s.src='https://cdn.jsdelivr.net/npm/page-agent@1.12.4/dist/iife/page-agent.demo.js';document.head.appendChild(s);})();
```

## Path 2 — npm install into your own web app (production use)

```bash
npm install page-agent
```

```javascript
import { PageAgent } from 'page-agent'

const agent = new PageAgent({
    model: 'qwen3.8-flash',
    baseURL: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    apiKey: process.env.PAGE_AGENT_KEY,   // lewat proxy backend, bukan hardcode
    language: 'en-US',
})

await agent.execute('Click the login button')
```

Detail: `references/path-2-npm-install-into-your-own-web-app-pro.md`.

## Repo layout (Path 3)

Monorepo with npm workspaces. Key packages:

| Package | Path | Purpose |
|---------|------|---------|
| `page-agent` | `packages/page-agent/` | Main entry with UI panel |
| `@page-agent/core` | `packages/core/` | Core agent logic, no UI |
| `@page-agent/mcp` | `packages/mcp/` | MCP server (beta) |
| — | `packages/llms/` | LLM client |
| — | `packages/page-controller/` | DOM ops + visual feedback |
| — | `packages/ui/` | Panel + i18n |
| — | `packages/extension/` | Chrome/Firefox extension |
| — | `packages/website/` | Docs + landing site |

Detail: `references/path-3-clone-the-source-repo-contributing-or.md`.

## Verifying it works

After Path 1 or Path 2:
1. Open the page in a browser with devtools open.
2. You should see a floating panel. If not, check the console for errors (most common: CORS on the LLM endpoint, wrong `baseURL`, or a bad API key).
3. Type a simple instruction matching something visible on the page ("click the Login link").
4. Watch the Network tab — you should see a request to your `baseURL`.

After Path 3:
1. `npm run dev:demo` prints `Accepting connections at http://localhost:5174`.
2. `curl -I http://localhost:5174/page-agent.demo.js` returns `HTTP/1.1 200 OK` with `Content-Type: application/javascript`.
3. Click the bookmarklet on any site; panel appears.

## Pitfalls

- **Demo CDN in production** — don't. It's rate-limited, uses alibaba's free proxy, and their terms forbid production use.
- **API key exposure** — any key passed to `new PageAgent({apiKey: ...})` ships in your JS bundle. Always proxy through your own backend for real deployments.
- **Non-OpenAI-compatible endpoints** fail silently or with cryptic errors. If your provider needs native Anthropic/Gemini formatting, use an OpenAI-compatibility proxy (LiteLLM, OpenRouter) in front.
- **CSP blocks** — sites with strict Content-Security-Policy may refuse to load the CDN script or disallow inline eval. In that case, self-host from your origin.
- **Restart dev server** after editing `.env` in Path 3 — Vite only reads env at startup.
- **Node version** — the repo declares `^22.13.0 || >=24`. Node 20 will fail `npm ci` with engine errors.
- **npm 10 vs 11** — docs say npm 11+; npm 10.9 actually works fine.

## Edge case

- **Halaman dengan CSP ketat**: skrip CDN diblokir → self-host dari origin sendiri.
- **Aksi destruktif di UI**: allowlist aksi + konfirmasi untuk hapus/kirim/bayar; batasi tool yang boleh dipanggil.
- **Data sensitif tampil di DOM**: aktifkan data masking sebelum mengirim konteks ke LLM.
- **LLM lambat/timeout**: tampilkan status, batasi langkah; jangan retry tanpa batas.
- **Shadow DOM / iframe**: sebagian elemen mungkin tidak terbaca sebagai teks; uji halaman nyata.
- **Multi-bahasa**: set `language` sesuai UI target; prompt berbahasa Inggris bisa salah memilih elemen berlabel lokal.
- **Versi CDN bergeser**: pin versi (mis. `@1.12.4`), jangan `@latest` di produksi.

## Guardrail

- Jangan menaruh `apiKey` LLM di bundle klien; pakai proxy backend.
- Jangan mengklaim "siap produksi" hanya dari demo CDN; demo hanya untuk evaluasi.
- Batasi aksi yang boleh dieksekusi agen (allowlist), terutama pada panel admin dengan hak tulis.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Uji dengan data nyata dan periksa log Network; jangan hanya membaca panel tampil.

## Kriteria selesai

- [ ] Salah satu jalur (CDN/npm/clone) berjalan tanpa error konsol.
- [ ] Panel muncul dan satu instruksi nyata berhasil dieksekusi di halaman uji.
- [ ] Request ke `baseURL` terlihat di Network; tidak ada API key di bundle (produksi memakai proxy).
- [ ] Allowlist/masking (bila dipakai) diuji dengan satu aksi yang seharusnya ditolak.
- [ ] Versi dikunci dan sumber dicatat.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/path-2-npm-install-into-your-own-web-app-pro.md` — Path 2 — npm install into your own web app (production use)
- `references/path-3-clone-the-source-repo-contributing-or.md` — Path 3 — clone the source repo (contributing, or hacking on it)

## Sumber

- `https://github.com/alibaba/page-agent` dan `https://raw.githubusercontent.com/alibaba/page-agent/main/README.md` — versi 1.12.4, CDN demo, `?autoInit=false`, contoh `new PageAgent({model, baseURL, apiKey})`, fitur allowlist/masking (dibuka 2026-12-21).
- `https://alibaba.github.io/page-agent/docs/introduction/overview/` — fitur inti, perbandingan dengan browser-use, use case (dibuka 2026-12-21).
- `https://registry.npmjs.org/page-agent/latest` — versi terbit 1.12.4, lisensi MIT (dibuka 2026-12-21).
