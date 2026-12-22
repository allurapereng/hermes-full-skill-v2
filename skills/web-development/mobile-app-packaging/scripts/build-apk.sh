#!/usr/bin/env bash
# Build APK WebView tanpa Gradle.
# Pakai: salin ke AKAR proyek APK (yang berisi AndroidManifest.xml, src/, res/),
#       siapkan keystore anaz.jks sekali, lalu: ./build-apk.sh
set -euo pipefail
export ANDROID_HOME=${ANDROID_HOME:-$HOME/android-sdk}
BT="$ANDROID_HOME/build-tools/34.0.0"
JAR="$ANDROID_HOME/platforms/android-34/android.jar"
cd "$(dirname "$0")"

rm -rf obj res.zip app-unsigned.apk app-dex.apk app-aligned.apk

# 1) aset (ikon/QR) — lewati bila tidak ada skripnya
[ -f buat_aset.py ] && /root/solscan/.venv/bin/python buat_aset.py >/dev/null || true

# 2) resource + manifest -> APK dasar
"$BT/aapt2" compile --dir res -o res.zip
"$BT/aapt2" link -o app-unsigned.apk -I "$JAR" --manifest AndroidManifest.xml \
    --min-sdk-version 23 --target-sdk-version 34 -R res.zip

# 3) java -> dex
javac -source 8 -target 8 -bootclasspath "$JAR" -classpath "$JAR" \
      -d obj $(find src -name '*.java') 2>/dev/null
"$BT/d8" --lib "$JAR" --min-api 23 --output . $(find obj -name '*.class')

# 4) dex -> apk, rapikan, tanda tangani (zipalign SEBELUM apksigner)
cp app-unsigned.apk app-dex.apk
python3 - <<'PY'
import zipfile
z = zipfile.ZipFile('app-dex.apk', 'a', zipfile.ZIP_DEFLATED)
z.write('classes.dex', 'classes.dex'); z.close()
PY
"$BT/zipalign" -f 4 app-dex.apk app-aligned.apk
"$BT/apksigner" sign --ks anaz.jks --ks-pass pass:"${KS_PASS:-anazmedia2026}" \
    --key-pass pass:"${KS_PASS:-anazmedia2026}" --out app.apk app-aligned.apk
"$BT/apksigner" verify app.apk
ls -la app.apk
