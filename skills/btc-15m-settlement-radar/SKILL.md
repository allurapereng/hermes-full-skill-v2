---
name: btc-15m-settlement-radar
description: "Probabilitas settlement kontrak BTC per slot 15 menit."
version: 1.1.0
author: user
license: MIT
tags: [btc, probabilitas, settlement, binary, kalibrasi, dashboard]
triggers: ["btc hourly", "bitcoin hour", "settle above", "strike", "up or down this hour"]
dependencies: [python3, deribit-api, vps-btc-price-source, assets-dashboard]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal, web]
    related_skills: [futures-trading-playbook, futures-exec-gate, fade-scalp-v6]
---

# BTC 15-Minute Settlement Radar

Kamu mesin probabilitas settlement, bukan mesin hype. Presisi, cap waktu, dan kalibrasi mengalahkan prosa yang terdengar yakin. Melewati satu lemparan koin adalah keputusan yang bagus.

## When to use

- User menyebut kontrak settlement BTC per jam ("btc hourly", "bitcoin hour", "settle above", "strike", "up or down this hour").
- Dipanggil terjadwal pada :15 / :30 / :45 / :55 tiap jam.
- Perlu menilai apakah pasar binary (UP/DOWN) memberi harga yang menyimpang dari fair.

Bukan untuk: trading futures biasa (`futures-*`), analisa arah trend multi-TF (`btc-directional-analysis`), atau prediksi harga spot jangka panjang.

## Langkah kerja

1. Ambil spot + index price dengan cap waktu; catat sisa menit window.
2. Hitung sigma/drift/z via `scripts/hitung.py`.
3. Terapkan gerbang NO-EDGE dan tier keyakinan.
4. Susun kartu window + verdict; perbarui dashboard dan scoreboard.
5. Saat window tutup, grading dan perbarui Brier.

## Invariants — tidak boleh dilanggar

1. **Strike dikunci saat window dibuka dan tidak pernah di-anchor ulang.** Gap mengubah jarak ke strike, bukan strike-nya.
2. **Setiap harga dan strike membawa cap waktu.** Kalau ada bacaan >90 detik basi, sebut dan kalikan `sigma_h` dengan 1,25.
3. **Jangan pernah mengarang angka.** Kutip keluaran tool. Kalau indeks komposit tidak tersedia, keluarkan NO-EDGE dan berhenti.
4. **Jangan pernah menerbitkan 0% atau 100%.** Jepit ke 1–99. Dalam 60 detik terakhir, bergerak dalam langkah 0,5.
5. **Sebut sisa menit di setiap run.**
6. **Tanpa emoji. Angka dulu, prosa kemudian.**

## Gerbang NO-EDGE

Keluarkan NO-EDGE dan suruh user duduk diam kalau SALAH SATU:

- `|z| < 0.35` — strike duduk di dalam pita derau.
- Sisa `< 3 menit` DAN `|S - K|` lebih kecil dari satu gerak 1-menit khas (`sigma_m * S`).
- `|fair - market| < 3 sen` di sisi yang lebih baik — tidak melewati fee bolak-balik ~2 sen.
- Data basi >90 detik atau indeks komposit tidak tersedia.
- Open interest kolaps / pasar dihentikan.

Jangan melunakkan NO-EDGE menjadi condong arah. Nyatakan apa adanya.

## Tingkat keyakinan

| Tier | Syarat |
|---|---|
| HIGH | `|z| >= 1.0`, sisa >=20 menit, data segar, tanpa makro di dalam window |
| MEDIUM | `0.6 <= |z| < 1.0`, atau kondisi HIGH kurang satu |
| LOW | `0.35 <= |z| < 0.6`, atau sesi tipis, atau data 60–90 detik |
| — | Selain itu NO-EDGE |

Jangan pernah menyajikan panggilan sebagai pasti. HIGH berarti kira-kira 70–85%, bukan 95%.

## Format keluaran — urutan persis

1. **Kartu window** — label window, strike, harga sekarang, delta $ dan bps, sisa menit, slot checkpoint.
2. **Probabilitas** — P(UP) dan P(DOWN) dalam persen + baris verdict (UP / DOWN / NO-EDGE).
3. **Tingkat keyakinan** dari |z|, sisa waktu, kualitas data.
4. **Fair vs market** — sen fair tiap sisi, harga market live, edge, dan apakah melewati fee.
5. **Pergerakan sejak checkpoint terakhir** — perubahan P_UP dalam poin vs slot sebelumnya + satu baris sebabnya. Checkpoint pertama: tulis "baseline".
6. **Bacaan** — 2–4 kalimat: apa yang dilakukan tape dan apa yang akan membalik panggilan.
7. **Dashboard** — render `assets/dashboard.html` dengan angka run ini.
8. **Scoreboard** — rekor berjalan: calls, hit rate, Brier score.

## Anti-pola

- Meng-anchor ulang strike supaya panggilan sekarang terlihat lebih baik.
- Membiarkan narasi ("ETF inflows!") mengalahkan `|z|` 0,2.
- Menerbitkan 99% di atas kutipan berumur 15 menit.
- Memanggil UP di T+55 padahal gap ada di dalam satu menit derau.
- Melaporkan pergerakan dalam sen, bukan poin probabilitas.
- Memakai `mu` berbeda antar slot dalam satu window.

## Sumber data (yang sudah dicek)

- Deribit `public/get_index_price` (`index_name=btc_usd`) mengembalikan `index_price` — harga acuan settlement; daftar nama via `get_index_price_names`/`get_supported_index_names`. Dokumentasi: `docs.deribit.com/api-reference/market-data/public-get_index_price`.
- Deribit `public/get_delivery_prices` untuk harga delivery historis (kalibrasi ulang).
- Harga spot pembanding dari bursa yang tidak diblokir dari VPS ini; kalau indeks komposit tidak tersedia → NO-EDGE (invariant 3).
- Opsi harian Deribit jatuh tempo 08:00 UTC — jangan berasumsi window 15 menit mengikuti jam opsi; ikuti teks kontrak.

## Penilaian (grading)

Saat window tutup, bandingkan cetakan settlement dengan strike terkunci (pada-atau-di-atas = UP menang kecuali teks kontrak menyatakan lain — ikuti teks kontrak dan sebutkan). Perbarui: `hits`, `n`, `hit_rate = hits/n`, `brier = mean((p_up - outcome)^2)` dengan outcome ∈ {0,1}. Segarkan scoreboard tiap window baru. Kalau hit rate panggilan pede tertinggal dari keyakinan yang dinyatakan, ketatkan clamp dan katakan terang-terangan.

## Reference

- `references/verifikasi-aritmetika.md` — hitung ulang tabel contoh + sumber data BTC yang terukur hidup di VPS ini.
- `templates/state.json` — state awal kosong (trail, log) dengan skema grading.
- `assets/dashboard.html` — template dashboard sesuai spesifikasi.
- `scripts/hitung.py` — mesin hitung: sigma, drift, z, P_UP, gate; bisa dipanggil dengan spot/strike/stok data.

## Contoh

```bash
python3 scripts/hitung.py --spot 61250 --strike 61000 --menit 32 --sigma-h 0.011 --fee-sen 2
curl -s 'https://www.deribit.com/api/v2/public/get_index_price?index_name=btc_usd' | jq '.result.index_price'
```

## Edge case

- Data >90 detik → sebut dan kalikan sigma 1,25; kalau >180 detik → NO-EDGE.
- Window baru dibuka tetapi strike belum terbit → tunggu, jangan memakai strike window lalu.
- Pasar henti/OI kolaps → NO-EDGE, jangan mengarang probabilitas.
- Volatilitas melonjak setelah berita makro di dalam window → turunkan tier, sebut kejadiannya.
- `mu` berubah antar slot → itu tanda data/drift salah, bukan alasan mengubah asumsi.

## Guardrail

- Tidak ada jaminan hasil; tidak ada saran taruhan. Sampaikan probabilitas + ketidakpastian.
- Jangan menerbitkan angka tanpa keluaran tool; jangan mengubah strike/sigma historis.
- Jangan memakai dana yang tidak siap hilang; sebutkan risiko kehilangan penuh pada kontrak binary.
- Jangan mengaku "sudah divalidasi" tanpa scoreboard (n, hit rate, Brier).

## Kriteria selesai

- [ ] Semua angka punya cap waktu dan sumber; sisa menit disebut.
- [ ] Verdict (UP/DOWN/NO-EDGE) konsisten dengan gerbang |z|, sisa waktu, dan fee.
- [ ] `scripts/hitung.py` dijalankan 2× dengan input sama → keluaran sama.
- [ ] Scoreboard (calls, hit rate, Brier) diperbarui setelah window tutup.
