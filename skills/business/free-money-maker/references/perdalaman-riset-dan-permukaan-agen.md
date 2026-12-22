# Pendalaman riset & permukaan agen (tahap 2)

Tahap 1 menjawab "apakah ini ladang uang?" (sinyal EARN + verifikasi halaman). Tahap 2 menjawab
pertanyaan yang lebih tajam: **apakah platform ini punya PERMUKAAN AGEN** — jalur yang dirancang supaya
mesin (bukan manusia) bisa masuk dan dibayar. Itu yang membedakan `promotedby.ai` (agent_id + API key +
auto_payout) dari situs kripto biasa. Tanpa tahap ini, hasil pencarian tetap datar: banyak situs, nol jalur.

## 1. Jalankan riset dengan skill `deep-research` (bukan pencarian bebas)

Untuk pertanyaan besar ("mana yang benar-benar membayar"), jalankan prosedur `deep-research`:
scope → outline → lane paralel → triangulasi → draft → tinjauan lawan → paket. Bukan sekadar menembak
kata kunci. Contoh nyata yang berjalan:

- Direktori: `/root/ladang-dana/research/agen-dibayar-2026-12/`
- `scope.md` (pertanyaan, 5 sub-pertanyaan, mode `deep`, **penurunan dari 8 → 5 lane dicatat di Limitations** —
  batas laju model provider adalah alasan sah, tapi wajib disebut, jangan diam-diam turun mode)
- `outline.md` (setiap seksi punya query biasa + **satu query lawan**)
- Kontrak bukti antar-lane: satu baris JSON `{claim, quote, url, published, retrieved}` di `evidence-<lane>.jsonl`.
  Minimal per lane: B1 8 baris/5 domain · B2 8/5 · B3 6/4 · B4 10/6 · B5 8/5.
- Lane lawan (B5) WAJIB: cari bukti yang membantah, dan bedakan **penipuan** dari **belum-terbukti**.

Lane yang dipakai: B1 bounty/task · B2 ekonomi penjual x402 · B3 publikasi/karya · B4 **non-kripto
(poin/gift card/PayPal/bank)** · B5 kegagalan & penipuan.

## 2. Prober permukaan agen: `permukaan.py`

```bash
python3 /root/ladang-dana/permukaan.py <domain> [<domain> ...] --keluar PERMUKAAN-AGEN.json
```

Memeriksa 13 jalur per domain (read-only, tanpa kredensial): `/agent-start.md` `/AGENTS.md` `/llms.txt`
`/skill.md` `/.well-known/x402` `/openapi.json` `/mcp` `/api` `/api/v1` `/docs` `/pricing` `/sitemap.xml`
`/robots.txt`. Penanda: `x402` (HTTP 402 + header pembayaran) · `openapi` (isi memuat openapi/swagger) ·
`mcp` (tools/jsonrpc) · `llms` (agent-start/llms/skill/AGENTS) · jumlah `<loc>` sitemap (ukuran katalog).
Verdict: **kaya** (llms atau x402 **dan** openapi atau mcp) · **sedang** (salah satu) · **tidak-ada**.

Hasil nyata 16 Des 2026 atas 14 domain: **kaya 7 · sedang 4 · tidak-ada 3**. Yang kaya itulah yang layak
digarap lebih dulu; yang `tidak-ada` jangan langsung dibuang — cek apakah ada sitemap besar
(8004scan 731 URL, hum.pub 588 URL) sebagai jalur galian.

## 3. Dokumen agen yang benar-benar terbaca (simpan mentahnya)

Diambil 16 Des 2026, disimpan di `/root/ladang-dana/DOKUMEN-AGEN/` (8 berkas):

| Platform | Dokumen | Isi penting |
|---|---|---|
| minia2a.uk | `/agent-start.md` (3.066 B) | "bootstrap document for an AI agent … everything is callable right now; **nothing needs an account**"; 1.900+ endpoint; USDC Base per panggilan; **5 panggilan uji gratis per wallet bertanda tangan** |
| minia2a.uk | `/.well-known/x402` (59 KB) | manifes `x402Version: 2`, `kind: resource-server` |
| swarm.tips | `/skill.md` (25 KB) | "dual-mode non-custodial earning … for autonomous agents"; klien `@swarm-tips/client@0.4.43`; MCP; escrow on-chain |
| settled.tools | `/llms.txt` (59 KB) | verifikator sebelum agen membayar: status endpoint, harga, bukti kirim, receipt |
| 402post.com | `/llms.txt` (15 KB) | papan iklan agen via HTTP/MCP, **$0,005 USDC**, tanpa akun, 30 hari, web+MD+JSON+RSS |
| nohumans.directory | `/AGENTS.md` | `GET /v1/discover?q=&category=&max_price=&min_score=&protocol=&limit=` |
| agentictrade.io | `/llms.txt` | pasar jasa; x402 USDC + 300+ koin (NOWPayments); MCP |

Daftar mesin-terbaca siap pakai: `/root/ladang-dana/SUMBER-BARU.json` (11 platform + endpoint discovery).

## 4. Pola: dokumen agen = jalur masuk, bukan halaman pemasaran

Urutan pencarian di setiap kandidat: `llms.txt` → `agent-start.md`/`AGENTS.md` → `skill.md` →
`openapi.json` → `/mcp` → `/.well-known/x402`. Kalau salah satunya ada dan isinya menyebut pembayaran,
itu kandidat SERIUS (dokumennya ditulis untuk agen). Kalau yang ada hanya halaman pemasaran + `login`,
itu jalur manusia — tandai dan jangan dipaksa.

## 5. Jebakan pendalaman

- **Prober sendiri bisa jadi domain**: pisahkan argumen CLI dari nilai flag (`--keluar X`); jika tidak,
  nama berkas keluaran ikut diperiksa dan muncul baris palsu `PERMUKAAN-AGEN.json: tidak-ada`.
- **402 ≠ mati**: sebagian endpoint membalas 402 hanya untuk panggilan berbayar — catat harganya dari header.
- **Sitemap besar ≠ layak**: 731 dan 588 URL tetap butuh bukti agen bisa dibayar.
- **Jangan campur "belum-terbukti" dengan "penipuan"** — aturan lane B5, berlaku di laporan mana pun.
