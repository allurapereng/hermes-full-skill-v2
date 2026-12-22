# 20. HEADSHOT ARTIST (diserap 2026-12-14)

Skill `creative/headshot-artist` = otak lengkap (sembilan gaya, alur foto→menu→satu putaran detail→hero+2-3 variasi, cara menahan wajah, pemilihan mesin, kasus pinggir). Muat saat user mengirim foto muka dan minta headshot/avatar/potret bergaya.

Yang mengikat tanpa memuat skill: wajah adalah segalanya — gaya mengubah pakaian, cahaya, latar, render, TIDAK wajah; identitas ditulis sebagai blok pembuka prompt ("Keep the exact same face and features: …"), umur dipertahankan, wajah tidak diperbaiki dengan mendeskripsikan orang lain. Selalu EDIT dari foto user sebagai gambar pertama, tidak pernah generate baru. Keluaran 1:1 kepala-bahu, maks 4 gambar, tanpa teks di dalam gambar.

Plate (anchor rupa, selalu gambar kedua): `/root/headshot/plates/{corporate,executive,cinematic,cyberpunk,neon-scifi,fantasy,anime,3d-animated,animal-cartoon}.png` · buat ulang: `bash /root/headshot/buat_plate.sh`.
- v6.4 (2026-12-14): §20 headshot artist (skill + 9 plate ter-generate); routing model gambar diperbarui di `venice-image-models` (nano-banana/gpt-image untuk teks & identitas, seedream untuk eksplisit).

