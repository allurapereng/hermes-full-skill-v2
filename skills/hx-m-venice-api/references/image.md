# Gambar: generate, edit, upscale, cutout

Prefix `/api/v1`. Skema **ketat**: field tak dikenal `400`. Setiap model memakai satu idiom ukuran — `width`/`height` **atau** `aspect_ratio` (+`resolution`); baca `constraints` dulu. `width`/`height` diabaikan model rasio, kecuali `qwen-image*` yang `400`.

## `/image/generate` — field

| Field | Nilai | Catatan |
|---|---|---|
| `model` | id dari `GET /models?type=image` | wajib; id pensiun → `404` + pengganti |
| `prompt` | non-blank | ≤ `constraints.promptCharacterLimit` (1500–32768) |
| `negative_prompt` | teks | hanya model pendukung (`venice-sd35`, `lustify-*`, `wai-Illustrious`, `qwen-image*`, `wan-2-7-*`); `z-image-turbo`/`chroma` membuangnya |
| `width`,`height` | ≤1280 | model piksel saja |
| `aspect_ratio` | dari `constraints.aspectRatios` | tak divalidasi; model lain jatuh ke default |
| `resolution` | `1K`/`2K`/`4K` | harus terdaftar, jika tidak `400` |
| `quality` | `low`/`medium`/`high` | hanya model ber-`qualities`; mengubah harga |
| `cfg_scale` | 0<x≤20 | kepatuhan prompt |
| `steps` | 1..`constraints.steps.max` | hanya model step-based |
| `seed` | −999999999..999999999 | `0` = seed literal; diabaikan banyak model |
| `variants` | 1–4 | hanya `return_binary:false`; hanya gambar 1 pakai seed |
| `style_preset` | dari `/image/styles` | nilai lain `400` |
| `style_references[]` | `{image:<base64|data URI|URL, <8MB, bukan SVG>, strength:0.1–1}` | wajib `supportsStyleReferences`; maks `maxStyleReferences` |
| `lora_strength` | 0–100 | model LoRA |
| `enhance_prompt` | bool | +$0.04 & +30 s bila menulis ulang; hasil di `x-venice-enhanced-prompt` |
| `disable_prompt_optimization_thinking` | bool | model `supportsOptimizePromptThinking` |
| `enable_web_search` | bool | hanya `nano-banana-2`/`nano-banana-pro` |
| `format` | `webp`/`png`/`jpeg` | default webp |
| `return_binary` | bool | `true` = byte; `false` = JSON `{images:[base64]}` |
| `embed_exif_metadata`, `hide_watermark`, `safe_mode` | bool | watermark hanya model flat-price; `safe_mode` memblur adult → cek `x-venice-is-blurred` |
| `anon_user_id` | ≤128 ASCII, tanpa `||` | atribusi |

`inpaint` sudah dihapus → `400`; pakai `/image/edit`.

## `/images/generations` (kompat OpenAI)

`model`, `prompt`, `n`, `size`, `response_format`. Knob lebih sedikit; `response_format:"url"` mengembalikan **data URL**. Untuk SDK OpenAI tanpa ubah kode.

## `/image/edit`

JSON `{model, prompt, image|image_url, aspect_ratio?, output_format?}` atau multipart `image=@file`. `modelId` alias usang. Tanpa `model` → `firered-image-edit`. Instruksi perubahan, bukan deskripsi ulang; sebut yang harus tetap ("keep the face, pose and background"). `resolution` pada model tanpa resolusi = `400`.

## `/image/multi-edit`

Hanya `modelId`. JSON `{modelId, prompt, images:[base64|URL]}` atau multipart banyak part bernama `images` — **base lebih dulu**. Mendukung `quality`, `resolution` (diabaikan diam-diam bila tak didukung). Gambar >8K → `400`/`422`.

## `/image/upscale`

`{image:<base64 MENTAH>, scale:2|4, creativity?}` atau multipart. Strip prefix `data:…;base64,`. Output dibatasi 16.777.216 px (4096²); `scale` diturunkan diam-diam, tagihan tetap tarif 4× bila efektif >2.

## `/image/background-remove`

Tepat satu dari `image` (base64/data URI, kosong = `400`) atau `image_url`; multipart hanya `image`. Hasil `image/png` + alpha.

## Pilih model

Katalog 54 model generate; verifikasi id di server. Panduan (dari fakta per model):

| Kebutuhan | Model |
|---|---|
| foto orang/tempat/produk, serba bisa, SFW+eksplisit | `chroma` |
| anime/manga, karakter bernama, tag Danbooru | `wai-Illustrious` (prompt tag, ≤1500 char, awali `masterpiece, best quality`) |
| draf cepat, teks pendek | `z-image-turbo` (tak dilatih dewasa) |
| teks terbaca/poster/logo/infografik | `gpt-image-2-5-sunburst`, `nano-banana-pro`, `nano-banana-2-1`, `seedream-v5-5` |
| edit biasa, jaga wajah, teks, gabung, restorasi | `firered-image-edit` |
| edit eksplisit / lepas pakaian | `qwen-edit-uncensored` |

SFW saja: `nano-banana-pro*`, `gpt-image-2*`. Boleh eksplisit: `seedream-v5-5`, `chroma`, `krea-2-turbo`, `wai-Illustrious`, `qwen-edit-uncensored`.
`firered`/`qwen` merujuk gambar sebagai `Picture 1`, `Picture 2` sesuai urutan, maks 3 sumber, keluaran ~1 MP.

## Rasio per kanal

`1:1` marketplace/persegi · `4:5` feed portrait · `9:16` stories/reels · `16:9`/`21:9` hero/thumbnail YouTube · `3:2`/`4:3` cetak.

## Jebakan

- Cek `x-venice-is-content-violation` **sebelum** decode; blokir = `200` + placeholder.
- `variants` dengan `return_binary:true` = `400`.
- Model Grok Imagine mengembalikan byte provider apa adanya: percaya `Content-Type`, jangan `format`.
- `PRIVATE_ONLY` tak bisa model `anonymized` (hampir semua model edit + `bria-bg-remover`) → `403`.
- Cutout PNG; konversi ke JPEG menghilangkan transparansi.
- `enhance_prompt` dan gambar input ekstra (`pricing.inputImages`) menambah biaya.
