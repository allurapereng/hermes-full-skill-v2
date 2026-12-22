---
name: hx-m-makepad-ui
description: 'Use when bangun UI Makepad: DSL, widget, shader.'
vendor: skillforge
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
  hermes_meta:
    kind: router
supersedes: [makepad-dsl, makepad-platform, makepad-shaders, makepad-widgets, makepad-2-0-widgets]
---

# Makepad UI — DSL, katalog widget, shader, platform

## When to use

- Menulis atau membetulkan UI Makepad (`live_design!`), memilih widget, menata layout, atau
  membuat shader `draw_bg`/`draw_text`.
- Butuh katalog widget 2.0, aturan constraint, SDF, `PortalList`/`Dock`, atau perilaku per
  platform.
- Mengalami galat compile DSL, widget tak terlihat, layout runtuh, atau `MapView` kosong.
- Bukan untuk: aplikasi non-Makepad, Rust umum di luar UI, atau eframe/egui/Tauri.

Tiga lapis: **DSL** (bentuk deklarasi), **widget + layout** (apa yang dipakai), **shader**
(tampilan). Salah lapis = galat compile atau widget tak terlihat, jadi pastikan revisi crate
dulu: catatan ini dari dev branch, bukan kontrak stabil.

## Pin revisi dulu

```sh
cargo info makepad-widgets | sed -n '1,6p'   # versi terpasang/registry
grep -n 'makepad' Cargo.toml                 # revisi yang dipakai proyek
```

Catat versi/revisi di kepala jawaban. `cargo search makepad-widgets` saat verifikasi memberi
`1.0.0`; proyek yang dipin ke git dev bisa berbeda API. Jangan menyebut API yang belum dilihat
di revisi proyek.

## Alur kerja

1. Baca `Cargo.toml` + modul UI yang ada; tiru gaya deklarasi proyek, jangan bawa gaya asing.
2. Rancang pohon widget dari `View`/`RoundedView` dengan `height: Fit`, lalu isi anak.
3. Beri nama anak yang perlu diakses (`title := Label{…}`), sisanya statis.
4. Tampilan khusus → shader di `draw_bg` dengan `Sdf2d::viewport`; jangan menyusun bentuk dari
   tumpukan View.
5. `cargo build` (atau `cargo run`) sebagai bukti wajib; galat DSL muncul di sini.
6. Bila ada `~/.makepad` atau app berjalan, cek hasil nyata; kalau tidak ada, katakan bukti
   terbatas pada compile.

## Peta referensi

| Kebutuhan | Berkas |
|---|---|
| Sintaks DSL, tipe properti, komentar | `references/dsl.md` |
| Warisan/prototype, eager copy, override bertingkat | `references/warisan.md` |
| Widget inti: View, Label, Button, TextInput | `references/widget-inti.md` |
| PortalList, Dock, dialog, Splitter, custom widget | `references/widget-lanjutan.md` |
| Katalog widget 2.0 + properti | `references/widget-katalog.md` |
| Shader, Sdf2d, gradien, glow | `references/shader-sdf.md` |
| OsType, backend, `cfg`, entry point | `references/platform.md` |
| Constraint rusak, teks tak terlihat, MapView | `references/jebakan-layout.md` |

## Perintah nyata

```sh
# cek versi & apakah crate ada di registry
cargo search makepad-widgets
cargo info makepad-widgets

# build dan jalankan target desktop
cargo build
cargo run

# cari deklarasi widget yang dipakai di proyek
grep -rn "live_design!" src/ | head
grep -rn "draw_bg" src/ | head
```

Contoh minimum DSL yang bisa dipakai sebagai titik awal:

```rust
live_design! {
    import makepad_widgets::base::*;
    import makepad_widgets::theme_desktop_dark::*;

    App = {{App}} {
        ui: <Root>{
            main_view = <View>{
                height: Fit,
                padding: 12,
                <Label>{
                    text: "Hello Makepad"
                    draw_text: { color: #222 }
                }
            }
        }
    }
}
```

## Jebakan

- `Label` default putih; di latar terang tanpa `draw_text.color` teks lenyap.
- View berwarna + anak teks tanpa `new_batch: true` → teks di belakang latar.
- `MapView` wajib tinggi tetap; `Fill` membuatnya runtuh.
- `Label` tidak mendukung `animator` (diabaikan diam-diam) — bungkus dengan `View`.
- `Filler` hanya di antara saudara `Fit`, bukan `Fill`.
- `draw_*` hanya aktif dengan `show_bg: true`; tanpa itu shader tidak dirender.
- Id/`:=` yang tidak dipakai menambah noise; jangan menamai semua anak.
- Revisi `makepad-widgets` di git/dev bisa punya properti yang belum ada di registry; jangan
  mencampur contoh dari commit berbeda.
- `cargo build` hijau belum membuktikan tampilan; tanpa app berjalan, sebut bukti hanya compile.

## Verifikasi

- `cargo build` hijau, lalu `cargo run` bila target desktop tersedia.
- Kasus salah: hapus `height: Fit` pada kontainer berisi teks → teks harus hilang/runtuh.
- Ulangi build 2×; hasil harus sama.
- Jangan klaim "berfungsi" tanpa keluaran build; sebut revisi crate yang dipakai.
- Bila ada screenshot/cek runtime, catat apa yang terlihat (teks, warna, layout) di laporan.

## Rujukan

- `references/*` di tabel, `parity.csv`, `provenance.md`, `verification.md`.
- `references/jebakan-layout.md` untuk kasus constraint/label hilang.

## Sumber

- https://github.com/makepad/makepad — repositori inti, contoh, dan widget.
- https://makepad.dev/ — situs resmi dan dokumentasi/studio.
- https://docs.rs/makepad-widgets/latest/makepad_widgets/ — API widget yang terpasang di registry.
- https://github.com/makepad/makepad/tree/main/widgets — sumber widget 2.0 (perilaku sebenarnya).
