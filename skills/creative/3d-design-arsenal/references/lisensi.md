# Lisensi sumber & alat 3D — aturan pakai

Dicek 2026-12-07. **Cek ulang di sumber** sebelum pakai komersial; ini ringkasan, bukan nasihat hukum.

| Sumber / alat | Lisensi | Komersial | Atribusi | Catatan |
|---|---|---|---|---|
| Poly Haven (aset) | **CC0-1.0** | ya | tidak perlu | bebas total, termasuk jual hasil |
| Quaternius pack lama | **CC0-1.0** | ya | tidak perlu | — |
| Quaternius rilis baru (QAL v1.0) | Quaternius Asset License | ya | tidak perlu | **dilarang jual ulang aset mentah**; boleh masuk produk jadi |
| Khronos glTF-Sample-Assets | **per-model** | tergantung model | sering perlu | **DamagedHelmet = CC-BY-4.0 AND CC-BY-NC-4.0** → **NON-komersial**; SciFiHelmet/Corset/Lantern = CC0 |
| `@gltf-transform/cli` | **MIT** | ya | sertakan lisensi | — |
| `gltfpack` (meshoptimizer) | **MIT** | ya | sertakan lisensi | — |
| trimesh | **MIT** | ya | sertakan lisensi | — |
| three.js | **MIT** | ya | sertakan lisensi | — |
| Blender (jika dipasang) | **GPL-2.0+** | ya | — | GPL "menular" hanya pada Blender sendiri, bukan output .glb |
| `mcp-for-blender` (ahujasid) | **GPL-3.0** (+ bagian MIT) | ya | — | jangan campur kode berlisensi GPL ke produk tertutup tanpa paham |
| microsoft/TRELLIS | **MIT** | ya | sertakan lisensi | tetap butuh GPU |
| TencentARC/InstantMesh | **Apache-2.0** (kode+weight sendiri) | ya | tandai perubahan | pipeline default pakai weight **CC-BY-NC** (Zero123++) + lib **nvdiffrast non-komersial** → cek |
| Tencent-Hunyuan/Hunyuan3D-2 | **Other** (Community License) | terbatas | — | **excludes EU/UK/South Korea**; ≤1 juta MAU gratis |
| `kiri-ai/kiri` (Backprop) | **GPL-3.0** | ya | — | ini library **NLP**, bukan 3D |

## Aturan ringkas

1. **CC0 = paling aman** (Poly Haven, Quaternius pack lama, banyak Khronos). Pakai ini dulu.
2. **"CC-BY-NC" = racun untuk komersial.** Cek tiap model Khronos; DamagedHelmet tidak boleh dijual.
3. **QAL & lisensi komunitas (Hunyuan)** punya larangan redistribusi/regional — baca sebelum produk klien.
4. **MIT = sertakan teks lisensi.** GPL = hati-hati menautkan ke produk tertutup.
5. **Sertakan berkas LISENSI aset asli** di repo hasil; hilangnya jejak lisensi = risiko hukum.
