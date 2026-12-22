---
name: swiftui-liquid-glass
description: "Use when adding Liquid Glass to SwiftUI views."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [swiftui, ios, liquid-glass, glassEffect, design, apple]
triggers: ["adopt Liquid Glass in a SwiftUI view", "review glassEffect usage", "GlassEffectContainer grouping", "iOS 26 availability fallback", "glass button style"]
metadata:
  hermes:
    category: software-development
---

# SwiftUI Liquid Glass

Liquid Glass (iOS/iPadOS/macOS 26) adalah material dinamis: memburamkan konten di belakang,
memantulkan warna, dan bereaksi terhadap sentuhan/pointer. API native: `.glassEffect(...)`,
`GlassEffectContainer`, `.glassEffectID`, `.buttonStyle(.glass/.glassProminent)`.

## When to use

- User ingin mengadopsi atau mereview Liquid Glass di UI SwiftUI.
- Butuh pemakaian API yang benar: urutan modifier, bentuk, container, fallback ketersediaan.
- Mencari di mana efek kaca pantas dipakai dan di mana tidak.
- Bukan untuk: UI yang harus jalan di iOS < 26 tanpa fallback (desain ulang dulu), efek blur kustom
  di web/UIKit murni, atau memilih material gelap/terang di AppKit.

## Alur kerja

1. Tentukan mode: **review** fitur yang ada, **improve** fitur dengan Liquid Glass, atau
   **implement** fitur baru.
2. Tentukan target: surface, chip, tombol, kartu. Jangan mengenakan kaca pada teks isi utama.
3. Rancang bentuk & pengelompokan: shape konsisten, prominence (`.regular`/`.clear`?), ada interaksi?
4. Bila beberapa elemen kaca berdekatan, bungkus `GlassEffectContainer(spacing:)`.
5. Tambahkan modifier kaca **setelah** modifier layout/appearance.
6. Untuk morphing: `.glassEffectID(_:in:)` dengan `@Namespace`, hanya saat hierarchy berubah.
7. Tambahkan fallback `#available(iOS 26, *)` → material/background biasa.
8. Build & uji di simulator iOS 26; cek mode gelap, Reduce Transparency, dan Dynamic Type.

## Perintah nyata

```sh
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 17 Pro' build
xcrun simctl list devices available | grep -i iphone
xcrun simctl ui booted increase_contrast enabled      # uji aksesibilitas
swiftc -typecheck -target arm64-apple-ios26.0-simulator View.swift   # cek cepat (butuh SDK)
```

```swift
if #available(iOS 26, *) {
    Text("Hello")
        .padding()
        .glassEffect(.regular.interactive(), in: .rect(cornerRadius: 16))
} else {
    Text("Hello")
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
}
```

```swift
GlassEffectContainer(spacing: 24) {
    HStack(spacing: 24) {
        Image(systemName: "scribble.variable")
            .frame(width: 72, height: 72)
            .font(.system(size: 32))
            .glassEffect()
        Image(systemName: "eraser.fill")
            .frame(width: 72, height: 72)
            .font(.system(size: 32))
            .glassEffect()
    }
}
```

```swift
Button("Confirm") { }
    .buttonStyle(.glassProminent)
```

## Jebakan

- `.glassEffect` sebelum `.frame`/`.padding` → kaca mengikat ukuran salah; taruh setelah layout.
- Tanpa `#available`, build gagal di deployment target lama.
- Banyak elemen kaca terpisah tanpa `GlassEffectContainer` → render tidak konsisten dan mahal.
- `.interactive()` pada elemen non-tappable membingungkan; hanya untuk yang merespons sentuhan.
- Bentuk berbeda-beda dalam satu grup merusak kohesi visual.
- `.glassEffectID` butuh `@Namespace` yang sama; ID tanpa animasi tidak berefek.
- Kaca di atas konten padat/teks kecil menurunkan kontras — cek Reduce Transparency.

## Verifikasi

- Build sukses untuk simulator iOS 26 dan (bila didukung) target lama lewat fallback.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Screenshot di light/dark + Reduce Transparency menunjukkan teks terbaca.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/liquid-glass.md

## Sumber

- [Apple — Applying Liquid Glass to custom views](https://developer.apple.com/documentation/SwiftUI/Applying-Liquid-Glass-to-custom-views)
- [Apple — glassEffect(_:in:)](https://developer.apple.com/documentation/swiftui/view/glasseffect(_:in:))
- [Apple — GlassEffectContainer](https://developer.apple.com/documentation/swiftui/glasseffectcontainer)
