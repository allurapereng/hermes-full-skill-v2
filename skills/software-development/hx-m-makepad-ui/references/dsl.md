# Sintaks DSL

DSL hidup di dalam makro Rust `live_design!`. Semua yang di sini adalah bentuk deklarasi, bukan
Rust biasa.

| Sintaks | Arti | Contoh |
|---|---|---|
| `{ … }` | objek anonim | `{ width: 100.0 }` |
| `Nama = { … }` | prototype bernama | `MyStyle = { color: #FFF }` |
| `<Nama> { … }` | warisi prototype | `<MyStyle> { size: 10.0 }` |
| `{{TipeRust}}` | tautkan ke struct Rust | `App = {{App}} { … }` |
| `nama = <Widget>` | anak bernama | `btn = <Button> { }` |
| `dep("crate://…")` | dependensi resource | `dep("crate://self/img.png")` |

## Tipe properti

| Tipe | Contoh |
|---|---|
| Angka | `width: 100.0` |
| Warna RGBA | `color: #FF0000FF` |
| String | `text: "Halo"` |
| Enum | `flow: Down` |
| Ukuran | `width: Fit` (`Fit`/`Fill`/angka) |
| Objek | `padding: { top: 10.0 }` |
| Array | `labels: ["A","B"]` |

Ukuran: `Fit` = sebesar isi, `Fill` = penuhi induk, angka = piksel. `Fit` pada kontainer berisi
teks adalah default yang aman; `Fill` hanya untuk akar/panel yang memang mengisi.

## Bentuk yang benar

```rust
View {
    width: Fill
    height: Fit
    flow: Down
    padding: 16.0
    spacing: 8.0
    show_bg: true
    draw_bg: { color: #1A1A1A }

    title := Label { text: "Judul" draw_text.color: #FFFFFF }
    <Button> { text: "Simpan" }
}
```

Properti anak boleh ditulis datar (`draw_text.color: …`) atau bersarang
(`draw_text: { color: … }`). Pilih satu gaya per berkas.

`dep()` hanya untuk resource yang benar-benar dibundel; path salah = build gagal.

## Rust yang menautkan

```rust
#[derive(Live, LiveHook, Widget)]
pub struct MyWidget {
    #[deref] view: View,
    #[live] width: f64,
}
```

`*= {{MyWidget}}` mengikat DSL ke struct; properti `#[live]` harus ada di struct.
