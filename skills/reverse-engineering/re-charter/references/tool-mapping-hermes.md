# Peta alat — baca sebelum dipakai

Charter menyebut kapabilitas yang di sini berupa tool bawaan. Di Hermes:

| Disebut di charter | Ganti dengan |
|---|---|
| jalankan readelf / patch lalu verifikasi | `terminal` |
| tulis patch_*.py, baca offset | `write_file` / `read_file` |
| load skill | `skill_view` atau `read_file` |
| review independen sebelum fix diterima | `delegate_task` (sub-agent reviewer) |
| render tabel besar/diagram | HTML sandbox + screenshot |
| generate_image / edit_image | Wiro Seedream (`wiro_image.py`) / Leonardo cadangan / Venice `venice-image-generate` |

## Yang harus disesuaikan
Skill gambar menyebut nama model persis (chroma, wai-Illustrious, firered-image-edit, qwen-edit-uncensored, z-image-turbo). Di mesin ini urutannya Wiro → Leonardo → Venice; jangan biarkan agen memanggil model yang tidak ada.

## Parameter wajib
`--dry-run`, `--verify`, `--restore`, hash-gating, backup sidecar: semuanya kode Python di dalam `patch_*.py`. Runtime wajib punya hashlib, argparse, akses tulis. Uji `--restore` pada salinan sebelum menyentuh asli.
