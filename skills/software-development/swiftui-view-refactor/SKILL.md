---
name: swiftui-view-refactor
description: 'Use when refactoring SwiftUI views toward small subviews.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [swiftui, refactor, mv, observation, view, ios]
    triggers: [refactor SwiftUI, pecah body view, subview, "@Observable", view model]
    related_skills: [swiftui-expert-skill, swift-concurrency-expert, swiftui-liquid-glass]
---

# Swiftui view refactor

## When to use

- Membersihkan view SwiftUI besar atau memecah `body` yang panjang jadi subview kecil.
- Perlu dependency injection eksplisit, urutan properti yang konsisten, atau pemakaian Observation yang benar.
- View berisi logika bisnis/side effect yang harus dipindah ke service/model.
- Bukan untuk: memperbaiki diagnostik concurrency/actor (`swift-concurrency-expert`), menambah efek Liquid Glass (`swiftui-liquid-glass`), atau membangun fitur baru yang belum ada.

## Alur kerja

1. **Baca utuh** view + pemanggilnya; catat perilaku yang harus dipertahankan.
2. **Urutkan properti** sesuai aturan di bawah (Environment → `let` → `@State` → computed non-view → `init` → `body` → view helper → helper/async funcs). Ikuti konvensi lokal yang lebih kuat bila ada.
3. **Pindahkan aksi & side effect** keluar dari `body` ke method/service; `body` hanya orkestrasi tipis.
4. **Pecah body panjang** menjadi tipe subview khusus (`private struct`), bukan tumpukan computed `some View`.
5. **Stabilkan pohon view**: jangan ganti root branch lewat `if/else` di level atas; pindahkan kondisi ke section/modifier lokal.
6. **Cek Observation**: `@State` untuk root `@Observable` (iOS 17+), wrapper legacy hanya bila deployment target menuntut.
7. **Pertahankan perilaku**: jangan ubah layout/logika bisnis kecuali diminta.
8. **Build + jalankan**, bandingkan tampilan sebelum/sesudah.

## Aturan kerja

- When cleaning up a large SwiftUI view or splitting long `body` implementations.
- When you need smaller subviews, explicit dependency injection, or better Observation usage.
- Enforce this ordering unless the existing file has a stronger local convention you must preserve: Environment → `private`/`public` `let` → `@State` / stored properties → computed `var` (non-view) → `init` → `body` → computed view builders / other view helpers → helper / async functions.
- Views should be lightweight state expressions and orchestration points, not containers for business logic.
- Favor `@State`, `@Environment`, `@Query`, `.task`, `.task(id:)`, and `onChange` before reaching for a view model.
- Inject services and shared models via `@Environment`; keep domain logic in services/models, not in the view body.
- Do not introduce a view model just to mirror local view state or wrap environment dependencies.
- If a screen is getting large, split the UI into subviews before inventing a new view model layer.

## Perintah nyata

```swift
var body: some View {
    List {
        HeaderSection(title: title, subtitle: subtitle)
        FilterSection(
            filterOptions: filterOptions,
            selectedFilter: $selectedFilter
        )
        ResultsSection(items: filteredItems)
        FooterSection()
    }

private struct HeaderSection: View {
    let title: String
    let subtitle: String

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(.title2)
            Text(subtitle).font(.subheadline)
        }

private struct FilterSection: View {
    let filterOptions: [FilterOption]
    @Binding var selectedFilter: FilterOption

    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack {
                ForEach(filterOptions, id: \.self) { option in
                    Button { selectedFilter = option } label: {
                        FilterChip(option: option, isSelected: option == selectedFilter)
                    }
```

```swift
var body: some View {
    List {
        header
        filters
        results
        footer
    }

private var header: some View {
    VStack(alignment: .leading, spacing: 6) {
        Text(title).font(.title2)
        Text(subtitle).font(.subheadline)
    }
```

```swift
Button("Save", action: save)
    .disabled(isSaving)

.task(id: searchText) {
    await reload(for: searchText)
}

private func save() {
    Task { await saveAsync() }
}

private func reload(for searchText: String) async {
    guard !searchText.isEmpty else {
        results = []
        return
    }
    await searchService.search(searchText)
}
```

```bash
# verifikasi build & tes
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 16' build 2>&1 | tail -5
swift build 2>&1 | tail -5
git diff --stat -- '*.swift'
```

## Jebakan

- `body` atau computed view yang mengembalikan root branch berbeda via `if/else` → identitas view hilang, state ter-reset.
- `bootstrapIfNeeded` dan workaround setup tertunda lainnya: pindahkan ke `.task` atau `init`, jangan ditumpuk.
- Menambah view model hanya untuk membungkus state lokal/environment → indirection tanpa manfaat.
- Computed `some View` berlapis-lapis sulit di-diff dan bikin type-checker lambat; pakai tipe subview.
- Meneruskan observable secara opsional padahal UI tidak membutuhkannya; lewatkan eksplisit.
- Mengubah layout/logika saat "refactor" → di luar scope; perilaku harus identik.
- Menggunakan `ObservableObject`/`@Published` pada iOS 17+ padahal `@Observable` + `@State` cukup.

## Verifikasi

- Build bersih dan tes lulus; `git diff` hanya menyentuh struktur, bukan logika.
- Bandingkan tangkapan layar sebelum/sesudah (kondisi sama) — layout harus identik kecuali diminta.
- Uji satu view dengan state kosong dan satu dengan data penuh; keduanya harus render tanpa crash.
- Klaim selesai hanya setelah keluaran build/test dan diff diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://developer.apple.com/documentation/swiftui
- https://developer.apple.com/documentation/observation
- https://developer.apple.com/documentation/swiftui/managing-model-data-in-your-app
- https://developer.apple.com/documentation/swiftui/state

## Rujukan

- references/asli.md
- references/mv-patterns.md
