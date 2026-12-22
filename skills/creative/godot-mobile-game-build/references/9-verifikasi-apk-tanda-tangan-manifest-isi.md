## 9. Verifikasi APK — tanda tangan, manifest, isi

```bash
BT=/root/android-sdk/build-tools/34.0.0
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 $BT/apksigner verify --verbose --print-certs out.apk
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 /root/android-sdk/latest/bin/apkanalyzer manifest print out.apk
unzip -l out.apk | sort -k1 -nr | head -25
```

Yang dibaca dari tiga perintah itu:
- **Tanda tangan**: `Verified using v2 … true`, v3 true, DN penanda.
- **Manifest**: `minSdkVersion`/`targetSdkVersion`, `<uses-feature android:glEsVersion>`,
  dan **daftar `uses-permission`**. **Nol izin = bukti offline terkuat yang bisa
  diberikan sebuah APK** — pakai itu, jangan hanya menulis "tidak ada jaringan".
- **Isi**: hampir selalu `lib/*/libgodot_android.so` (puluhan MB) yang mendominasi
  ukuran, bukan aset game. Pisahkan "ukuran mesin" dari "ukuran karya kita" di
  laporan, dan pastikan hanya format tekstur target yang ikut terkemas
  (`.etc2.ctex` untuk Android, bukan s3tc).
- Kalau tidak ada `/dev/kvm` dan tanpa flag virtualisasi, emulator Android tidak
  bisa dipakai → katakan APK **tidak dipasang di perangkat**, jangan mengarang fps.

