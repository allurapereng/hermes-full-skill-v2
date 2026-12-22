## RL (GRPO-style) — layout pre-shift

```python
ob_len = len(prompt_tokens)
full_ids = prompt_tokens + sample.tokens
datum = {
    "input_ids": full_ids,
    "attention_mask": [1] * len(full_ids),
    "old_logprobs": [0.0] * (ob_len - 1) + sample.logprobs + [0.0],
    "advantages":   [0.0] * (ob_len - 1) + [adv] * len(sample.tokens) + [0.0],
}
fb, opt = model.train_step(data, lr=4e-5, loss_fn="importance_sampling")
```

- Sinyal respons mulai indeks `prompt_len - 1` (posisi prompt terakhir memprediksi token respons pertama) dan berakhir dengan satu `0.0`.
- **Lewati grup dengan advantage nol** (semua reward sama) — gradiennya nol.
- `model.sample` selalu mengembalikan `list[list[Sample]]` walau satu prompt.
- Jangan menghitung ulang `old_logprobs` di klien — pakai `Sample.logprobs` apa adanya; bila tokenisasi dilakukan server, bangun datum dari `Sample.prompt_token_ids`.

