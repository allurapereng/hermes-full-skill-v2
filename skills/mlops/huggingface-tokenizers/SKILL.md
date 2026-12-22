---
name: huggingface-tokenizers
description: 'Use when tokenisasi cepat BPE/WordPiece dan vocab baru.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, tokenizers, bpe, wordpiece, unigram, nlp]
triggers:
  - tokenizers encode_batch
  - train tokenizer baru
  - BpeTrainer
  - padding truncation tokenizer
  - offset alignment
dependencies:
  - python>=3.11
  - tokenizers>=1.0
metadata:
  hermes:
    category: mlops
---

# HuggingFace Tokenizers - Fast Tokenization for NLP

Tokenizer siap produksi dengan inti Rust. Versi PyPI saat run: `tokenizers` 1.0.0 (butuh Python ≥3.11).

## When to use

- Butuh tokenisasi sangat cepat (<20 detik per GB teks di CPU) atau batch besar (`encode_batch`).
- Melatih tokenizer baru dari korpus sendiri (BPE, WordPiece, Unigram) dengan vocab khusus.
- Butuh alignment token → posisi karakter asli untuk NER/QA/token classification.
- Ingin integrasi `PreTrainedTokenizerFast`/`AutoTokenizer` dengan `transformers`.

Bukan untuk: memuat model LLM siap pakai (pakai `transformers`), embedding (pakai `sentence-transformers`),
atau tokenizer proprietary API (pakai `tiktoken`/SDK vendor). Untuk sekadar memakai tokenizer BERT/GPT2
yang sudah ada, `AutoTokenizer.from_pretrained` cukup — pakai skill ini bila perlu kontrol pipeline/latih baru.

## Langkah kerja

1. `pip install tokenizers` (1.0.0).
2. Muat yang sudah ada: `Tokenizer.from_pretrained("bert-base-uncased")`, atau bangun baru
   `Tokenizer(models.BPE(unk_token="[UNK]"))`.
3. Konfigurasi pipeline: `tokenizer.normalizer`, `pre_tokenizer`, `post_processor` (TemplateProcessing),
   `decoder`.
4. Latih tokenizer baru: `BpeTrainer(special_tokens=["[UNK]","[CLS]","[SEP]","[PAD]","[MASK]"], vocab_size=30000)`;
   `tokenizer.train_from_iterator(texts, trainer)`.
5. Encode batch (`encode_batch`) lalu aktifkan `enable_padding(pad_id=..., pad_token="[PAD]")` dan
   `enable_truncation(max_length=...)`; cek `attention_mask`.
6. Simpan `tokenizer.save("dir")` (menghasilkan `tokenizer.json`), lalu muat ulang untuk verifikasi.
7. Uji alignment offset dan round-trip decode; bandingkan dengan `AutoTokenizer` bila dipakai di model.

## Contoh

```python
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders

tok = Tokenizer(models.BPE(unk_token="[UNK]"))
tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
tok.decoder = decoders.ByteLevel()

trainer = trainers.BpeTrainer(
    vocab_size=30000,
    special_tokens=["[UNK]", "[CLS]", "[SEP]", "[PAD]", "[MASK]"],
)
tok.train_from_iterator(texts, trainer)

tok.enable_padding(pad_id=tok.token_to_id("[PAD]"), pad_token="[PAD]")
tok.enable_truncation(max_length=512)

batch = tok.encode_batch(["Hello, y'all!", "How are you 😁 ?"])
for enc in batch:
    print(enc.ids[:8], enc.attention_mask, enc.offsets[:3])

# alignment token -> teks asli
enc = tok.encode("Hello, world!")
for token, (start, end) in zip(enc.tokens, enc.offsets):
    print(f"{token:10} [{start},{end}) {text[start:end]!r}")
```

## Performance benchmarks

| Corpus | BPE 30k | WordPiece 30k | Unigram 8k |
|---|---|---|---|
| 10 MB | 15 dtk | 18 dtk | 25 dtk |
| 100 MB | 1,5 mnt | 2 mnt | 4 mnt |
| 1 GB | 15 mnt | 20 mnt | 40 mnt |

Tokenisasi 1 GB: pure Python ~20 menit vs tokenizers ~15 detik (~80×, 16-core CPU). Memori: muat
tokenizer ~10 MB; latih BPE 30k ~200 MB; encode 1 juta kalimat ~500 MB. Didukung lewat `from_pretrained`:
BERT/DistilBERT/RoBERTa, GPT-2, T5/FLAN-T5, BART/mBART, ALBERT, XLM-RoBERTa (daftar lengkap:
https://huggingface.co/models?library=tokenizers).

## Edge case

- **Padding berbeda panjang** → `encode_batch` tanpa `enable_padding` mengembalikan list tak sama panjang;
  aktifkan padding dan periksa `attention_mask` sebelum masuk model.
- **Truncation tidak aktif** → urutan >512 token bikin OOM; selalu set `enable_truncation` untuk model
  dengan batas konteks.
- **Offset karakter vs byte** → `offsets` menunjuk rentang karakter (bukan byte); untuk emoji/aksara
  multibyte cek ulang sebelum memetakan label NER.
- **Tokenizer lambat vs cepat** → `PreTrainedTokenizerFast` memakai library ini; `enable_padding` di
  tokenizer HF memakai argumen berbeda (`padding="max_length"`), jangan campur API.
- **Vocab terlalu kecil** → banyak `[UNK]`; cek `vocab_size` dan frekuensi token sebelum latih model.
- **Special token hilang** → `TemplateProcessing` harus menyebut `[CLS]`/`[SEP]`; tanpa itu model tidak
  menerima format yang diharapkan.

## Guardrail

- Simpan tokenizer ke folder terpisah dan muat ulang untuk verifikasi sebelum dipakai training.
- Jangan melatih tokenizer pada data yang mengandung PII/token rahasia tanpa pembersihan.
- Pastikan `pad_token` dan `special_tokens` konsisten dengan model yang akan memakainya.
- Untuk korpus besar, latih dengan iterator (streaming), jangan memuat seluruh teks ke memori.

## Kriteria selesai

- `tokenizer.json` tersimpan dan `Tokenizer.from_pretrained(dir)` menghasilkan ID yang sama untuk 3 sampel uji.
- `encode_batch` mengembalikan `attention_mask` dan panjang seragam setelah padding/truncation.
- Offset alignment diverifikasi pada 2 kalimat (termasuk satu emoji/aksara non-ASCII).
- Decode round-trip mengembalikan teks asli (atau selisihnya dijelaskan).

## Detail references

- `references/training.md`, `references/algorithms.md`, `references/pipeline.md`,
  `references/integration.md`, `references/tokenization-algorithms.md`,
  `references/tokenization-pipeline.md`, `references/quick-start.md`,
  `references/common-patterns.md`, `references/integration-with-transformers.md`

## Sumber (dibuka saat run)

- https://pypi.org/project/tokenizers/ (versi 1.0.0, Python ≥3.11)
- https://huggingface.co/docs/tokenizers/python/latest/quicktour.html (encode_batch, enable_padding, BpeTrainer)
- https://github.com/huggingface/tokenizers
- https://huggingface.co/docs/tokenizers/index

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
