---
name: swift-concurrency-expert
description: 'Use when fixing Swift concurrency diagnostics and actors.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [swift, concurrency, actors, sendable, swiftui, mainactor]
    triggers: [swift concurrency error, data race, actor isolation, "@MainActor", Sendable]
    related_skills: [swiftui-view-refactor, swiftui-expert-skill, swiftui-liquid-glass]
---

# Swift concurrency expert

## When to use

- Pengguna minta review pemakaian Swift concurrency atau memperbaiki diagnostik compiler (data race, "does not conform to Sendable", "call to main actor-isolated...").
- Perlu panduan actor isolation, `Sendable`, `@MainActor`, atau migrasi async pada target Swift 5/6.
- Kode UI-bound memunculkan error setelah menaikkan strict concurrency checking.
- Bukan untuk: refactor struktur view SwiftUI (itu `swiftui-view-refactor`), mengubah tampilan Liquid Glass, atau masalah build non-concurrency (linker, dependency).

## Alur kerja

1. **Triage**: tangkap diagnostik compiler persis + simbol yang disebut (file:line).
2. **Konteks isolasi**: apakah tipe/fungsi `@MainActor`, `actor`, `nonisolated`? Apakah default actor isolation mode aktif (Swift 6.2 approachable)?
3. **Tentukan tujuan**: UI-bound atau pekerjaan berat yang harus off-main.
4. **Fix terkecil yang aman**: lihat peta keputusan di bawah; jangan mengubah perilaku.
5. **Rebuild**: pastikan diagnostik concurrency hilang tanpa warning baru.
6. **Tes**: jalankan test suite; perubahan concurrency bisa memunculkan bug runtime walau build bersih.
7. Bila fix memunculkan warning baru → kembali ke langkah 1 per warning, iterasi.

## Peta keputusan

- **UI-bound types**: anotasi tipe atau member dengan `@MainActor`.
- **Protocol conformance pada tipe main actor**: isolasi conformancenya (`extension Foo: @MainActor SomeProtocol`).
- **Global/static state**: lindungi dengan `@MainActor` atau pindahkan ke `actor`.
- **Background work**: pindahkan ke fungsi async `@concurrent` pada tipe `nonisolated`, atau pakai `actor` untuk state mutable.

## Perintah nyata

```bash
# bangun & tangkap diagnostik lengkap
swift build 2>&1 | tee build.log | grep -E "error:|warning:" | head -40
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 16' build 2>&1 | tee xcode.log | grep -i "concurrent\|sendable\|isolat" | head -40

# jalankan tes
swift test
xcodebuild test -scheme App -destination 'platform=iOS Simulator,name=iPhone 16'
```

```swift
// Before: mutable model lacks actor isolation; an actual diagnostic depends
// on how it crosses isolation boundaries and the target settings
class ViewModel: ObservableObject {
    @Published var title: String = ""
    func load() { title = "Loaded" }
}

// After: annotate the whole type so all stored state and methods are
// automatically isolated to the main actor
@MainActor
class ViewModel: ObservableObject {
    @Published var title: String = ""
    func load() { title = "Loaded" }
}
```

```swift
// Before: compiler error — SomeProtocol method is nonisolated but the
// conforming type is @MainActor
@MainActor
class Foo: SomeProtocol {
    func protocolMethod() { /* accesses main-actor state */ }
}

// After: scope the conformance to @MainActor so the requirement is
// satisfied inside the correct isolation context
extension Foo: @MainActor SomeProtocol {
    func protocolMethod() { /* safely accesses main-actor state */ }
}
```

```swift
// Before: expensive computation blocks the main actor
@MainActor
func processData(_ input: [Int]) -> [Int] {
    input.map { heavyTransform($0) }   // runs on main thread
}

// After: hop off the main actor for the heavy work, then return the result
// The caller awaits the result and stays on its own actor
// Prefer structured offloading with the @concurrent example below. A detached
// task is unstructured: it does not inherit actor isolation/task locals and parent
// cancellation is not automatically forwarded; retain/cancel its handle explicitly.

// Or, using a @concurrent async function (Swift 6.2+):
@concurrent
func processData(_ input: [Int]) async -> [Int] {
    input.map { heavyTransform($0) }
}
```

## Jebakan

- **Sendable errors**: prefer immutable/value types; tambah conformance `Sendable` hanya bila benar; hindari `@unchecked Sendable` kecuali bisa membuktikan thread safety.
- `Task.detached` tidak mewarisi isolasi/task-local dan tidak meneruskan pembatalan induk; pakai `@concurrent` atau `Task {}` bila tidak perlu melepas.
- Menaikkan seluruh tipe ke `@MainActor` lalu memindahkan pekerjaan berat ke `Task.detached` hanya memindahkan masalah; pakai `@concurrent` nonisolated.
- `nonisolated(unsafe)` mematikan pemeriksaan — jangan dipakai untuk "menghilangkan error".
- Mode approachable (main-actor-by-default) mengubah arti fungsi async: async tetap di actor pemanggil, tidak hop ke global executor. Periksa build setting dulu.
- Data-race freedom bukan bukti bebas race logika, cancellation, atau masalah performa.
- Warning `@preconcurrency import` menutupi kebutuhan `Sendable`; catat sebagai utang, jangan disamarkan.

## Verifikasi

- `swift build` / `xcodebuild build` 0 error dan tidak ada warning concurrency baru; simpan log sebelum/sesudah.
- `swift test` lulus; bila ada test async baru, jalankan 2× untuk memastikan tidak flaky.
- Uji satu kasus sah dan satu kasus salah (mis. tetap memberi `@unchecked Sendable` palsu) → keduanya harus berstatus berbeda.
- Klaim selesai hanya setelah keluaran build/test diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://developer.apple.com/documentation/swift/concurrency
- https://github.com/swiftlang/swift-evolution/blob/main/proposals/0461-async-function-isolation.md
- https://github.com/swiftlang/swift-evolution/blob/main/proposals/0470-isolated-conformances.md
- https://fuckingapproachableswiftconcurrency.com/en/

## Rujukan

- references/swift-6-2-concurrency.md
- references/approachable-concurrency.md
- references/swiftui-concurrency-tour-wwdc.md
- references/asli.md
