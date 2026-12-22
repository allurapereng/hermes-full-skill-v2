---
name: segment-anything-model
description: 'Use when segmentasi gambar atau video dengan SAM.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, vision, segmentation, sam, sam2, sam3, onnx]
triggers:
  - segmentasi gambar
  - SAM checkpoint
  - SamAutomaticMaskGenerator
  - SAM 2 video
  - SAM 3 text prompt
dependencies:
  - python>=3.10
  - torch>=2.2
  - onnxruntime
  - transformers>=5.1
metadata:
  hermes:
    category: models
---

# Segment Anything (SAM 1 / SAM 2 / SAM 3)

Tiga generasi dengan pintu masuk berbeda. Pilih dulu sebelum memasang model.

| Generasi | Rilis | Prompt | Cakupan | Kode |
|---|---|---|---|---|
| SAM 1 | 2023 | titik, kotak | gambar | `facebookresearch/segment-anything` |
| SAM 2 | 2024 | titik, kotak + memori | gambar & video | `facebookresearch/sam2` |
| SAM 3 | 2025-11-19 | teks/frasa benda, kotak contoh, titik | gambar & video | `facebook/sam3` di Transformers |

SAM 3 adalah **Promptable Concept Segmentation**: satu prompt konsep memasker *semua* instance yang cocok,
bukan satu objek saja. Ia tetap mempertahankan kemampuan visual-prompt SAM 2.

## When to use

- Memisahkan objek di satu gambar dari klik/titik atau kotak (SAM 1 / SAM 2).
- Melacak objek di video dan menghasilkan mask per frame (SAM 2 / SAM 3).
- Menemukan semua instance dari frasa teks, mis. `"yellow school bus"` (SAM 3).
- Mengekspor encoder ke ONNX untuk inferensi CPU/edge (SAM 1).

Bukan untuk: deteksi label tanpa masker atau grounding teks-ke-bbox (pakai keluarga Grounding DINO/OWL-ViT),
OCR, atau fine-tuning domain (resep ada di `references/advanced-usage.md`, bukan alur harian).

## Langkah kerja

1. Tentukan generasi dari tabel di atas. Video → SAM 2/3. Teks → SAM 3. ONNX → SAM 1.
2. Siapkan lingkungan: `torch>=2.2`; untuk SAM 3 `transformers>=5.1` (model masuk Transformers 2025-11-19).
   Untuk SAM 1/2 klon repo resmi dan unduh checkpoint `.pth`.
3. **SAM 3**: muat `Sam3Model` + `Sam3Processor` dari `facebook/sam3`, kirim `text=` (atau `input_boxes`
   + `input_boxes_labels`), lalu `post_process_instance_segmentation` dengan `target_sizes` asli.
4. **SAM 1**: `SamPredictor.set_image` lalu `predict(point_coords=..., point_labels=..., box=...)`;
   untuk semua objek pakai `SamAutomaticMaskGenerator`.
5. **SAM 2**: pakai `build_sam2_video_predictor` + `init_state` untuk video, atau `build_sam2` untuk gambar.
6. **ONNX**: `scripts/export_onnx_model.py --model-type vit_h --return-single-mask`; encoder gambar dan
   decoder dijalankan terpisah (`image_embeddings` dihitung lebih dulu).
7. Saring hasil dengan `predicted_iou` / `stability_score` (SAM 1) atau `threshold` (SAM 3), lalu hitung
   jumlah mask dan cek satu contoh secara visual.

## Contoh

SAM 3, prompt teks (API terverifikasi dari dokumentasi Transformers):

```python
import torch
from PIL import Image
from transformers import Sam3Model, Sam3Processor

device = "cuda" if torch.cuda.is_available() else "cpu"
model = Sam3Model.from_pretrained("facebook/sam3").to(device)
processor = Sam3Processor.from_pretrained("facebook/sam3")

image = Image.open("dapur.jpg").convert("RGB")
inputs = processor(images=image, text="wajan", return_tensors="pt").to(device)
with torch.no_grad():
    outputs = model(**inputs)

results = processor.post_process_instance_segmentation(
    outputs, threshold=0.5, mask_threshold=0.5,
    target_sizes=inputs.get("original_sizes").tolist(),
)[0]
print(len(results["masks"]), "instance")   # masks, boxes (xyxy), scores
```

SAM 1, semua objek:

```python
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator

sam = sam_model_registry["vit_b"](checkpoint="sam_vit_b_01ec64.pth").to("cuda")
gen = SamAutomaticMaskGenerator(sam, points_per_side=16, pred_iou_thresh=0.88)
masks = gen.generate(image_rgb)          # list of dict: segmentation, bbox, area, predicted_iou
```

SAM 1, ONNX decoder (embedding dihitung oleh encoder terpisah):

```python
import numpy as np, onnxruntime
ort = onnxruntime.InferenceSession("sam_onnx.onnx")
masks = ort.run(None, {
    "image_embeddings": image_embeddings,
    "point_coords": point_coords,        # float32, bentuk (1, N, 2)
    "point_labels": point_labels,        # float32, bentuk (1, N)
    "mask_input": np.zeros((1, 1, 256, 256), dtype=np.float32),
    "has_mask_input": np.array([0], dtype=np.float32),
    "orig_im_size": np.array([h, w], dtype=np.float32),
})
```

## Edge case (pitfalls)

- **OOM**: turunkan ke `vit_b`, perpendek sisi gambar, atau proses per batch kecil. Jangan menambah
  `torch.cuda.empty_cache()` sebagai obat permanen.
- **Objek kecil terlewat**: SAM 1 naikkan `points_per_side` (default 32); SAM 3 turunkan `threshold`,
  tapi siapkan false positive bertambah.
- **Mask menempel ke objek tetangga**: tambahkan titik negatif (`label=0`) atau kotak negatif pada SAM 3.
- **Bentuk tensor tertukar**: `flash_attn`/SAM memakai konvensi berbeda; untuk SDPA urutan `[B, H, S, D]`.
- **Hasil mentah SAM 3**: jangan pakai `outputs` langsung; resolusi harus dikembalikan lewat
  `target_sizes=inputs["original_sizes"]`, kalau tidak mask salah skala.
- **`--return-single-mask`**: hanya satu mask per prompt; butuh multimask jangan pakai flag ini.
- **SAM 2 vs SAM 3**: SAM 2 tetap yang terbaik untuk pipeline video yang sudah stabil; SAM 3 untuk prompt
  konsep. Jangan menganggap checkpoint SAM 1 bisa melacak video.

## Guardrail

- Jangan mengklaim SAM 1/2 bisa segmentasi konsep bebas dari teks — itu fitur SAM 3.
- Unduh checkpoint hanya dari repo/HF resmi; cek ruang disk sebelum mengunduh model besar.
- Mask untuk keputusan medis, keselamatan, atau hukum wajib direview manusia; ini model zero-shot.
- Cek lisensi kartu model sebelum dipakai komersial (SAM 1/2 Apache-2.0; SAM 3 lihat kartu HF).

## Kriteria selesai

- [ ] Generasi model dipilih sesuai tabel dan tersimpan di catatan run.
- [ ] Skrip contoh berjalan pada satu gambar uji dan mencetak jumlah mask.
- [ ] Satu contoh diperiksa visual: mask tidak salah skala dan objek yang diminta tercover.
- [ ] Threshold/filter disebutkan; tidak ada klaim kualitas tanpa angka.

## Sumber

- https://ai.meta.com/research/sam3/ (SAM 3: teks, exemplar, visual prompt, gambar+video)
- https://huggingface.co/docs/transformers/v5.1.0/en/model_doc/sam3 (API `Sam3Processor`, `post_process_instance_segmentation`, rilis 2025-11-19)
- https://github.com/facebookresearch/segment-anything (SAM 1, checkpoint, ONNX)
- https://github.com/facebookresearch/sam2 (SAM 2, `SAM2VideoPredictor`, video)

## Referensi

- `references/quick-start.md`, `references/automatic-mask-generation.md`, `references/troubleshooting.md`
- `references/advanced-usage.md` (batching, fine-tuning), `references/when-to-use-sam.md`
