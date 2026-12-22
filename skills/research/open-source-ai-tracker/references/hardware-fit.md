# Perhitungan Kecocokan Memori

## Rumus
`GB = params_miliar x bytes_per_weight x overhead(1.2)`

## Bytes per weight

| Presisi | bytes/weight | Catatan |
|---|---|---|
| FP16/BF16 | 2.0 | baseline, jarang realistis |
| Q8_0 | 1.06 | hampir lossless |
| Q6_K | 0.80 | aman |
| Q5_K_M | 0.70 | trade-off wajar |
| Q4_K_M | 0.56 | default praktis |
| Q3_K_M | 0.45 | tool-calling mulai rusak |
| Q2_K | 0.33 | hanya untuk chat kasual |

## KV cache
`KV_GB = 2 x layers x kv_heads x head_dim x ctx x bytes_kv / 1e9`

GQA memotong ini drastis. Pakai `--cache-type-k q8_0 --cache-type-v q8_0` untuk memangkas sekitar separuh.

## Contoh
- Model 8B pada Q4_K_M: `8 x 0.56 x 1.2 = 5.4 GB` + KV cache. Di mesin 8 GB: layak, ctx 8k.
- Model 70B pada Q4_K_M: `70 x 0.56 x 1.2 = 47 GB`. Butuh 2 node 24 GB + RPC, atau offload CPU dengan penalti 3-10x latensi.

## Batas praktis
- VRAM tersisa minimal 1.5 GB untuk driver dan CUDA context.
- Di bawah 4 tok/s, agentic loop jadi tidak nyaman.
- Multi-node hanya untuk kasus RAM-bound, bukan VRAM-bound: bandwidth jaringan 1 GbE membatasi t/s.
