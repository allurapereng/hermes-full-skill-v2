# Shader & Sdf2d

Shader ditulis di blok `draw_*` (`draw_bg`, `draw_text`, `draw_icon`) dengan sintaks mirip Rust,
dikompilasi ke GPU. Hanya dirender bila `show_bg: true` (untuk `draw_bg`). Seragam (uniform) wajib
dideklarasikan sebelum fungsi.

```rust
<View> {
    show_bg: true
    draw_bg: {
        color: #333333
        border_color: #666666
        border_radius: 8.0
        border_size: 1.0

        fn pixel(self) -> vec4 {
            let sdf = Sdf2d::viewport(self.pos * self.rect_size);
            sdf.box(1.0, 1.0, self.rect_size.x - 2.0, self.rect_size.y - 2.0, self.border_radius);
            sdf.fill_keep(self.color);
            sdf.stroke(self.border_color, self.border_size);
            return sdf.result;
        }
    }
}
```

`fn pixel()` mengembalikan `vec4` RGBA. `fn vertex()` opsional. Variabel bawaan: `self.pos`
(0–1), `self.rect_size` (piksel), `self.rect_pos`.

## Sdf2d

| Kategori | Fungsi |
|---|---|
| Bentuk | `circle`, `rect`, `box`, `hexagon` |
| Path | `move_to`, `line_to`, `close_path` |
| Isi/garis | `fill`, `fill_keep`, `stroke`, `stroke_keep` |
| Boolean | `union`, `intersect`, `subtract` |
| Transform | `translate`, `rotate`, `scale` |
| Efek | `glow`, `glow_keep`, `gloop` |

Fungsi bawaan GLSL ES 1.0: `abs`, `sign`, `floor`, `fract`, `min`, `max`, `clamp`, `mix`, `step`,
`smoothstep`, `length`, `distance`, `dot`, `normalize`, `pow`, `exp`, `sqrt`, `sin`, `cos`.

## Pola

- Lingkaran: `sdf.circle(cx, cy, r); sdf.fill(self.color); return sdf.result;`
- Gradien: `let t = self.pos.x; return mix(self.color, self.color_2, t);`
- Tepi tajam: `step(0.5, sdf.dist)`, bukan `if`.
- Bayangan/glow: `sdf.glow(color, radius)` sebelum `fill_keep`.

## Jebakan

- Lupa `show_bg: true` → shader tidak tampil (bukan galat).
- Mengembalikan nilai selain `vec4` → galat compile.
- Koordinat piksel vs ternormalisasi tertukar: `viewport` mengambil ruang piksel, jadi kalikan
  `self.pos` dengan `self.rect_size`.
- `if` bercabang berat di fragment shader memperlambat perangkat lemah; pakai `mix`/`step`.
- Uniform baru tanpa nilai default di DSL = compile gagal saat dipakai.

## Verifikasi

Ubah satu properti, simpan, dan lihat render (live reload bila app berjalan). Tanpa app: `cargo build`
membuktikan sintaks/tipe, bukan hasil visual — katakan begitu.
