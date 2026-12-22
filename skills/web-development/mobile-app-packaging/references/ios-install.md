# iOS tanpa App Store: PWA + WebClip

`.ipa` tidak bisa dibangun di Linux (butuh macOS, Xcode, sertifikat Apple).
Dua jalur resmi yang bisa disiapkan dari server Linux:

## 1. PWA (Tambahkan ke Layar Utama)

Berkas di folder web panel:

```
manifest.json          start_url & scope = path panel, display=standalone,
                       background_color/theme_color, icons 192 & 512
apple-touch-icon.png   180x180 (iOS memakai ini untuk ikon home screen)
icon-192.png / icon-512.png  (512 dengan purpose "any maskable")
```

Di `<head>` halaman panel:

```html
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Nama Pendek">
<link rel="manifest" href="/panel/manifest.json">
<link rel="apple-touch-icon" sizes="180x180" href="/panel/apple-touch-icon.png">
```

Langkah user: Safari → Bagikan → **Tambahkan ke Layar Utama**. Chrome di iOS tidak
bisa memasang; sebutkan ini di halaman petunjuk.

## 2. Profil WebClip (.mobileconfig)

Dibuat dengan `plistlib`, satu payload:

```python
{
  "PayloadType": "Configuration", "PayloadVersion": 1,
  "PayloadIdentifier": "com.<org>.<app>.webclip",
  "PayloadUUID": <uuid4 upper>, "PayloadDisplayName": ...,
  "PayloadContent": [{
     "PayloadType": "com.apple.webClip.managed", "PayloadVersion": 1,
     "PayloadIdentifier": "...webclip.klip", "PayloadUUID": ...,
     "URL": "http://host/panel/", "Label": "Nama",
     "IsRemovable": True, "FullScreen": True,
     "Icon": <png 180px base64>,
  }],
}
```

Sajikan dengan header `Content-Type: application/x-apple-aspen-config` dan
`Content-Disposition: attachment; filename="…mobileconfig"`. Tanpa `attachment`,
Safari bisa menampilkan isi plist sebagai teks.

Langkah user: ketuk tautan → iPhone menampilkan "Profil Diunduh" →
Pengaturan → Profil Diunduh → Pasang.

## Verifikasi cepat

```bash
python -c "import json;m=json.load(open('web/manifest.json'));print(m['start_url'],m['display'])"
python -c "import plistlib;p=plistlib.load(open('web/x.mobileconfig','rb'));print(p['PayloadContent'][0]['URL'])"
curl -sD - -o /dev/null http://host/ios/profil.mobileconfig | grep -i 'content-type\|content-disposition'
```

## Kalau user minta push notification

Perlu HTTPS (service worker hanya jalan di secure context). Langkah berikutnya:
pasang domain + sertifikat, baru daftarkan service worker. Jangan menjanjikan push
selama panel masih `http://`.
