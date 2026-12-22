---
name: futures-binance-okx
description: "Bangun bot futures Binance dan OKX anti-rugi."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, binance, okx, bot, risk]
triggers: ["bot futures", "binance futures", "okx swap", "anti-rugi futures"]
dependencies: [python3, binance-futures-api, okx-api, pm2]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# SKILL: futures-binance-okx (paket 12 modul + engine terpasang)

Pemicu: "bot futures", "binance futures", "okx swap", "gate expectancy", "anti-rugi".
Sumber tunggal: `/root/TRADE/futures binance okx/` (SKILL.md, SOUL-PATCH.md, params.yaml, bot/, references/ 12 modul verbatim).

## When to Use
- Membangun / mengoperasikan bot futures Binance USDT-M atau OKX Swap.
- Menentukan apakah setup layak dieksekusi setelah fee, funding, slippage.
- Menyusun guardrail, circuit breaker, rekonsiliasi, dan panel setelan bot.

Bukan untuk: memutuskan boleh-entry & ukuran/SL (`futures-exec-gate`), presisi tick/lot
(`futures-entry-precision`), merencanakan trade manual (`futures-trading-playbook`), atau
mendiagnosa bot FADE (`fade-scalp-v5`).

## 0a. Status endpoint & konektivitas (diukur 21 Des 2026)

- **Binance `fapi.binance.com` dari VPS ini membalas HTTP 451** (`curl -D - .../fapi/v1/exchangeInfo`).
  Uji konektivitas lebih dulu; 451 = blokir region, bukan bug kode. Bot butuh jalur keluar lain untuk
  request bertanda tangan; testnet dan data publik OKX tetap 200.
- **OKX publik v5 hidup dan tanpa kunci:** `GET /api/v5/market/candles?instId=BTC-USDT&bar=1D`
  (200), `GET /api/v5/public/funding-rate?instId=BTC-USDT-SWAP` mengembalikan `fundingRate`,
  `fundingTime` (ms), `maxFundingRate`, `minFundingRate`, `impactValue`; `GET
  /api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP` → `instId`, `instType`, `oi`.
- Respons publik OKX **tidak** membawa header rate-limit (terukur) — hitung kuota di klien sendiri
  dan rujuk bagian "Rate Limits" docs-v5; jangan menunggu 429 untuk mulai mengukur.
- Retry 429 dengan backoff + jitter; jangan retry serentak dari beberapa proses untuk instrumen sama.

## 0. KEBENARAN DASAR
Tidak ada bot mustahil rugi. Yang dijamin matematis: nol kerugian salah hitung, expectancy positif terverifikasi, drawdown dibatasi sistem. Target jujur: net positif 4/5 bulan, max DD < 12%.

## 1. GATE SEBELUM ORDER
```
f    = (fee_in + fee_out + slip_in + slip_out)/d_SL + funding/d_SL
W_BE = (1 + f)/(1 + RR)
LULUS: f <= 0,35R · RR >= 2 · d_SL >= 1,2% · W_real >= W_BE + 8 pp
size = equity x risiko% / d_SL
```

Sizing, presisi, dan disiplin evaluasi (expectancy, W_BE, porsi fee, MAE/MFE) ada di skill `futures-exec-gate` — jalankan `python3 ~/.hermes/skills/trading/futures-exec-gate/scripts/exec_check.py --hitung ...` sebelum mengirim order.

## 2. URUTAN MODUL
4 expectancy -> 7 guardrails -> 1/2 bursa -> 3 eksekusi -> 5 edge -> 6 regime -> 8 portofolio -> 9 data -> 10 backtest -> 11 ops -> 12 insiden. Semua di `references/`.

## 4c. PANEL MOBILE + VERIFIKASI RENDER
Panel dilihat operator dari HP, jadi "200 OK" bukan bukti apa pun. Aturan yang berlaku:

- **Uji di viewport 390×844** dengan `cdp('Emulation.setDeviceMetricsOverride', width=390, height=844,
  deviceScaleFactor=1, mobile=False)`. `mobile=True` (dpr 3) TIDAK mengubah `innerWidth` di harness ini, dan
  `Browser.setWindowBounds` juga tidak — tanpa flag yang benar engkau mengukur desktop lalu menyimpulkan "mobile aman".
- **Kriteria lulus**: `document.documentElement.scrollWidth <= innerWidth`, tidak ada elemen di luar `.tablewrap` dengan
  `getBoundingClientRect().right > innerWidth`, tinggi tombol ≥ 40 px, `jsErrors` kosong.
- **Tabel posisi & histori di mobile jadi kartu**: `thead{display:none}`, `tr{display:block;border-radius:12px}`,
  `td{display:grid;grid-template-columns:96px minmax(0,1fr);text-align:right}`, label via `td:nth-child(n)::before`.
  **Wajib** `table{min-width:0 !important;width:100% !important}` untuk tabel card-mode — `min-width:540px` membuat
  kolom melebar (96 + 408) sehingga nilai terdorong keluar kartu dan tampak "label tanpa nilai" (sempat dilaporkan
  sebagai bug render yang tidak ada).
- **Tabel lebar lain** tetap tabel: `.tablewrap{overflow-x:auto}` + petunjuk `geser tabel →`; halaman tidak boleh ikut
  bergeser (`html,body{overflow-x:hidden}` hanya di dalam media query mobile).
- **Tombol aktif segmented jangan hanya mengandalkan class CSS**: set inline `background-color`, `color`, `box-shadow`
  dengan prioritas `important` DAN `transition:none`. Transisi CSS yang tidak pernah repaint (headless) membuat tombol
  aktif tetap transparan walau aturan CSS-nya benar — gejalanya terlihat seperti "CSS tidak ter-load".
- **Setelah edit HTML/CSS, reload paksa sebelum mengukur** (`location.reload(true)` atau URL unik). Server mengirim
  `Cache-Control: no-store` pun, browser masih bisa menyajikan salinan lama; gejala "CSS baru tidak berlaku" hampir
  selalu cache, bukan kesalahan selector.
- Hapus kartu mati saat engine berganti, dan verifikasi hasil pemotongan: jumlah `<section>` == `</section>`, dan
  `grep -c "botLoad\|btn-save\|b-save"` = 0. Referensi JS yatim mematikan seluruh halaman lewat satu `SyntaxError`.

Resep lengkap (struktur rute, emulasi, card-mode, checklist verifikasi): `references/panel-ui-mobile.md`.

## 4b. KALIBRASI GATE (angka nyata, pakai untuk cek cepat)
Biaya: entry maker 0,02% + TP maker 0,02% + SL taker 0,05% + slip 0,07%; funding diabaikan bila < 0,01%.

| Setup | d_SL | f | RR | W_BE | Margin vs W_real 45% | Verdict |
|---|---|---|---|---|---|---|
| Swing short 73.500 / SL 75.700 / TP 68.000 | 2,99% | 0,039R | 2,50 | 29,7% | +15,3 pp | **LULUS** |
| Scalp SL 0,29% | 0,29% | 0,40R | — | — | — | **TOLAK** (f > 0,35 dan d_SL < 1,2%) |

Pelajaran: yang menyelamatkan bot bukan win rate, tapi **d_SL cukup lebar** — SL mepet membuat f meledak dan
matematikanya berbalik. Jangan pernah melonggarkan `min_sl_pct` untuk "biar sering entry".

## 5. LARANGAN
Entry bila |harga-invalidasi| < 1,5x spread · hold lintas funding > 15% risiko · tambah size setelah 2 loss · leverage yang liq < 1 ATR harian.

## 6. MODE GAGAL
Data hilang > 10 mnt -> konservatif · latensi > 2s -> hanya SL/TP · state != bursa -> FLATTEN lalu SYNC · equity -2% harian -> stop.

## Indeks berkas pendukung

- `references/backtest-lab.md` — SKILL: backtest-lab
- `references/data-ingest.md` — SKILL: data-ingest
- `references/edge-library.md` — SKILL: edge-library
- `references/exch-binance-futures.md` — SKILL: exch-binance-futures
- `references/exch-okx-futures.md` — SKILL: exch-okx-futures
- `references/exec-order-toolkit.md` — SKILL: exec-order-toolkit
- `references/expectancy-breakeven.md` — SKILL: expectancy-breakeven
- `references/incident-response.md` — SKILL: incident-response
- `references/ops-runbook.md` — SKILL: ops-runbook
- `references/portfolio-correlation.md` — SKILL: portfolio-correlation
- `references/regime-filter.md` — SKILL: regime-filter
- `references/risk-guardrails.md` — SKILL: risk-guardrails

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/3d-uji-paper-berparameter-margin-yang-dimint.md` — 3d. UJI PAPER BERPARAMETER MARGIN (yang diminta operator: "SL 25% margin, lev 20x")
- `references/3g-scalp-cepat-tp-dipercepat-indikator-timin.md` — 3g. SCALP CEPAT (TP dipercepat) + indikator timing masuk/keluar
- `references/3c-screener-multi-koin-layak-long-short-tp-s.md` — 3c. SCREENER MULTI-KOIN (layak LONG / SHORT + TP/SL)
- `references/3-engine.md` — 3. ENGINE
- `references/3h-guard-masuk-lantai-tp-guard-bergantung-pa.md` — 3h. GUARD MASUK + LANTAI TP — **guard bergantung pada MODE entry**
