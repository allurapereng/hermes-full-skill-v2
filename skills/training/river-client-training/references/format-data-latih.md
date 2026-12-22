## Format data latih

List dict; setiap field selaras panjang `T` dan diindeks **posisi prediksi** (indeks `i` = prediksi dari posisi `i`):

| field | arti |
|---|---|
| `input_ids[i]` | token ke-i |
| `target_tokens[i]` | token yang diprediksi dari posisi i |
| `weights[i]` | bobot prediksi (cross_entropy) |
| `old_logprobs[i]` | logprob sampling (RL) |
| `advantages[i]` | advantage (RL) |
| `attention_mask[i]` | 1 token nyata, 0 padding |

Dua aturan universal:

1. `target_tokens` **opsional** — tanpa itu server mengisi target next-token (input_ids digeser satu, slot akhir nol).
2. **Posisi terakhir selalu diabaikan** — `weights[T-1]` / `advantages[T-1]` dipaksa 0.

Untuk chat SFT jangan menyusun template manual — pakai renderer:

```python
from river_client.renderers import get_renderer, TrainOnWhat
renderer = get_renderer("Qwen/Qwen3.6-35B-A3B-FP8")
datum = renderer.build_training_example(messages, train_on=TrainOnWhat.LAST_ASSISTANT).to_dict()
```

Default `to_dict()`: `normalize_weights=True` (bobot per contoh berjumlah 1,0) dan `shift_weights_for_pre_shift_loss=True` (jangan dimatikan — kalau dimatikan sinyal token completion bergeser satu posisi).

