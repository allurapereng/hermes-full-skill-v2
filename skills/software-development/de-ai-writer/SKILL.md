---
name: de-ai-writer
description: "Use when Chinese copy reads like AI and needs human voice."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# De ai writer

## Pemicu (When to Use)

- Draf Mandarin terasa "ditulis AI" dan perlu terdengar manusiawi (去AI味, 改得像人写的).
- User minta menilai apakah teks Mandarin terasa AI-generated (这段是不是AI写的) atau memberi skor AI味.
- Menulis ulang copy marketing, artikel WeChat, listing produk, atau post sosial berbahasa Mandarin.
- Minta meniru gaya sampel (风格克隆), membuat varian A/B, atau menggeser register (santai/formal/marketing).

**Bukan untuk:** AI smell teks Inggris -> `humanizer`; mengubah fakta/angka/klaim -> bukan tugas skill ini (hanya kemasan yang diubah).

## Alur kerja

1. Skor dulu: hitung pola per paragraf (satu paragraf dihitung sekali per pola), normalisasi per 100 karakter, laporkan tiga angka (命中处数 / 加权总分 / 指数).
2. Pilih pola yang paling banyak kena (mis. 首先…其次 -> pattern 30, 赋能/闭环 -> pattern 15, 随着…的发展 -> pattern 25, 拔高意义 -> pattern 16).
3. Tulis ulang spesifik terhadap pola itu saja; kutip nomor pola untuk tiap perubahan.
4. Skor ulang teks hasil dan bandingkan sebelum/sesudah; kalau indeks tidak turun, perbaiki lagi.
5. Opsional: style clone dari sampel, 2-6 varian, ganti tone, atau review 8 dimensi.

## Perintah nyata

```bash
# hitung pola yang paling sering muncul di draf (ganti draft.md)
grep -o '赋能\|闭环\|抓手\|底层逻辑' draft.md | sort | uniq -c | sort -rn
grep -oE '首先|其次|最后|综上所述' draft.md | sort | uniq -c | sort -rn
grep -c '随着' draft.md
grep -n '不仅.*更是\|不是.*而是' draft.md
wc -m draft.md
grep -o '！' draft.md | wc -l
```

## Jebakan

- Jangan mengarang fakta supaya hasil lebih konkret — kalau sumber tidak punya angka, minta angkanya.
- Jangan menukar satu kata AI dengan kata AI lain (赋能 -> 助力 tidak menyelesaikan apa pun).
- Jangan "memoles" ke register formal — itu biasanya menambah AI smell, bukan mengurangi.
- Jangan membuang kualifikasi yang bermakna (disclaimer hukum, peringatan keselamatan).
- Hitung per paragraf, bukan per kemunculan: dua kemunculan di satu paragraf tetap satu (aturan 弱证据).
- Katalog 35 pola ini khusus Mandarin; jangan dipakai mengklaim skor untuk teks Inggris.

## Aturan kerja

- **Style clone**: supply a reference sample (an old article, a novel fragment, a writer you like) and match its sentence rhythm, vocabulary and colloquial ratio.
- **Variants**: produce 2-6 clearly different versions (short and punchy / loose and spoken / vivid) for headline and ad-copy A/B tests.
- **Tone**: re-target the same content to casual, formal, marketing, humor or direct register.
- **Review**: score the finished text on Hook / Pacing / Emotion / AI-Smell / Clarity / Persuasion / Structure / Readability, plus three concrete improvements.
- 首先 → **pattern 30** (强制编号与小标题, mandatory 首先/其次 numbering)
- 不仅…更是 → **pattern 1** (不是 X，而是 Y — negation-half padding)
- 随着智能家居时代的发展 → **pattern 25** (\"随着……的发展\"式开头)
- 以用户为中心 / 赋能 → **pattern 15** (高频 AI 词) and **pattern 23** (互联网黑话)
- 彰显了品牌的匠心精神 / 具有里程碑意义 → **pattern 16** (拔高意义)
- ✅ Score before and after; report the triple (命中处数 / 加权总分 / 指数) so the edit is verifiable.
- ✅ Quote the pattern number for every change — it makes the edit reviewable and teachable.
- ✅ Keep every fact, number and claim from the source; only the packaging should change.
- ✅ Respect 弱证据 — two hits in one paragraph, not one hit anywhere.
- ✅ Keep the catalog in Chinese when editing Chinese; the tells are language-specific.
- **Chinese-centric by design.** The pattern catalog targets Chinese AI tells; it will not fix English AI smell (use an English humanizer for that).
- **Unlisted patterns are out of scope.** Tells that are not in the 35-pattern catalog pass through untouched; the catalog is the ceiling of what this skill sees.

## Perintah kunci

```
AI 味体检报告
总字数 77 ｜ 命中 8 处 ｜ 加权 14 ｜ 编辑线索指数 100/100（非作者身份判断）
机械连接 ×3   官方黑话 ×2   空洞拔高 ×2   夸张词 ×1
```
```
首先，这款产品不仅性能卓越，更是彰显了品牌的匠心精神。随着智能家居时代的发展，
它以用户为中心，赋能每一个家庭的智慧生活，具有里程碑意义。
```
```
这款产品性能卓越，能融入家庭的智能生活。
```

## Rujukan

- references/ai-patterns-zh.md
- references/asli.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing — daftar tanda tulisan AI yang jadi acuan
- https://github.com/op7418/Humanizer-zh — katalog pola AI bahasa Mandarin
- https://github.com/jiawood2006/hermes-skills — repositori sumber bundel ini (katalog 35 pola)
