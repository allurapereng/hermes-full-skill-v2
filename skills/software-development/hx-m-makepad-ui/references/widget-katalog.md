# Katalog widget

Nama untuk dipilih, bukan janji API: properti bisa berbeda antar revisi. Cek `widgets/src/` di
revisi proyek sebelum memakai yang belum pernah dipakai di sana.

## Kontainer

`View` (transparan), `SolidView`, `RoundedView`, `RoundedAllView` (radius per sudut, vec4),
`RectView`, `CircleView`, `GradientXView`, `GradientYView`, `RoundedShadowView`, `CachedView`,
`ScrollXView`, `ScrollYView`, `ScrollXYView`, `AdaptiveView`, `SlidePanel`.

## Teks

`Label`, `H1`–`H4`, `P`, `TextInput`, `Markdown`, `Html`, `TextFlow`, `LinkLabel`.

## Tombol & pilihan

`Button`, `ButtonFlat`, `ButtonFlatter`, `ButtonIcon`, `ButtonFlatIcon`, `ButtonGradientX`,
`ButtonGradientY`; `CheckBox`, `Toggle`, `RadioButton`, `DropDown`, `Slider`, `ColorPicker`.

## Tata letak

`Hr`, `Vr`, `Filler`, `Splitter`, `FoldHeader`, `FoldButton`.

## Daftar

`PortalList` (virtual, 100+ item), `FlatList` (kecil), `ScrollBars`.

## Navigasi & overlay

`Modal`, `Tooltip`, `PopupMenu`, `PopupNotification`, `Dock`, `DockTabs`, `DockTab`,
`DockSplitter`, `StackNavigation`, `PageFlip`, `TabBar`, `Tab`, `ExpandablePanel`.

## Media & utilitas

`Image`, `Svg`, `Icon`, `Vector`, `Video`, `RotatedImage`, `ImageBlend`, `MultiImage`,
`LoadingSpinner`, `MapView`, `DesktopButton`, `WebView`, `KeyboardView`, `ScrollShadow`.

`ImageFit`: `Stretch`, `Contain`, `Cover`, `Fill`, `Horizontal`, `Vertical`, `Smallest`, `Biggest`,
`Size`. Gambar pengguna → `Contain`/`Cover`, bukan `Stretch`.

## Properti kunci per kategori

| Widget | Properti |
|---|---|
| `View` | `flow`, `align`, `spacing`, `padding`, `show_bg`, `draw_bg` |
| `Label` | `text`, `draw_text.color`, `draw_text.text_style` |
| `TextInput` | `text`, `empty_text`, `is_password`, `is_read_only`, `is_numeric_only` |
| `Slider` | `min`, `max`, `step`, `default`, `precision` |
| `Image` | `source` (atau `src` di 2.0), `fit` |
| `MapView` | `center_lat`, `center_lon`, `zoom`, tinggi tetap |

## Aturan pilih

1. Butuh latar berwarna? `SolidView`/`RoundedView`, bukan `View` + shader manual.
2. Butuh radius? `RoundedView`; radius per sudut hanya bila perlu.
3. Butuh gulir? `ScrollYView` — jangan menumpuk `View` dengan offset.
4. Daftar panjang? `PortalList`. Kecil? `FlatList`.
5. Butuh warna tema? `theme.color_*`, bukan hex lepas.
