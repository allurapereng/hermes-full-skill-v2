# Katalog model & pemilihan

## `GET /models` — bentuk

`?type=text|image|video|music|tts|inpaint|embedding|decision|all`. Tanpa `type` = text; `all` menggabungkan (kunci bertabrakan, mis. `default` jadi model gambar). Tiap entri membawa `model_spec`:

| Blok | Isi |
|---|---|
| `capabilities` | `supportsVision`, `supportsMultipleImages`, `supportsAudioInput`, `supportsVideoInput`, `supportsFunctionCalling`, `supportsReasoning`, `supportsReasoningEffort`, `supportsResponseSchema`, `supportsE2EE`, `supportsTeeAttestation`, `supportsXSearch`, `supportsWebSearch`, `supportsStyleReferences`, `supportsOptimizePromptThinking`, … |
| `constraints` | `promptCharacterLimit`, `aspectRatios`, `resolutions`, `qualities`, `steps`, `durations`, `widthHeightDivisor`, `maxCompletionTokens`, `availableContextTokens` |
| `pricing` | `input`/`output`/`cache_input`/`cache_write` USD per 1M token, `extended.context_token_threshold`, per-gambar/`quality` (absen untuk video) |
| lain | `privacy` (`private`/`anonymized`), `uncensored` (dihilangkan, bukan `false`), `offline`, `deprecation`, `beta`, `regionRestrictions` (daftar negara **diblokir**) |

`user`/`store` tak dipakai di sini. Kunci ber-`ipAllowlist` dari IP lain → `403`; tanpa kunci = katalog publik penuh.

## Trait & alias

- `GET /models/traits?type=` → peta trait (`default`, `default_reasoning`, `most_intelligent`, `most_uncensored`, `highest_quality` (image), `default_code`, `default_vision`, `function_calling_default`, `fastest`). Hanya ada selama ada pemegang; hanya `text`/`image` berisi.
- Trait boleh dikirim langsung sebagai `model` — Venice menyelesaikannya per request.
- `GET /models/compatibility_mapping?type=` → alias lama (`gpt-4o`, `claude-3-5-sonnet-…`) → id Venice. Pemetaan per id, cek kapabilitas target.

## Urutan keputusan

1. **Lokal dulu** bila prompt ≤~500 token, tanpa kebutuhan kapabilitas/privacy/tool.
2. **Gerbang privasi**: data sensitif / kunci `PRIVATE_TEXT`/`PRIVATE_ONLY` → `privacy:"private"`. Minta E2EE → `supportsE2EE` (chat saja, `stream:true`, tanpa file/search/character). Minta TEE → `supportsTeeAttestation`.
3. **Modalitas**: gambar → `supportsVision` (+`supportsMultipleImages` bila >1); audio → `supportsAudioInput`; video → `supportsVideoInput`.
4. **Kapabilitas**: tool → `supportsFunctionCalling`; kode → `optimizedForCode`/`?type=code`; penalaran → `supportsReasoning`; JSON → `supportsResponseSchema`; X → `supportsXSearch`; anti-sensor → `uncensored`.
5. **Konteks**: prompt > `availableContextTokens` atau output > `maxCompletionTokens` → naik kelas.
6. **Override frontier**: "terbaik"/"paling pintar" → `most_intelligent`, lewati minimasi biaya.
7. **Minimasi biaya**: tier terendah; tie-break output $/1M lalu input $/1M.
8. **Saring**: buang `offline`, `deprecation`, region yang memblokir; `beta` hanya bila kunci punya akses.

## Tier privasi

| Tier | Selektor | Jaminan | Pakai saat |
|---|---|---|---|
| anonymized | `privacy:"anonymized"` | identitas disembunyikan; prompt tetap dilihat provider | non-sensitif; satu-satunya jalur ke Claude/GPT/Gemini |
| private | `privacy:"private"` | zero-retention kontraktual | default data user |
| TEE | `supportsTeeAttestation` | enclave + attestation (`GET /tee/attestation`) | data teregulasi |
| E2EE | `supportsE2EE` | TEE + enkripsi klien (ECDH secp256k1 → HKDF-SHA256 → AES-256-GCM) | kesehatan, legal, rahasia |

ID `tee-*` adalah alias tak terdaftar dari `e2ee-*` — jangan routing lewat prefix. Verifikasi klaim: `GET /tee/attestation?model=&nonce=` (64 hex) dan `GET /tee/signature?model=&request_id=`, 10/min per IP, tanpa auth.

## Estimasi biaya

```ts
const p = spec.pricing
const t = p.extended && inputTokens > p.extended.context_token_threshold ? p.extended : p
const cache = t.cache_input?.usd ?? t.input.usd
const cost = ((inputTokens - cached)/1e6)*t.input.usd + (cached/1e6)*cache + (outputTokens/1e6)*t.output.usd
```

Token cache-write ditagih tarif `cache_write`. Selalu baca `pricing` hidup; ID di dokumen hanya snapshot.

## Snapshot & refresh

`snapshots/text-routing.json.gz` (142 model, dibuat 2026-12-19) dan `routing-matrix.md` adalah snapshot routing. Segarkan dengan `python3 scripts/refresh_routing.py` (stdlib, tanpa kunci; `--dry-run` untuk cek). Snapshot >30 hari = curiga; `404` pada id = segera segarkan.

## Jebakan

- Katalog berubah: cache menit, bukan hari. ID usang → `404` (+pengganti bila ada).
- `uncensored` diuji `=== true`.
- Trait beda per `type`; tak ada default global.
- Key `modelPrivacy` memfilter `/models`; model terlarang → `403`.
- `regionRestrictions` = blokir, bukan izin.
