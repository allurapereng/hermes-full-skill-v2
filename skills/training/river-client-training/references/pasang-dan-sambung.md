## Pasang dan sambung

```bash
pip install river-client   # Python 3.12+
```

```python
import os, river_client as river
client = river.Client(api_key=os.environ["RIVER_API_KEY"], endpoint="api.river.ai")

with client.session(project="grpo-math", run="lr4e-5-r16") as session:
    model = session.create_model(
        base_model="Qwen/Qwen3.6-35B-A3B-FP8",
        lora=river.LoraConfig(rank=16, train_unembed=True),
    )
```

- Kwarg `client.session(...)` menjadi **session tag**; `project` menaruh run di project Console, `run` adalah nama yang tampil di legenda chart.
- `LoraConfig`: `rank` (maks 32), `train_attn`/`train_mlp` (default nyala), `train_unembed` (default mati).
- **`train_unembed=True` untuk RL**: memberi adapter di `lm_head` sehingga update kebijakan bisa langsung menaikkan/menurunkan probabilitas token yang di-sample, bukan hanya lewat hidden state.

