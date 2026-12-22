# Jalur gratis dengan limit besar (butuh kunci sendiri)

Kunci gratis resmi lebih tahan daripada kunci bocor. Simpan di `/root/.secrets/` atau env,
jangan di chat.

| Provider | Kunci | Limit gratis yang dilaporkan | Catatan |
|---|---|---|---|
| Groq | `GROQ_API_KEY` | ratusan req/hari, kecepatan sangat tinggi (LPU) | gratis, model llama/gpt-oss; 429 cepat pulih |
| Google AI Studio (Gemini) | `GEMINI_API_KEY` | kuota harian per model | OpenAI-compat di `generativelanguage.googleapis.com/v1beta/openai` |
| Cerebras | `CEREBRAS_API_KEY` | ±1 juta token/hari | model llama besar, latency rendah |
| NagaAI | `NAGA_API_KEY` | 100 req/hari untuk model `:free` | `scaledown/toolcall:free` konteks 1M; daftar lewat Discord |
| VoidAI | `VOIDAI_API_KEY` | kredit gratis awal | dashboard voidai.app |
| OpenRouter | `OPENROUTER_API_KEY` | 50 req/hari (naik 1.000/hari bila deposit $10) | hanya model `:free` |
| Mistral | `MISTRAL_API_KEY` | tier gratis terbatas | `mistral-small-latest` |
| api.airforce | `AIRFORCE_API_KEY` | model gratis (mistral/codestral) | model premium butuh saldo |

## Yang TIDAK berhasil (jangan diulang)

- Daftar `sk-...` dari repo GitHub (`dan1471`, `alksnd`, `hasnainabdi`): 39 kunci diuji, **0 hidup** (401 semua).
- `g4f.space/api/*`: `/v1/models` 200, chat **402 cake credits**; perlu bake PoW di g4f.dev/chat.
- `api.airforce` tanpa kunci: 401 walaupun modelnya berlabel gratis.
- InferencePort `sharktide-lightning.hf.space`: models 200, chat 401 (token app, bukan token statis).
- opencode-zen proxy: jalan, tetapi butuh `session.json` dari `capture.mjs` + CLI `opencode`.
- TypeGPT `api/models`: 525.

## Urutan pakai yang disarankan

1. Pollinations `openai-fast` bila hanya butuh sesekali (1 req/45 s).
2. Groq → Cerebras → Gemini untuk beban rutin (kunci gratis).
3. Naga `:free` untuk konteks 1M.
4. OpenRouter `:free` / Mistral sebagai cadangan.
