---
name: internal-linking
description: 'Use when fixing internal links and orphan pages.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [seo, internal-links, content-graph, orphan-pages, hub-spoke]
triggers:
  - "tambah internal link dari artikel ke halaman uang (pricing, use-cases, vs)"
  - "temukan halaman orphan atau underlinked di situs"
  - "bangun link graph dan laporkan sebelum/sesudah"
  - "perbaiki arsitektur hub-spoke dan breadcrumb"
dependencies:
  - Node.js (scripts/internal-link-graph.mjs)
  - akses edit ke repo konten
  - data trafik (GSC export/Ahrefs) opsional untuk memilih sumber
metadata:
  hermes:
    category: software-development
---

# Internal linking

Mengerjakan internal linking yang benar-benar mengubah file: membangun link graph,
memilih sumber dan target, menambah link kontekstual minimal, lalu melaporkan
hitungan sebelum/sesudah.

## When to Use

- Ingin menaikkan halaman uang (`/pricing`, `/use-cases/*`, `/vs/*`, `/tools/*`) dari artikel blog.
- Ada halaman orphan/underlinked yang tidak mendapat link kontekstual.
- Butuh laporan link graph sebelum/sesudah perubahan.
- Merapikan hub/index page dan breadcrumb untuk topik yang tersebar.

- Bukan untuk: backlink eksternal/link building, audit teknis crawl/index (`internal-linking` bukan crawler), atau menulis ulang artikel — perubahan dibatasi pada link dan satu kalimat pendukung.

## Input

```
REPO:        framework and content paths (app/, pages/, content/, src/)
TRAFFIC:     GSC export (pages, clicks, last 90 days) OR Ahrefs top pages OR none
MONEY PAGES: /pricing, /use-cases/*, /vs/*, /tools/*, /features/*, /integrations/* (confirm with the user)
SITE URL:    production origin, to normalize absolute links
```

## Alur

1. Jalankan `scripts/internal-link-graph.mjs` dan simpan hasilnya ke `seo/internal-link-graph.before.json`.
2. Pilih target: halaman uang dengan `contextualInbound < 3` (orphan target, perbaiki dulu),
   lalu `3–9` (underlinked); `>= 10` dilewati.
3. Pilih sumber: 20 halaman blog teratas berdasarkan klik GSC 90 hari atau referring domains Ahrefs;
   bila tidak ada data trafik, 20 teratas berdasarkan `contextualInbound` dari graph.
4. Untuk setiap pasangan sumber→target, cari frasa yang sudah ada di paragraf yang relevan dan bungkus dengan link.
5. Bila tidak ada frasa yang cocok, tambahkan **satu** kalimat yang berguna sendiri (bukan spam anchor), lalu tautkan.
6. Jalankan ulang graph ke `seo/internal-link-graph.json`; bandingkan `contextualInbound` dan `orphanMoneyPages`.
7. Jalankan build/link checker repo; perbaiki link rusak sebelum serah terima.
8. Tulis tabel sebelum/sesudah dan sisa orphan di `seo/internal-links-report.md`.

## Perintah nyata

```bash
# 1. graph sebelum edit (wajib sebelum mengubah file)
mkdir -p seo
SITE=https://example.com node scripts/internal-link-graph.mjs > seo/internal-link-graph.before.json

# 2. lihat halaman uang yang masih orphan
node -e 'const g=require("./seo/internal-link-graph.before.json");console.log(g.orphanMoneyPages);console.table(g.pages.filter(p=>p.money).slice(0,20).map(({route,contextualInbound,money})=>({route,contextualInbound,money})))'

# 3. pilih kandidat target underlinked
node -e 'const g=require("./seo/internal-link-graph.before.json");const r=g.pages.filter(p=>p.money&&p.contextualInbound<3);for(const p of r)console.log(p.route,p.contextualInbound,p.file)'

# 4. graph sesudah edit
SITE=https://example.com node scripts/internal-link-graph.mjs > seo/internal-link-graph.json

# 5. cek apakah halaman punya link ke halaman uang di 40% awal konten
node -e 'const fs=require("fs");for(const f of process.argv.slice(1)){const b=fs.readFileSync(f,"utf8").replace(/^---\n[\s\S]*?\n---\n/,"");const i=b.search(/(\]\(|href=["\x27{`])\/(pricing|use-cases|vs|alternatives|tools|features|integrations|compare)\b/);console.log(i<0?"NONE":Math.round(i/b.length*100)+"%",i>=0&&i/b.length<=0.4?"PASS":"FAIL",f)}' content/blog/*.mdx
```

## Aturan keras

- **Links stay dofollow.** Jangan menambah `rel="nofollow"` pada internal link; itu membuang equity yang sedang dialirkan.
- **Edit minimal.** Bungkus frasa yang sudah ada bila cocok. Jika tidak, tambah 1 kalimat baru yang berguna. Jangan menulis ulang paragraf.
- Jangan hitung nav/footer sebagai contextual inbound.
- Jangan menumpuk link di blok "Related reading" di bawah artikel sebagai satu-satunya perbaikan.
- Jangan memakai satu anchor persis lebih dari 3 kali di seluruh situs.
- Jangan menautkan artikel ke halaman uang yang topiknya tidak dibahas artikel itu.
- Jangan hanya menyerahkan saran tanpa mengedit file.

## Jebakan

- **Graph menghitung link chrome secara terpisah.** File layout/nav/header/footer/sidebar masuk `inNavOrFooter`, bukan `contextualInbound`; angka rendah di laporan berarti belum ada link kontekstual, bukan tidak ada link.
- **Link di dalam template dinamis tidak dihitung.** Script melewati target yang mengandung `${` dan route dinamis (`[slug]`); halaman yang hanya ditautkan lewat komponen dinamis bisa tampak orphan.
- **Hanya file dengan ekstensi tertentu.** Graph memindai `.md/.mdx/.js/.jsx/.ts/.tsx/.astro` di `app/`, `pages/`, `content/`, `src/`, `components/`; konten di folder lain tidak terlihat.
- **`money` adalah regex path.** `MONEY` mencocokkan `/pricing`, `/use-cases`, `/vs`, `/alternatives`, `/tools`, `/features`, `/integrations`, `/compare`, atau akhiran `-alternative`; halaman uang dengan URL lain harus dikonfirmasi manual.
- **Trafik bukan satu-satunya sumber.** Tanpa GSC/Ahrefs, memilih sumber dari `contextualInbound` bisa berputar di halaman yang sudah ramai link internal tetapi tidak punya trafik.
- **Anchor sama berulang.** Exact-match berlebihan terlihat spam; variasikan anchor atau pakai frasa alami.
- **Link rusak setelah edit.** Selalu jalankan build/link checker; satu link ke slug yang salah lebih buruk daripada tidak ada link.
- **Redirect chain.** Menautkan ke URL lama yang redirect membuang crawl budget; tautkan langsung ke URL final.
- **JS-rendered links.** Link yang baru muncul setelah JavaScript tidak terbaca Google dengan andal; utamakan `<a href>` di HTML sumber.

## Verifikasi

- `seo/internal-link-graph.before.json` dan `seo/internal-link-graph.json` ada; jumlah `contextualInbound` target naik.
- `orphanMoneyPages` berkurang; sisa orphan dicatat di laporan dengan alasan.
- Build/link checker bersih; tidak ada 404 baru.
- Spot-check 2 file: link berada di paragraf relevan, anchor bervariasi, tidak ada `nofollow`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- scripts/internal-link-graph.mjs

## Sumber

- https://ahrefs.com/blog/internal-links-for-seo/ — panduan internal link dan kesalahan umum.
- https://developers.google.com/search/docs/crawling-indexing/links-crawlable — bagaimana Google menemukan dan mengikuti link.
- https://www.searchenginejournal.com/hub-spoke-internal-links/442005 — strategi hub & spoke untuk struktur internal link.
