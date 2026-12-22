# Teks: chat, responses, decisions, embeddings

Prefix `/api/v1`. Auth `Authorization: Bearer $K` atau `SIGN-IN-WITH-X` (x402). Top-level schema **ketat** — field tak dikenal `400`; kunci `venice_parameters` tak dikenal dibuang diam-diam. Alias kompat yang ditulis ulang sebelum validasi: `input`→`messages`, `max_output_tokens`→`max_tokens`, `web_search`→`enable_web_search`, `promptCacheKey`→`prompt_cache_key`.

## `/chat/completions` — field inti

| Field | Catatan |
|---|---|
| `model` | id, trait (`default`, `default_code`), atau alias kompat. Toleran titik/underscore/spasi dan prefix `venice-`. Suffix fitur: `model:enable_web_search=on&strip_thinking_response=true` |
| `messages` | 1+, role `system`/`developer`/`user`/`assistant`/`tool`. Assistant tanpa `content`/`tool_calls` dibuang |
| sampling | `temperature` 0–2, `top_p` 0–1, `top_k`, `min_p`, `min_temp`, `max_temp` |
| repetisi | `repetition_penalty` ≥0, `frequency_penalty`, `presence_penalty` −2..2 |
| `max_completion_tokens` | cap output termasuk reasoning; `max_tokens` usang; di atas `model_spec.maxCompletionTokens` → `400` |
| `n`, `seed`, `stop`/`stop_token_ids`, `logprobs`/`top_logprobs` | n dibayar semua |
| `stream`, `stream_options.include_usage` | SSE; Venice tetap mengirim chunk usage |
| `response_format` | `json_schema` (taruh skema di `json_schema.schema`, butuh `supportsResponseSchema`), `json_object` (usang), `text` |
| `tools`, `tool_choice`, `parallel_tool_calls` | function calling; round-trip `reasoning_details`/`thought_signature` utuh |
| `reasoning_effort` / `reasoning.effort` | `none`…`max`; `reasoning.enabled:false`, `reasoning.summary` |
| `prompt_cache_key`, `prompt_cache_retention` | `default`/`extended`/`24h` |
| `verbosity` / `text.verbosity` | `low`/`medium`/`high`/`auto` |
| `anon_user_id` | 1–128 ASCII, tanpa `||`; bukan alias `user` |
| `fallbacks` | ≤10, khusus rute Anthropic |

Gerbang kapabilitas (400 sebelum inferensi): `image_url` → `supportsVision`; `audio` → `supportsAudioInput` (audio **selalu base64**, tak boleh URL); `video_url` → `supportsVideoInput` (maks 3, URL publik tanpa redirect). URL gambar/video harus publik tanpa redirect (S3 ter-sign atau localhost gagal). Model vision satu-gambar membuang gambar lama → taruh di pesan user terakhir.

### `venice_parameters`

`character_slug` (slug tak dikenal `404`; menambahkan system prompt karakter) · `strip_thinking_response` · `disable_thinking` · `enable_e2ee` (default `true` bila header E2EE ada; `false` = TEE saja) · `enable_web_search` `off`/`auto`/`on` · `enable_web_scraping` · `enable_web_citations` (`^1^` markers) · `include_search_results_in_stream` · `return_search_results_as_documents` (tool call sintetis `web_search_call`, `finish_reason:tool_calls`, jangan dieksekusi) · `include_venice_system_prompt` · `enable_x_search` (Grok, `supportsXSearch`).

Biaya pencarian: $0.01 per request ber-search, $0.01 per URL scrape, $0.01 per X search. Sitasi non-stream ada di `venice_parameters.web_search_citations[]` (`url`,`title`,`content`,`date`). Search dilewati pada E2EE, saat pesan user terakhir berisi gambar, dan saat scraping menemukan URL.

### Streaming

SSE `data: {...}` per delta, `data: [DONE]` penutup. Kegagalan setelah header tetap `200` dengan chunk error in-band (`type:server_error`, `code:model_overloaded`, `retry_after`) lalu `[DONE]`. Anggap terminal.

## `/responses` (Alpha)

`{model, input}` → `output[]` bertipe: `reasoning` (`summary[]`), `message` (`output_text` + `annotations[]`), `function_call` (`name`,`arguments`,`call_id` → jawab `function_call_output` dengan `call_id` sama), `web_search_call` (penanda). `url_citation` hanya untuk penanda satu-indeks `^n^` + `enable_web_citations`. Stateless: `previous_response_id` diabaikan; item reasoning di `input` dibuang. `character_slug` tak dikenal **tidak** `404` (jalan tanpa karakter, tanpa system prompt user, tanpa prompt Venice). `tool_choice` harus bentuk `{type:"function",function:{name}}`.

## `/decisions`, `/systemone` (Beta)

`{model:"jev-latest", state, questions}`. `state` string non-kosong / array ≥1 / objek bebas. `questions` = map id → `{type, instructions, criteria}`; `instructions` wajib tiap tipe; dievaluasi paralel & terisolasi, id tak dikirim ke model.

| `type` | `criteria` | Jawaban |
|---|---|---|
| `noul` | opsional `{true,false}` | `noul`: 0–1 (tanpa `confidence`) |
| `choice` | wajib map `opsi → deskripsi|null` | `choice`, `probabilities`, `confidence`; sertakan opsi `other` |
| `score` | wajib array level (≥2, rendah→tinggi) | posisi pada rubrik |

Batas: `maxStateTokens` 32000 (state + pertanyaan terpanjang), `maxTotalTokens` 64000. Harga $0.042/1M token input, output $0; ditagih dari `usage` setelah sukses — respons rusak = `500` tanpa tagihan. 100 RPM (paid). Alias `jev-1-13-0`, `typesafe-jev`. `PRIVATE_TEXT`/`PRIVATE_ONLY` → `403`.

## `/embeddings`

`{model, input: string|string[], encoding_format:"float", dimensions?}`. `text-embedding-bge-m3` dsb. **Array token ditolak** (`400 "Token array inputs are not supported…"`). Batch ≤2048; item kosong dalam array tidak dicek → saring sendiri. `--compressed`. Normalisasi L2 tergantung model — verifikasi `Math.hypot(...v)≈1`. Simpan `model` (+`dimensions`) bersama vektor. `PRIVATE_TEXT` hanya boleh model `private` (model `anonymized`/OpenAI-compat → `403`).

## Jebakan

- `n>1` + reasoning model OpenAI menolak `seed`, `stop`, penalty non-nol.
- `web_search`/`x_search` sebagai entri `tools` bukan pencarian Venice.
- `max_tokens` diabaikan bila `max_completion_tokens` ada.
- `/responses` tanpa validasi slug bisa jalan tanpa konteks — validasi via `GET /characters/{slug}` (Bearer) atau pakai chat.
