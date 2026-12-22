## Mesin yang BENAR-BENAR ada di mesin ini

Diverifikasi di VPS operator (2026-12-14):

| Mesin | Status | Cara panggil |
|---|---|---|
| **Wiro / Seedream 5.5** | ADA — utama (gen + edit) | `python3 ${HERMES_SKILL_DIR}/../wiro-seedream/scripts/wiro_image.py` · kunci `/root/.secrets/wiro.key` |
| **Leonardo Phoenix** | ADA — cadangan (edit + gen) | `python3 ${HERMES_SKILL_DIR}/../wiro-seedream/scripts/leo_edit.py` · kunci `/root/.secrets/leonardo.key` |
| ComfyUI / SDXL lokal | **TIDAK ADA** — tanpa GPU, tanpa server comfy | jangan janjikan; tawarkan Wiro, atau jelaskan cara memasang |
| Model video lokal (LTX/H3) | **TIDAK ADA** — tidak ada GPU | prompt tetap bisa ditulis; eksekusinya lewat penyedia luar |

Aturan: **jangan pernah** mengaku sudah memanggil `comfy_router`, `flux_director`, atau sub-agent lain yang tidak ada di runtime ini. Nama-nama itu dari template pihak lain.

