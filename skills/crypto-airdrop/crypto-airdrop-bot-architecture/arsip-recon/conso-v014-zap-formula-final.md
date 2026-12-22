# Conso v0.1.4 — Formula ZAP Final & Mekanik Crediting (re-audit 2026-10-04)

Re-download CRX 15MB (offset PK 1322), unpack, bedah ulang. Supersedes catatan 0.1.3.

## 1. FORMULA ZAP (fungsi d() verbatim)

```js
var r=1e4, i=.25, a={chatgpt:.3, claude:.3, gemini:.1, perplexity:.3}, o=2.5, s=.5;
function d(inTok, outTok, model, platform, imgTok=0, q=1){
  let d = u(model, platform);
  return c(((inTok+outTok-imgTok)/r) * q * d * o + (imgTok/r) * q * d * s);
}
function c(e){ return Math.round(e*100)/100 }
```

- `u(model, platform)` = model multiplier (tabel lengkap di bawah); fallback chain: exact → strip -YYYYMMDD → substring match → platform default (chatgpt .3 / claude .3 / gemini .1 / perplexity .3) → global .25.
- Non-image attachment = `c(u*3)` — TRIPLE.
- Image token: default 255 (no size), atau 85+170*(ceil(w/512)*ceil(h/512) setelah downscale 2048/768; claude 1300, dsb.
- Token dihitung pakai **tiktoken asli `o200k_base`** (getEncodingApi), BUKAN estimasi kata.

## 2. Tabel model multiplier (var l) VERBATIM v0.1.4

```
auto:.3, gpt-5-5-instant:.6, gpt-5-5-thinking:.7, gpt-5-6:.6, gpt-5-6-thinking:.7,
claude-3-opus:.5, claude-opus-4-6:.6, claude-opus-4-7:.7, claude-opus-4-8:.7,
claude-haiku-4-5:.3, claude-sonnet-4-6:.4, claude-sonnet-5:.7, claude-opus-5:.7,
claude-fable-5:1.4,
gemini-3-flash:.25, gemini-3-pro:.56, gemini-3.5-flash-lite:.1, gemini-3.6-flash:.25,
gemini-3.6-thinking:.6, gemini-3.1-pro:.7,
turbo:.4, gpt56_terra:.6, experimental:.3, gemini37flash:.3, claude50sonnet:.7,
kimik3thinking:.56, glm_5_2:.7, grok46low:.65, nv_nemotron_3_ultra:.63,
pplx_asi:.5, pplx_asi_opus:.7, pplx_asi_glm:.7, pplx_asi_deepseek_v4_pro:.67,
pplx_asi_kimi_k3:.56, pplx_asi_grok_46:.63, pplx_asi_fable_5:1.4, pplx_asi_gpt_56_sol:.67,
pplx_asi_sonnet:.7, pplx_alpha:.45
```

Kesimpulan: **claude-fable-5 & pplx_asi_fable_5 = 1.4 (tertinggi)**. gemini-3.5-flash-lite = 0.1 (terendah).

## 3. Prompt quality (fungsi re/ie/oe/se)

- Bands (token kata, ne()): <3:0 · <6:.03 · <12:.1 · <20:.25 · <35:.45 · <60:.65 · <100:.8 · <150:.91 · <250:.97 · >=250:1.0
- Structure (oe): +.4 newline, +.6 word(json|xml|csv|markdown|table|list), cap 1
- Lexical (ie): unique/total ratio: <.25→.2 · <.4→.5 · <.55→.75 · <.7→.9 · >=.7→1.0
- **q = 0.6·length + 0.3·lexical + 0.1·structure, lalu min(1 + q^0.45·4, 5)** → **CAP 5, BUKAN 1** (catatan 0.1.3 salah cap 1 — prompt expert bisa dapat q≈4.5-5 → ZAP 2-3× lipat)

## 4. Mekanik crediting (injector & bridge)

- Injector (5KB) **override window.fetch di halaman AI** → detect completion request via matchesCompletionRequest → parse SSE via accumulateResponseText → model dari body, conversationId dari response → POST window message ke bridge.
- **ZAP cuma credited kalau request asli dari web app** — gak bisa POST append_prompt langsung dari console tanpa context platform (WAF Supabase nyaring IP datacenter juga).
- requestKey = `conversationId::requestId` ATAU `conversationId::promptLen::responseLen` (client-side, dari length prompt+response). Duplikat → skipped. Local store `conso:processedPrompts:<platform>` max 500.
- Response token dihitung dari SSE stream — **biarkan jawaban AI streaming kelar, JANGAN stop** → outTok max.
- CreditedZaps dari respons RPC = yang beneran masuk (server bisa memotong base_zaps, client tidak bisa memaksa).

## 5. Simulasi proyeksi harian (formula + 192 pesan/hari, 6 ronde × 8 msg × 4 platform)

| Konfigurasi | ZAP/hari |
|---|---|
| Model auto + jawaban sedang (600 tok) | ~22 |
| Model thinking + jawaban panjang (1200 tok) | ~102 |
| Model fable-5 + jawaban panjang | ~191 |
| Fable-5 + prompt expert (q≈5) + 3000 tok | **~478 (cap)** |

Sumber simulasi: execute_code session kernel 2026-10-04 (lihat output di session history).

## 6. Bonus missions (v0.1.4)

- Field di user: `bonusMissionClaimedId/At` (single mission claim!), `lastWeeklyStreakClaim` (field ADA, UI klaim belum ada di 0.1.4), `boostFactor` (referral → 1.05, tampil sebagai `+5%`).
- Missions di-fetch dari tabel `bonus_missions` (zaps_reward dynamic, kind checkin|tweet). Check-in +2/hari via RPC `claim_daily_mission(p_mission_id, p_claim_ref)`.
- Login: Google OAuth + signInWithPassword (email+password, captcha_token dikirim kosong = tidak enforced). Row consousers dibuat client POST {id, google_id}.

## 7. Implications untuk pinger (engineer notes)

1. **Model selector = lever terbesar** (0.1 vs 1.4 = 14×). Pinger harus pilih model tier tertinggi sebelum ngetik (atau set per platform).
2. Prompt pool BARU harus **expert band (>=250 kata, multiline, ada kata table/list/markdown/json/csv)** → q mendekati 5.
3. Follow-up harus **jawaban-panjang** (mintain tabel multi-bagian, playbook) → outTok max.
4. Jangan spam pesan pendek — dedup requestKey + ZAP cuma 0.03/pesan di model auto.
5. Multi-akun = multi Chrome profile + akun email berbeda (signInWithPassword available).
6. Verifikasi creditedZaps per pesan di console extension, bukan cuma total (server bisa memotong).