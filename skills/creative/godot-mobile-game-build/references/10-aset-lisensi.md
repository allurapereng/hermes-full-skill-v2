## 10. Aset & lisensi

- **Hasilkan semua aset dari satu skrip ber-seed** (`tools/gen_world.py` + Pillow/numpy).
  Cerita lisensi jadi satu baris, dan aset bisa direproduksi. Skrip boleh memakai
  paket build-time (Pillow/numpy) — catat sebagai "build-time saja, tidak ikut APK".
- `ASSETS.md` tetap harus memuat **sumber daya pihak ketiga yang ikut ke dalam APK**
  walaupun semua asetmu sendiri. Yang paling mudah lupa: **font bawaan engine
  (tema default)**. Jangan menebak namanya — ambil berkas lisensi engine dan kutip:
  `curl -s https://raw.githubusercontent.com/godotengine/godot/<VER>/COPYRIGHT.txt`,
  lalu cari entri `thirdparty/fonts/*` (mis. `OpenSans*.woff2` = OFL-1.1) dan
  sumber pemilihannya di `scene/theme/default_theme.cpp`.
- Keystore penandatangan **bukan aset**, tapi aturan "tidak ada sandi/kunci di
  proyek" berlaku untuknya: simpan di `~/.android/`, jangan di repo.

