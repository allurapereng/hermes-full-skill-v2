---
name: expo-ui
description: 'Use when building native SwiftUI or Compose UI in Expo.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [expo, react-native, swiftui, jetpack-compose, ui]
triggers:
  - perlu komponen native iOS/Android di aplikasi Expo
  - memilih antara tier universal, SwiftUI, atau Jetpack Compose
  - migrasi dari library UI komunitas ke @expo/ui
dependencies:
  - expo SDK dengan paket @expo/ui
  - react-native
metadata:
  hermes:
    category: software-development
    tags: [expo, react-native, swiftui, jetpack-compose]
---

# Expo UI — SwiftUI & Jetpack Compose dari React

`@expo/ui` mengekspos komponen native: SwiftUI di iOS, Jetpack Compose di
Android. Tiga tier: **Universal** (satu kode untuk Android/iOS/web), **SwiftUI**,
dan **Jetpack Compose**. Mulai dari Universal; turun ke tier platform hanya bila
butuh prop/event spesifik platform.

## When to use

- Butuh input/komponen native (button, picker, list, bottom sheet) di aplikasi Expo.
- Harus memilih tier: universal vs SwiftUI vs Jetpack Compose.
- Mengganti library UI komunitas dengan komponen yang setara API-nya.

**Bukan untuk:** aplikasi web murni tanpa Expo, styling dengan CSS/Tailwind,
atau komponen yang tidak disediakan `@expo/ui` (pakai react-native biasa).

## Langkah kerja

1. Pasang sesuai versi SDK proyek (jangan menebak versi):

```bash
npx expo install @expo/ui
```

2. Tentukan tier:
   - Universal → `import { Host, Button, Switch } from "@expo/ui/universal"` (SDK 56+;
     verifikasi di docs versi proyek).
   - iOS → `@expo/ui/swift-ui`, Android → `@expo/ui/jetpack-compose`.
3. Bungkus konten native dengan `Host` (wajib untuk komponen platform):

```tsx
import { Host, Button } from "@expo/ui/swift-ui";

export default function Screen() {
  return (
    <Host style={{ flex: 1 }}>
      <Button label="Simpan" onPress={() => save()} />
    </Host>
  );
}
```

4. Modifier ikut prefiks tier: `@expo/ui/swift-ui/modifiers` atau
   `@expo/ui/jetpack-compose/modifiers`; jangan mencampur modifier lintas tier.
5. Cek komponen yang tersedia sebelum menulis kode:

```bash
node "<skill-directory>/scripts/list-components.js"
```

6. Verifikasi di perangkat/simulator kedua platform. Kode yang hanya diuji di
   satu platform belum selesai.

## Edge case

- `Host` hilang → error runtime atau konten tidak tampil.
- `LazyColumn`/list Compose punya batasan lazy rendering (lihat referensi
  jetpack-compose.md); jangan asumsikan perilaku FlatList RN.
- Tier Universal tidak mencakup semua prop platform; kalau butuh prop khusus,
  turun ke tier platform.
- Komponen butuh `expo` module yang di-autolink; rebuild dev client setelah
  menambah paket native, reload biasa tidak cukup.
- Expo Go: sebagian komponen butuh development build.

## Guardrail

- Jangan menulis API dari ingatan; cek docs versi SDK proyek (`docs.expo.dev`
  bisa dibaca sebagai Markdown dengan menambah `.md` pada URL).
- Jangan menambah `@expo/ui` pada proyek yang belum memakai Expo SDK yang cocok.
- Jangan mengklaim "jalan di iOS dan Android" tanpa uji keduanya.

## Kriteria selesai

- `npx expo install @expo/ui` sukses dan build dev client berhasil.
- Layar tampil di kedua platform dengan `Host` dan tier yang benar.
- Tidak ada import lintas-tier atau modifier campur.

## Sumber

- https://docs.expo.dev/versions/latest/sdk/ui/universal
- https://github.com/expo/expo/blob/main/packages/expo-ui/README.md
- https://docs.expo.dev/versions/latest/sdk/ui/jetpack-compose/lazycolumn
