# Toolchain & export Android — nilai yang terukur

Semua angka di berkas ini berasal dari jalan nyata di VPS headless (Godot 4.7.2,
Ubuntu 22.04, JDK 17, tanpa GPU). Perlakukan sebagai titik awal penganggaran,
rumusnya yang penting.

## 1. Ukuran unduhan (untuk menganggar waktu)

| Berkas | Ukuran |
|---|---|
| `Godot_v<VER>-linux.x86_64.zip` (editor) | ~78 MB |
| `Godot_v<VER>_export_templates.tpz` | ~1,28 GB (berisi android_debug.apk ~127 MB, android_release.apk ~105 MB, android_source.zip ~214 MB, linux/windows/macos/web) |
| `commandlinetools-linux-<BUILD>_latest.zip` | ~154 MB |
| APK hasil akhir (arm64-v8a, satu kota kecil) | ~30 MB, didominasi `libgodot_android.so` (~71 MB mentah) |

The `templates.tpz` **wajib** walau hanya mengekspor Android: tanpa folder
`~/.local/share/godot/export_templates/<VER>/` tombol Export tidak menemukan
template sama sekali.

## 2. Blok `export_presets.cfg` yang terbukti

Kunci yang benar-benar dibaca (sisanya berdefault aman). Taruh di
`game/export_presets.cfg`, **tanpa** baris keystore:

```ini
[preset.0]
name="Android"
platform="Android"
runnable=true
export_filter="all_resources"
export_path="../build/game.apk"
script_export_mode=2

[preset.0.options]
custom_template/debug=""
custom_template/release=""
gradle_build/use_gradle_build=false
gradle_build/export_format=0
architectures/armeabi-v7a=false
architectures/arm64-v8a=true
version/code=1
version/name="1.0.0"
package/unique_name="com.example.prototype"
package/name="Nama Game"
package/signed=true
package/app_category=2
screen/immersive_mode=false
screen/support_small=true
screen/support_normal=true
screen/support_large=true
screen/support_xlarge=true
user_data_backup/allow=false
permissions/custom_permissions=PackedStringArray()
apk_expansion/enable=false
```

`package/signed=true` memaksa penandatanganan — jadi preset **wajib** punya
keystore release saat `--export-release`. Bila tidak ingin kredensial di repo,
pakai pola salin-ke-scratch di `templates/build_apk.py`.

## 3. Perintah export & verifikasi, berurutan

```bash
mkdir -p build
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
  godot --headless --path game --export-release "Android" build/game.apk

# 1) tanda tangan
BT=/root/android-sdk/build-tools/34.0.0
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 $BT/apksigner verify --verbose --print-certs build/game.apk

# 2) manifest (SDK, glEs, izin)
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
  /root/android-sdk/latest/bin/apkanalyzer manifest print build/game.apk

# 3) isi & komposisi ukuran
unzip -l build/game.apk | sort -k1 -nr | head -25
unzip -l build/game.apk | awk '{print $NF}' | grep -oE "\.[a-z0-9]+$" | sort | uniq -c | sort -rn
sha256sum build/game.apk
```

Yang harus muncul: `Verified using v2 scheme … true` dan v3 true; manifest dengan
`minSdkVersion`/`targetSdkVersion` + `<uses-feature android:glEsVersion="0x30000"
android:required="true">`; dan daftar izin — **nol `<uses-permission>` = tidak
bisa membuka soket**, itulah bukti offline yang sebenarnya.

## 4. Membaca komposisi ukuran APK

Contoh nyata (kota prosedural 236 m, 32 bangunan, 338 properti):

| Komponen | Ukuran mentah |
|---|---|
| `lib/arm64-v8a/libgodot_android.so` | 71.114.944 B |
| `classes.dex` | 5.135.696 B |
| `lib/arm64-v8a/libc++_shared.so` | 1.374.336 B |
| `ground….etc2.ctex` (2048², ETC2 + mipmap) | 2.796.268 B |
| 4× facade 256² ETC2 | 43.756 B masing-masing |
| `city_layout.json` | 37.982 B |
| skrip terkompilasi (`.gdc`) | ~100 KB total |

Kesimpulan yang wajib ditulis di laporan: **ukuran APK ditentukan engine, bukan
aset**. Menyetel `textures/vram_compression/import_etc2_astc=true` di
`project.godot` membuat Godot mengimpor ETC2/ASTC (dan s3tc untuk desktop); untuk
build Android saja yang terkemas hanya `.etc2.ctex` — periksa dengan perintah
`unzip -l` di atas, jangan diasumsikan.

Tekstur besar tidak perlu tangan: importer default 3D sudah VRAM-compressed +
mipmap. Yang perlu diingat hanya: **jangan** mengubah peta 2048² jadi 24-bit
lossless tanpa sadar — itu yang membuat APK membengkak puluhan MB.

## 5. Kalau butuh emulator: cek dulu

```bash
ls -la /dev/kvm; grep -o "vmx\|svm" /proc/cpuinfo | sort -u
```

Tanpa `/dev/kvm` **dan** tanpa flag virtualisasi, emulator x86_64 praktis tidak
bisa dipakai (boot bermenit-menit atau gagal), dan emulator ber-GPU-host tidak
punya GPU di VPS. Konsekuensinya jujur di laporan: **APK tidak dipasang di
perangkat; fps perangkat = belum terverifikasi.** Jangan menyulap angka
rasteriser software menjadi klaim perangkat.
