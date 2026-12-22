## 8. Export APK — keystore di LUAR repo

```bash
godot --headless --path game --export-release "Android" out.apk
```

- `--export-release` **MENOLAK** jalan tanpa `keystore/release` di preset — ia
  **tidak** jatuh ke debug keystore. Gejalanya menipu: log berhenti di 98%,
  `out.apk` **tetap ada** di disk, tapi barisnya `ERROR: Project export … 
  failed`. Periksa **log**, jangan keberadaan berkas.
- Kredensial **tidak boleh** ada di pohon yang dikirim. Jalur bersih = pola
  **salin-ke-scratch** (`templates/build_apk.py`): salin proyek ke `/tmp`, tempel
  tiga baris keystore ke preset **salinan**, export dari salinan, pohon asli
  tetap bersih. Verifikasi terakhir: `grep -c keystore/release game/export_presets.cfg`
  harus 0.
- APK release fungsional tidak butuh Gradle: `gradle_build/use_gradle_build=false`
  memakai template pra-bangun. Cukup `architectures/arm64-v8a=true` kalau
  targetnya HP modern (ukuran turun, `x86_64` tak berguna di HP).

