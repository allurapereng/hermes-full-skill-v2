# Lisensi 3 repo (dari GitHub API `license.spdx_id`)

| Repo | SPDX | Berkas LICENSE di klon | Arti praktis |
| --- | --- | --- | --- |
| `heygen-com/hyperframes` | **Apache-2.0** | ya (`LICENSE`, header "Apache License Version 2.0") | Bebas pakai/ubah/distribusi, termasuk komersial; sertakan NOTICE/atribusi. |
| `remotion-dev/skills` | **None** | **tidak ada berkas LICENSE** | API tidak melaporkan lisensi. Jangan asumsikan bebas — perlakukan sebagai "semua hak dipertahankan" sampai pemilik memberi izin eksplisit. |
| `OpenMontageInc/OpenMontage` | **AGPL-3.0** | ya (`LICENSE`, header "GNU AFFERO GENERAL PUBLIC LICENSE Version 3") | Kuat (copyleft jaringan): memodifikasi dan menjalankannya sebagai layanan jaringan mewajibkan menyediakan sumber ke pengguna. |

## Catatan

- `remotion-dev/skills` hanya berisi teks skill (markdown). Karena tidak ada LICENSE, aman untuk **membaca**
  dan mengikuti polanya, tetapi **jangan salin berkas skill-nya** ke produk/distribusi tanpa klarifikasi.
- Merek "Remotion" punya lisensi produk sendiri untuk runtime-nya (`remotion` npm) — paket runtime bukan objek
  verifikasi di sini; yang diperiksa adalah repo skill-nya.
- HyperFrames memakai merek HeyGen dan punya aplikasi Studio berbayar terpisah (Pro $25/bln); framework-nya
  sendiri tetap Apache-2.0 dan bebas.
- OpenMontage AGPL: jika kamu hanya memakai salinannya di satu VPS untuk produksi konten pribadi, kewajiban
  publikasi sumber baru muncul saat kamu menyediakan versi modifikasi sebagai layanan ke pihak lain.
