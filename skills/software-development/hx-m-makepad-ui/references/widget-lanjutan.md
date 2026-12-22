# Widget lanjutan & pola aplikasi

## PortalList (daftar besar)

Hanya merender item yang terlihat. Pakai untuk 100+ baris; `FlatList` hanya untuk daftar kecil
(semua item dirender).

```rust
<PortalList> {
    width: Fill
    height: Fill
    <ItemRow> { }
}
```

Dari Rust: `list.set_item_range(cx, 0, n)`, lalu isi `ItemRow` per id di `draw_walk`. Kunci
seleksi pada id rekaman stabil; seleksi hilang bila kunci memakai index dan baris digulir keluar.

## Dock & Splitter

`Dock`, `DockTabs`, `DockTab`, `DockSplitter` untuk panel bertab/tersusun. `Splitter` butuh dua anak
`a`/`b` dan `axis: Horizontal|Vertical`. Simpan ukuran panel di state agar tidak reset.

## Dialog & notifikasi

`Modal` dibuka/tutup dari Rust (`.open(cx)`/`.close(cx)`), `Tooltip` saat hover,
`PopupNotification` berdurasi, `PopupMenu` untuk menu klik kanan. Jebakan aksesibilitas: kembalikan
fokus ke pemicu saat modal ditutup, dan jebak fokus di dalamnya.

## Navigasi

`StackNavigation` (push/pop halaman), `PageFlip` (`active_page`), `SlidePanel`,
`ExpandablePanel`/`FoldHeader`. Satu sumber kebenaran untuk halaman aktif; jangan menyimpan dua.

## Kartu & form

```rust
RoundedView {
    width: Fill
    height: Fit
    padding: 16.0
    new_batch: true
    flow: Down
    spacing: 8.0
    draw_bg: { color: #2A2A3D border_radius: 8.0 }
    title := Label { text: "Judul" draw_text.color: #FFF }
    body := Label { text: "Isi" draw_text.color: #AAA }
}
```

## Widget sendiri

Turunkan dari `View`, daftarkan `live_design!`, dan pakai `#[derive(Live, LiveHook, Widget)]`
dengan `#[deref] view: View`. Jangan menyalin widget bawaan lalu menambal; turunkan.

## Media & peta

`Video`, `RotatedImage`, `MultiImage` untuk media. `MapView` **wajib** tinggi tetap dan dibungkus
`View` ber-`new_batch`; `Fill` membuatnya runtuh. Ubin peta = resource jaringan tak tepercaya.

## Teks kaya

`Markdown`/`Html` menerima `body`; `TextFlow` untuk aliran teks. Batasi skema/host dan ukuran
dekode untuk konten eksternal.
