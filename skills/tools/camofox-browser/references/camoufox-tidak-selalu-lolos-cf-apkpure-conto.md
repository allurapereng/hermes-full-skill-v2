## Camoufox TIDAK selalu lolos CF (apkpure contohnya) -> pakai endpoint download langsung
- Camoufox lolos `www.staging.luno.com` (managed challenge biasa) tapi **mentok** di apkpure.com
  (challenge-nya persisten >30s, interstitial tidak selesai) — jangan buang waktu nunggu.
- Untuk APK: lewati halaman CF. APKPure punya endpoint unduh langsung yang TIDAK CF-challenged:
  ```bash
  curl -sL -A 'Mozilla/5.0 (Linux; Android 13)' -o app.xapk \
    'https://d.apkpure.net/b/APK/<package.name>?version=latest'   # 200 + .xapk (zip: base + config splits)
  #  d.apkpure.com (bukan .net) -> 403 challenge; m.apkpure.com -> 403. Pakai d.apkpure.net.
  ```
  XAPK = zip berisi `*.apk` (base) + `config.*.apk` + `manifest.json`; `unzip` base apk lalu grep dex.
- Tanpa jadx/apktool: `strings -a classes*.dex | grep -aoE '/api/[0-9a-zA-Z_/.-]+'` cukup untuk
  memanen peta endpoint API mobile (base URL ada di dex, cth `https://mobileapi.staging.luno.com/api/`).

