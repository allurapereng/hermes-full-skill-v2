## Gambar (multimodal)

Semua Qwen3.5/3.6 dan Kimi K2.x vision-capable. Kirim byte PNG/JPEG; format dideteksi dari magic header. Gunakan `image_part(...)` + renderer supaya buku placeholder tervalidasi (satu gambar = satu placeholder). Mismatch hanya lolos bila memakai jalur mentah `prompt_token_ids=` + `images=`.

```python
from river_client.renderers import image_part
messages = [{"role": "user", "content": [image_part(png, format="png", height=224, width=224),
                                          {"type": "text", "text": "Warna lingkaran?"}]},
            {"role": "assistant", "content": "merah"}]
datum = renderer.build_training_example(messages).to_dict()
```

Untuk sampling banyak prompt multimodal sekaligus: `prompts=[...]` + `images=list[list[bytes]]` (list datar = gambar sama untuk semua prompt).

