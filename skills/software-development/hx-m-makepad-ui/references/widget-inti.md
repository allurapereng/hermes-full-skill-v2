# Widget inti

`View` adalah dasar semua kontainer visual. Properti yang dipakai berulang: `width`, `height`,
`flow` (`Down`/`Right`), `padding`, `spacing`, `align`, `show_bg`, `draw_bg`, `draw_text`.

```rust
<View> {
    width: Fill
    height: Fit
    flow: Down
    padding: 16.0
    draw_bg: { color: #1A1A1A }

    <Label> { text: "Isi" draw_text.color: #FFF }
}
```

## Label

```rust
<Label> {
    width: Fit
    height: Fit
    text: "Halo dunia"
    draw_text: {
        color: #FFFFFF
        text_style: { font_size: 16.0 line_spacing: 1.4 }
    }
}
```

Default warna teks putih. Di latar terang wajib set `draw_text.color`. `Label` tidak punya
`animator`; bungkus dengan `View { animator: … }`. Untuk teks kaya pakai `Markdown`/`Html` dengan
`body`.

## Button

```rust
<Button> {
    text: "Klik"
    draw_bg: { color: #06C color_hover: #08F border_radius: 4.0 }
    draw_text: { color: #FFF text_style: { font_size: 14.0 } }
}
```

Varian: `ButtonFlat`, `ButtonFlatter`. Selalu set `color_hover` dan `color_down` agar ada umpan balik.

## TextInput

```rust
name_input := TextInput {
    width: Fill
    height: 36.0
    empty_text: "Nama"
    is_numeric_only: false
}
```

Masking/password dan numerik hanya kontrol tampilan — validasi tetap di kode. Jangan mencatat isi
input ke log.

## Gambar & ikon

`Image { src: dep("crate://self/a.png") fit: Smallest }`, `Icon { draw_icon.svg: dep(…) }`,
`Svg { draw_svg.svg: … }`. `fit`: `Stretch`/`Horizontal`/`Vertical`/`Smallest`/`Biggest`/`Size`.

## Aturan

- Set `width` dan `height` di setiap widget; tanpa itu layout tak terdefinisi.
- `show_bg: true` sebelum `draw_bg` bila ingin latar.
- `dep("crate://self/…")` untuk resource milik crate.
- Label di dalam kontainer berwarna → `new_batch: true` pada kontainer.
