## 2. Toolchain headless (editor + template + SDK)

```bash
# editor + export template (nama aset memuat versi, jangan dikarang)
curl -sSL -o godot_editor.zip "https://github.com/godotengine/godot/releases/download/<VER>/Godot_v<VER>_linux.x86_64.zip"
curl -sSL -o templates.tpz    "https://github.com/godotengine/godot/releases/download/<VER>/Godot_v<VER>_export_templates.tpz"
unzip -q godot_editor.zip -d /root/godot-bin
unzip -q templates.tpz -d /tmp/tpl && mkdir -p ~/.local/share/godot/export_templates/<VER> && cp -r /tmp/tpl/templates/* ~/.local/share/godot/export_templates/<VER>/

# Android SDK command-line tools (layout WAJIB cmdline-tools/latest/bin)
curl -sSL -o cmdline.zip https://dl.google.com/android/repository/commandlinetools-linux-<BUILD>_latest.zip
unzip -q cmdline.zip -d /root/android-sdk && mv /root/android-sdk/cmdline-tools /root/android-sdk/latest
cd /root/android-sdk/latest/bin && yes | ./sdkmanager --sdk_root=/root/android-sdk --licenses
./sdkmanager --sdk_root=/root/android-sdk "platform-tools" "build-tools;34.0.0" "platforms;android-34"
```

Arahkan editor ke alatnya lewat berkas setelan — **namanya ber-versi**, jangan
menebak: `~/.config/godot/editor_settings-<MAJOR>.<MINOR>.tres` (Godot 4.7 →
`editor_settings-4.7.tres`). Ubah dua kunci:
`export/android/android_sdk_path` dan `export/android/java_sdk_path` (JDK 17).

