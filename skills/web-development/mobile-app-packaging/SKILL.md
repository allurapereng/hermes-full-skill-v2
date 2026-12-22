---
name: mobile-app-packaging
description: "Use when wrapping a web panel as an APK or iOS PWA."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [android, apk, ios, pwa, webview, packaging]
triggers:
  - "user minta aplikasi Android atau APK dari panel web yang sudah jalan"
  - "user minta versi iPhone atau profil pemasangan dari panel yang sama"
  - "perlu halaman unduh plus QR untuk memasang aplikasi di HP"
  - "panel sudah mobile-friendly dan tinggal dibungkus jadi aplikasi"
dependencies: [openjdk-17, android-sdk, aapt2, d8, apksigner, zipalign]
metadata:
  hermes:
    category: web-development
    tags: [android, ios, pwa, apk]
    related_skills: [web-build-ship, web-visual-elite, publish-site]
---

# Bungkus panel web jadi aplikasi HP (Android APK / iPhone)

## When to use

- User minta "aplikasi Android" / APK dari panel web yang sudah jalan.
- User minta "versi iPhone" dari panel yang sama.
- Perlu halaman unduh + QR untuk memasang aplikasi di HP.
- Ingin menambah "rasa aplikasi" (tombol kembali, cache, layar penuh) tanpa menulis UI native.

**Bukan untuk:** membangun UI native (Jetpack Compose/SwiftUI) dari nol; `.ipa` yang ditandatangani (butuh macOS + Xcode + sertifikat Apple); rilis ke Play Store/App Store dengan kebijakan toko; audit keamanan WebView penuh (pakai skill mobile-pentest untuk pengujian).

Panelnya sudah jalan di server; aplikasinya cukup membungkus — jangan menulis ulang
UI native kecuali diminta eksplisit.

## Keputusan bentuk (tentukan di awal)

| Permintaan | Yang dibuat | Alasan |
|---|---|---|
| "APK Android" | WebView wrapper, build manual aapt2+d8 | ±17 KB, tak perlu Gradle/Studio |
| "versi iPhone / iOS" | PWA (manifest + apple meta) + profil `.mobileconfig` | `.ipa` MUSTAHIL dibuat di Linux |

Jangan janjikan `.ipa`: butuh macOS + Xcode + sertifikat Apple berbayar. Sampaikan
terus terang, lalu tawarkan PWA + WebClip sebagai cara resmi tanpa App Store.

## Langkah kerja (APK, Linux tanpa Gradle)

1. **JDK**: `apt-get install -y openjdk-17-jdk-headless unzip`; cek `javac -version`.
2. **SDK**: unduh `commandlinetools-linux-*.zip` dari dl.google.com, ekstrak ke
   `$HOME/android-sdk/cmdline-tools/latest`, lalu
   `yes | sdkmanager --licenses` dan `sdkmanager "platform-tools" "build-tools;34.0.0" "platforms;android-34"`.
   Unduhannya ±300 MB — jalankan sebagai proses latar, lanjut menyiapkan sumber.
3. **Sumber**: satu `MainActivity.java` (WebView) + `AndroidManifest.xml` + `res/mipmap-*/ic_launcher.png`.
   Manifest wajib `android:usesCleartextTraffic="true"` bila panel masih `http://`,
   dan `android:icon="@mipmap/ic_launcher"`.
4. **Build**: salin `scripts/build-apk.sh` ke akar proyek APK lalu jalankan. Urutannya:
   `aapt2 compile --dir res -o res.zip` → `aapt2 link -R res.zip --manifest … -I android.jar`
   → `javac -bootclasspath android.jar` → `d8 --lib android.jar --min-api 23`
   → tambahkan `classes.dex` ke APK (python `zipfile` mode `a`) → `zipalign -f 4`
   → `apksigner sign --ks …` → `apksigner verify`.
5. **Sajikan untuk unduh** dari panel: MIME `application/vnd.android.package-archive`
   + `Content-Disposition: attachment; filename="…apk"`. Uji `curl -o` lalu bandingkan
   `sha256sum` unduhan dengan berkas asli.
6. **Halaman unduh** dengan tombol, ukuran, versi, langkah pasang, dan QR
   (`qrcode` + `pillow`, simpan PNG, sajikan `image/png`).

Catatan dari build tanpa Gradle yang terdokumentasi: `aapt2` tidak bisa membuka path non-ASCII — salin proyek ke folder temp ASCII (mis. `/tmp/appbuild`) sebelum compile; alat native sering mencetak catatan ke stderr, jadi periksa exit code, bukan stderr. Untuk aset yang dibundel di APK, WebView dapat memakai virtual host `appassets.androidplatform.net` alih-alih `file://` agar service worker, storage, dan fetch berperilaku seperti web.

## Prosedur iPhone (PWA + WebClip)

Detail lengkap: `references/ios-install.md`. Ringkasnya:

- `manifest.json` dengan `start_url`/`scope` panel, `display: standalone`, ikon 192 + 512.
- Di `<head>` panel: `apple-mobile-web-app-capable`, `-status-bar-style`, `-title`,
  `<link rel="manifest">`, `<link rel="apple-touch-icon" sizes="180x180">`.
- Profil `.mobileconfig`: plist `PayloadType com.apple.webClip.managed` berisi `URL`,
  `Label`, `FullScreen`, `Icon` (base64 PNG). Sajikan dengan
  `application/x-apple-aspen-config` + `attachment`.
- Langkah user: Safari → Bagikan → Tambahkan ke Layar Utama; atau unduh profil →
  Pengaturan → Profil Diunduh → Pasang.

Field WebClip resmi (Apple Device Management): `Label` dan `URL` wajib; `FullScreen` true
membuka sebagai web app tanpa UI Safari; `IgnoreManifestScope` (iOS 14+) mengizinkan navigasi
keluar tanpa UI Safari; `IsRemovable` mengatur apakah clip bisa dihapus; `Precomposed` mencegah
kilau ikon; `TargetApplicationBundleIdentifier` (MDM) untuk membuka lewat app tertentu.
Ikon: PNG persegi, sebaiknya ≤400×400 px dan <1 MB sebelum dikompresi; sistem menskalakan dan
mengonversi. Di iOS, clip yang tidak bisa dihapus hanya hilang bersama profilnya.

## Pitfalls yang mahal kalau dilewat

- **Path aset harus absolut** (`/apk/qr.png`, bukan `qr.png`). Halaman yang dibuka di
  `/apk` (tanpa garis miring) membuat path relatif mendarat di `/qr.png` → 404, dan
  tombol/QR tampak rusak. Berlaku juga untuk panel di bawah prefiks proksi: hitung basis
  dari `location.pathname`, jangan andalkan path relatif.
- **Proksi sering membuang `Content-Disposition`.** Untuk unduhan APK/profil, tambahkan
  rute khusus di panel (baca berkas, kirim header sendiri) alih-alih mengandalkan proksi.
- **`aapt2 link` tanpa `-R res.zip`** menghasilkan APK tanpa ikon/label resource;
  `aapt2 dump badging` akan menunjukkan `icon=''`.
- **Urutan wajib**: zipalign SEBELUM apksigner. Menandatangani dulu lalu zipalign
  merusak tanda tangan.
- **WebView**: `setJavaScriptEnabled`, `setDomStorageEnabled`, `MIXED_CONTENT_ALWAYS_ALLOW`,
  tangani tombol kembali (`canGoBack`), buka tautan luar di browser.
- **Verifikasi sebelum lapor**: `apksigner verify` (v1/v2/v3), `aapt2 dump badging`
  (package, sdkVersion, launchable-activity), ukuran < 100 KB untuk wrapper WebView.
- **`.mobileconfig`: UUID baru setiap build.** Buat `PayloadUUID`/`PayloadIdentifier`
  dengan `uuid4()` saat menghasilkan profil. UUID yang dipakai ulang membuat iOS
  menganggap profil itu sudah terpasang dan tidak menawarkan pemasangan lagi saat
  bos mengunduh versi baru.
- **Verifikasi iOS dari server, bukan dari HP.** Buang asumsi "sudah bisa dipasang":
  parse balik profil dengan `plistlib.load` (cek `URL`, `FullScreen`, panjang `Icon`),
  parse `manifest.json` (cek `start_url`, `display`, daftar ikon), lalu `curl -D -`
  untuk memastikan MIME `application/x-apple-aspen-config` + `Content-Disposition`.
  Uji pasang di perangkat tidak bisa dilakukan dari Linux — katakan itu apa adanya
  dan minta bos mencoba; jangan mengklaim sudah teruji di iPhone.
- **`start_url`, `scope`, dan `src` ikon di manifest harus absolut** (`/panel/`,
  `/panel/icon-192.png`). Manifest relatif ikut rusak saat halaman dibuka tanpa
  garis miring, sama seperti kasus QR di atas.
- **Satu skrip build, dipakai berulang.** Setelah `MainActivity`/manifest/ikon diubah,
  jalankan ulang skrip yang sama dan pastikan `sha256sum` berubah; alamat unduh tetap,
  jadi bos tidak perlu tautan baru.
- **Jangan simpan sandi di aplikasi.** Login dikerjakan panel di dalam WebView.

## Sesuaikan tampilan agar terasa "aplikasi"

Suntik CSS dari `onPageFinished`: tabel `display:block; overflow-x:auto`,
`min-height:40px` untuk tombol/input, header `position:sticky`, dan media query
`max-width:760px` untuk huruf. Ini yang membuat versi HP terasa lebih responsif
tanpa menyentuh kode panel.

## Edge case

- **Path proyek memuat huruf non-ASCII** (mis. nama folder Korea/Indonesia beraksen): `aapt2` gagal membuka; build dari salinan ASCII.
- **Panel masih `http://`**: `usesCleartextTraffic` + `MIXED_CONTENT_ALWAYS_ALLOW`; untuk produksi lebih baik HTTPS.
- **Proksi membuang header unduhan**: rute khusus di panel, bukan andalkan proksi.
- **iOS mengunduh profil lama**: UUID dipakai ulang; buat UUID baru tiap build.
- **Ikon tidak muncul di Android**: `aapt2 link` tanpa `-R res.zip` atau ikon bukan di `res/mipmap-*`.
- **`d8` gagal karena JDK salah**: pakai JDK 17 headless; `javac -version` harus 17.
- **Ukuran APK >100 KB**: ada aset besar/original yang ikut masuk; buang sumber yang tidak dimuat.
- **`apksigner verify` gagal setelah zipalign**: urutan terbalik (tanda tangan dulu, align kemudian).

## Guardrail

- Jangan menjanjikan `.ipa` atau rilis App Store dari Linux; sampaikan batas platform apa adanya.
- Jangan menyimpan kredensial/sandi di dalam APK atau profil; biarkan panel menangani login.
- Jangan mengklaim "sudah teruji di perangkat" bila hanya diverifikasi lewat server; sebutkan bukti yang ada.
- Jangan menandatangani dengan keystore yang tidak jelas asal-usulnya; simpan keystore mode 0600 dan catat di laporan.
- Hapus data uji dan berkas build sementara setelah selesai.

## Kriteria selesai

- [ ] Bentuk yang diminta jelas (APK atau PWA/WebClip) dan batas platform disebutkan.
- [ ] Build menghasilkan berkas nyata; `apksigner verify` lulus dan `aapt2 dump badging` menunjukkan package/ikon/activity.
- [ ] `sha256sum` unduhan dari panel sama dengan berkas asli.
- [ ] Halaman unduh + QR memakai path absolut dan tampil di 390 px.
- [ ] Profil iOS (bila dibuat) lolos parse balik: `URL`, `FullScreen`, `Icon`, UUID baru, MIME + `Content-Disposition` benar.

## Verifikasi

- Jalankan `scripts/build-apk.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- `https://developer.apple.com/documentation/devicemanagement/webclip` — properti WebClip (`Label`, `URL`, `FullScreen`, `Icon`, `Precomposed`, `IgnoreManifestScope`, `IsRemovable`) dan tipe payload `com.apple.webClip.managed` (dibuka 2026-12-21).
- `https://developer.android.com/reference/android/webkit/WebSettings` — daftar setelan WebView termasuk `MIXED_CONTENT_ALWAYS_ALLOW` (dibuka 2026-12-21).
- `https://dev.to/moojungmakes/building-an-android-apk-from-a-web-game-without-gradle-aapt2-javac-d8-apksigner-55j4` — pipeline aapt2/javac/d8/apksigner dan jebakan (`aapt2` non-ASCII path, stderr, virtual host `appassets.androidplatform.net`) (dibuka 2026-12-21).
