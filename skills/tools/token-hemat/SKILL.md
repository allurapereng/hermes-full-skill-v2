---
name: token-hemat
description: 'Use when AI token spend spikes; audit and compress.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [tools, cost, caching, hermes, context]
triggers:
  - biaya token naik
  - token hemat
  - prompt caching
  - padatkan memori
dependencies:
  - python3
  - tiktoken
  - hermes-agent
metadata:
  hermes:
    category: tools
---

# Token hemat: audit pemborosan + padatkan konteks

Tiga skrip siap pakai (di `scripts/`): `ds_audit.py` (audit statis/trace, temuan berskor
CRITICAL..LOW, proyeksi dolar, `fix` membuat salinan `.audited`), `token_probe.py`
(membungkus `client.chat.completions.create`, mencatat hit/miss cache + token CoT per label),
`budget.py` (`NO_THINK`, `stable_system`, `stable_tools`, `ContextBudget`, `CallCache`).

## When to use

- Biaya token/credit naik, tagihan membengkak, atau operator minta penghematan.
- Sebelum menambah prompt/memori besar ke agent.
- Saat mengevaluasi ulang jumlah memori & panjang system prompt.
- Balasan lambat karena konteks tetap (SOUL, memory, indeks skill) terlalu besar.

Bukan untuk: menawar fitur ke pengguna (yang diubah biaya & jeda, bukan kemampuan),
memangkas log/riwayat tanpa arsip, atau menghemat dengan mengorbankan akurasi tugas sulit.

## Langkah kerja

Urutan: potong konteks tetap → turunkan CoT → audit pembakar credit → ukur.

1. **Padatkan konteks tetap** (MEMORY/USER/SOUL) dulu. Ukur token dengan `tiktoken` per
   berkas sebelum–sesudah. Di sesi nyata: 251.187 → 43.191 token/request (−83%) dan balasan
   prompt kecil 95–101 dtk → 2,3–2,6 dtk. Simpan arsip aslinya.
2. **Knob Hermes** (semua bisa dibalik): `model.reasoning_effort low`, `model.max_tokens 4000`,
   `agent.max_turns 45`, `lsp.enabled false`. Dua yang sering diabaikan: `prompt_caching.cache_ttl 1h`
   (prefix stabil dibayar sekali) dan pemangkasan proaktif riwayat —
   `compression.proactive_prune_tokens 45000`, `compression.proactive_prune_min_result_chars 6000`,
   `compression.proactive_prune_min_reclaim_tokens 4096`.
3. **Indeks skill** juga konteks tetap: pangkas `skills.index_desc_limit` (mis. 60 → 34, hemat
   ±2.100 token/request), lalu UJI router dengan tiga prompt yang harus memilih skill berbeda;
   kalau meleset, kembalikan ke 60.
4. **Audit pembakar credit**: cari daemon yang menyulut sesi agent penuh, bukan yang sekadar HTTP.
5. **Ukur jeda** dengan `S=$(date +%s%N) … E=$(date +%s%N)`; ambil 3 kali, laporkan rentang.
6. **Sediakan baris pembalik** di laporan: tiap `hermes config set` punya pasangannya
   (`hermes config set <kunci> <nilai lama> --force`), tiap `pm2 stop` punya `pm2 start`,
   tiap berkas yang dipangkas punya `.bak-*` di sebelahnya.

Aturan hemat bertingkat (urut dampak):

1. Konteks tetap dibayar SETIAP request — padatkan dulu.
2. Prefix harus stabil: timestamp/UUID di ekor, tools diurut konstan.
3. Thinking hanya untuk tugas sulit; mekanis (klasifikasi, format, ringkas) `thinking: disabled`.
4. Cache-hit 50× lebih murah — ukur `prompt_cache_hit_tokens`, jangan asumsikan.
5. Cap `max_tokens` per label; skema JSON untuk output mesin.
6. Job batch digeser off-peak (di luar 01–04 & 06–10 UTC).

## Contoh

```bash
# padatkan memory+USER, arsip otomatis
python3 /root/token-hemat/padat_memori.py 18000 3500
# audit statis & trace
python3 /root/token-hemat/ds_audit.py static <dir> --min-severity MEDIUM
python3 /root/token-hemat/ds_audit.py trace trace.jsonl

# knob Hermes (bisa dibalik)
hermes config set model.reasoning_effort low
hermes config set model.max_tokens 4000
hermes config set agent.max_turns 45
hermes config set prompt_caching.cache_ttl 1h
hermes config set compression.proactive_prune_tokens 45000

# cari pemanggil hermes penuh
grep -rl "hermes -z\|hermes --profile" /root --include=*.sh --include=*.py
python3 -c "import os;[print(p,open('/proc/%s/cmdline'%p,'rb').read().replace(b'\\0',b' ').decode()[:90]) for p in os.listdir('/proc') if p.isdigit() and b'hermes -z' in open('/proc/%s/cmdline'%p,'rb').read()]"
```

Pemadatan memori menyimpan entri ber-kata kunci (sandi/kredensial/path/config/jangan/wajib),
membuang duplikat mirip (rasio > 0,74), memakai anggaran token keras, dan mengarsipkan aslinya
ke `memories/arsip/`. Hentikan daemon pembakar dengan saklar STOP lebih dulu, baru `kill` anak
lalu pembungkusnya — tanpa saklar, loop menyalakan diri lagi. Mesin yang hanya HTTP (pemantau,
delta feed, push cache) TIDAK membakar token: biarkan.

## Edge case

- **`temperature`/`top_p` di jalur thinking** diabaikan — terasa diatur padahal tidak.
- **`reasoning_content` dibuang saat request membawa tools** → API bisa menolak.
- **Cache hanya untuk prefix identik**: pesan berubah di depan = cache mati total.
- **`model.reasoning_effort` ditolak provider** → sesi mati; uji satu sesi pendek dan siap revert.
- **Jangan pakai `2>/dev/null` di perintah `terminal` Hermes**: lifecycle guard menolak `/dev/null`
  sebagai bukan berkas biasa dan perintah gagal sebelum jalan. Pakai `2>&1` atau jalankan lewat skrip.
- **Latensi satu percobaan menyesatkan**: provider punya lonjakan acak; ambil 3+.
- **Daemon non-AI dengan RAM besar**: jalankan satu proses per siklus lewat pembungkus
  `while [ ! -f STOP ]; do …; sleep 3600; done`; RSS dilepas tiap siklus.

## Guardrail

- Jangan padatkan memori tanpa arsip — fakta hilang permanen.
- Setelah padat, cek 5 entri acak masih benar (path/kredensial!) sebelum melapor.
- Jangan menaikkan knob yang mengurangi fungsi (toolset, memori inti) demi angka token.
- Jangan mengklaim penghematan tanpa pengukuran sebelum–sesudah; laporkan rentang, bukan satu angka.
- Jangan menaruh kunci/rahasia di prompt yang di-cache atau di log audit.

## Kriteria selesai

- [ ] Token konteks tetap terukur sebelum–sesudah (tiktoken), selisih dilaporkan.
- [ ] Router skill diuji ulang setelah pemangkasan deskripsi; 3/3 benar atau dikembalikan.
- [ ] Satu sesi nyata diuji setelah knob diubah (tidak mati karena parameter ditolak).
- [ ] Baris pembalik tersedia untuk setiap perubahan config.
- [ ] 5 entri memori acak dicek setelah pemadatan.

## Sumber

- https://developers.openai.com/api/docs/guides/prompt-caching
- https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
- https://developers.openai.com/api/docs/guides/keep-prefix-unchanged
- https://hermes-agent.nousresearch.com/docs

Referensi lokal: `scripts/ds_audit.py`, `scripts/token_probe.py`, `scripts/budget.py`.
