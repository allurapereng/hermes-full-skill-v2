---
name: audiocraft-audio-generation
description: 'Use when audioCraft: MusicGen text-to-music, AudioGen.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# AudioCraft: Audio Generation

Guide to using Meta's AudioCraft for text-to-music and text-to-audio generation with MusicGen, AudioGen, and EnCodec.

## When to use AudioCraft

**Use AudioCraft when:**
- Need to generate music from text descriptions
- Creating sound effects and environmental audio
- Building music generation applications
- Need melody-conditioned music generation
- Want stereo audio output
- Require controllable music generation with style transfer

**Key features:**
- **MusicGen**: Text-to-music generation with melody conditioning
- **AudioGen**: Text-to-sound effects generation
- **EnCodec**: High-fidelity neural audio codec
- **Multiple model sizes**: Small (300M) to Large (3.3B)
- **Stereo support**: Full stereo audio generation
- **Style conditioning**: MusicGen-Style for reference-based generation

**Use alternatives instead:**
- **Stable Audio**: For longer commercial music generation
- **Bark**: For text-to-speech with music/sound effects
- **Riffusion**: For spectogram-based music generation
- **OpenAI Jukebox**: For raw audio generation with lyrics

- Bukan untuk: text-to-speech/suara ucapan (pakai `tts`), transkripsi audio (pakai `whisper`), atau musik komersial panjang berlisensi jernih (Stable Audio).

## MusicGen-Style usage

### Style-conditioned generation

```python
from audiocraft.models import MusicGen

# Load style model
model = MusicGen.get_pretrained('facebook/musicgen-style')

# Configure generation with style
model.set_generation_params(
    duration=30,
    cfg_coef=3.0,
    cfg_coef_beta=5.0  # Style influence
)

# Configure style conditioner
model.set_style_conditioner_params(
    eval_q=3,          # RVQ quantizers (1-6)
    excerpt_length=3.0  # Style excerpt length
)

# Load style reference
style_audio, sr = torchaudio.load("reference_style.wav")

# Generate with text + style
descriptions = ["upbeat dance track"]
wav = model.generate_with_style(descriptions, style_audio, sr)
```

### Style-only generation (no text)

```python
# Generate matching style without text prompt
model.set_generation_params(
    duration=30,
    cfg_coef=3.0,
    cfg_coef_beta=None  # Disable double CFG for style-only
)

wav = model.generate_with_style([None], style_audio, sr)
```

## AudioGen usage

### Sound effect generation

```python
from audiocraft.models import AudioGen
import torchaudio

model = AudioGen.get_pretrained('facebook/audiogen-medium')
model.set_generation_params(duration=10)

# Generate various sounds
descriptions = [
    "thunderstorm with heavy rain and lightning",
    "busy city traffic with car horns",
    "ocean waves crashing on rocks",
    "crackling campfire in forest"
]

wav = model.generate(descriptions)

for i, audio in enumerate(wav):
    torchaudio.save(f"sound_{i}.wav", audio.cpu(), sample_rate=16000)
```

## EnCodec usage

### Audio compression

```python
from audiocraft.models import CompressionModel
import torch
import torchaudio

# Load EnCodec
model = CompressionModel.get_pretrained('facebook/encodec_32khz')

# Load audio
wav, sr = torchaudio.load("audio.wav")

# Ensure correct sample rate
if sr != 32000:
    resampler = torchaudio.transforms.Resample(sr, 32000)
    wav = resampler(wav)

# Encode to tokens
with torch.no_grad():
    encoded = model.encode(wav.unsqueeze(0))
    codes = encoded[0]  # Audio codes

# Decode back to audio
with torch.no_grad():
    decoded = model.decode(codes)

torchaudio.save("reconstructed.wav", decoded[0].cpu(), sample_rate=32000)
```

## Performance optimization

### Memory optimization

```python
# Use smaller model
model = MusicGen.get_pretrained('facebook/musicgen-small')

# Clear cache between generations
torch.cuda.empty_cache()

# Generate shorter durations
model.set_generation_params(duration=10)  # Instead of 30

# Use half precision
model = model.half()
```

### Batch processing efficiency

```python
# Process multiple prompts at once (more efficient)
descriptions = ["prompt1", "prompt2", "prompt3", "prompt4"]
wav = model.generate(descriptions)  # Single batch

# Instead of
for desc in descriptions:
    wav = model.generate([desc])  # Multiple batches (slower)
```

### GPU memory requirements

| Model | FP32 VRAM | FP16 VRAM |
|-------|-----------|-----------|
| musicgen-small | ~4GB | ~2GB |
| musicgen-medium | ~8GB | ~4GB |
| musicgen-large | ~16GB | ~8GB |

## Common issues

| Issue | Solution |
|-------|----------|
| CUDA OOM | Use smaller model, reduce duration |
| Poor quality | Increase cfg_coef, better prompts |
| Generation too short | Check max duration setting |
| Audio artifacts | Try different temperature |
| Stereo not working | Use stereo model variant |

## References

- **[Advanced Usage](references/advanced-usage.md)** - Training, fine-tuning, deployment
- **[Troubleshooting](references/troubleshooting.md)** - Common issues and solutions

## Resources

- **GitHub**: https://github.com/facebookresearch/audiocraft
- **Paper (MusicGen)**: https://arxiv.org/abs/2306.05284
- **Paper (AudioGen)**: https://arxiv.org/abs/2209.15352
- **HuggingFace**: https://huggingface.co/facebook/musicgen-small
- **Demo**: https://huggingface.co/spaces/facebook/MusicGen

## Detail references
- `references/common-workflows.md` — Common workflows
- `references/musicgen-usage.md` — MusicGen usage
- `references/core-concepts.md` — Core concepts
- `references/quick-start.md` — Quick start

## Alur kerja

1. Cek GPU dan driver: `nvidia-smi --query-gpu=name,memory.total --format=csv`; cocokkan dengan tabel VRAM.
2. Siapkan venv Python 3.9–3.11, pasang `torch`/`torchaudio` yang cocok dengan CUDA, lalu `audiocraft`.
3. Pilih model: `musicgen-small` (~2 GB FP16) → `musicgen-medium` → `musicgen-large`; stereo wajib varian `musicgen-stereo-*`; efek suara `audiogen-medium`; kompresi `encodec_32khz`.
4. Tulis prompt deskriptif (genre, mood, instrumen, tempo). Untuk mengikuti melodi, beri audio referensi 10–30 detik.
5. Tetapkan `duration` ≤30 detik per panggilan dan batch prompt yang mirip dalam satu `generate()`.
6. Simpan WAV dengan sample rate yang benar (MusicGen 32000, AudioGen 16000), lalu cek dengan `ffprobe`.
7. Verifikasi durasi, sample rate, kanal, dan level (`ffmpeg -af volumedetect`) sebelum menyerahkan berkas.

## Perintah nyata

```bash
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install audiocraft
# alternatif dari repo + demo app:
# git clone https://github.com/facebookresearch/audiocraft && cd audiocraft && pip install -e .

python - <<'PY'
import torch, torchaudio
from audiocraft.models import MusicGen
print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu")
model = MusicGen.get_pretrained("facebook/musicgen-small")
model.set_generation_params(duration=8)
wav = model.generate(["lo-fi hip hop with warm piano, 80 bpm"])
print(tuple(wav.shape), float(wav.abs().max()))
torchaudio.save("out.wav", wav[0].cpu(), sample_rate=32000)
PY
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,duration -of default=nw=1 out.wav
ffmpeg -i out.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

## Jebakan

- `duration` di atas ~30 detik pada model medium/large memicu CUDA OOM; potong per segmen, jangan naikkan durasi.
- `encodec_32khz` menolak input selain 32000 Hz; AudioGen menghasilkan 16000 Hz. Tanpa resample, hasil decode terdistorsi.
- `torchaudio.save` butuh tensor CPU float; tensor CUDA atau `float16` gagal ditulis.
- Output stereo hanya dari checkpoint `musicgen-stereo-*`; model mono tetap mono walau diminta stereo.
- `musicgen-style` butuh `set_style_conditioner_params` sebelum `generate_with_style`; untuk style-only set `cfg_coef_beta=None`.
- `model.half()` hanya untuk GPU; di CPU banyak layer tidak mendukung half.
- Prompt berisi nama artis biasanya diabaikan; tulis genre + instrumen + tempo.
- Bobot diunduh dari Hugging Face ke `~/.cache/huggingface`; kegagalan jaringan muncul sebagai error load model, bukan bug kode.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/facebookresearch/audiocraft — repo resmi, API `MusicGen`/`AudioGen`/`Encodec`.
- https://arxiv.org/abs/2306.05284 — MusicGen: text-to-music dan melody conditioning.
- https://arxiv.org/abs/2209.15352 — AudioGen: text-to-sound effects.
- https://huggingface.co/facebook/musicgen-small — kartu model dan ukuran checkpoint.
