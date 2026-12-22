# Jebakan layout

## Constraint

Kontainer `Fill` yang berisi teks `Fit` membuat teks hilang karena tinggi induk tidak memberi ruang.

```rust
// SALAH: teks tak terlihat
View { flow: Down Label { text: "Tak terlihat" } }

// BENAR
View { height: Fit flow: Down Label { text: "Terlihat" } }
```

## Urutan gambar

Kontainer berwarna digambar sesudah anaknya kecuali `new_batch: true`.

```rust
// SALAH: teks di belakang latar
RoundedView { draw_bg.color: #333 Label { text: "Tak terlihat" } }

// BENAR
RoundedView { new_batch: true draw_bg.color: #333 Label { text: "Terlihat" } }
```

## Anak bernama

`:=` menandai anak bisa dialamatkan/ditimpa; anak statis tidak.

```rust
title := Label { text: "Halo" }   // bisa dirujuk dari Rust
Label { text: "Halo" }            // tidak
```

## Warna teks

`Label` default putih. Di latar terang: `Label { text: "Gelap" draw_text.color: #333 }`.

## MapView

```rust
// SALAH
MapView { width: Fill height: Fill }

// BENAR
View { new_batch: true width: Fill height: 400.0
    MapView { width: Fill height: 400.0 center_lat: 40.7 center_lon: -73.9 zoom: 14.0 }
}
```

## Animator pada Label

`Label` tidak punya `animator`; animasi diabaikan diam-diam. Bungkus:

```rust
View { animator: Animator { … } Label { text: "Beranimasi" } }
```

## Filler

`Filler` hanya memisah saudara `Fit`; di antara `Fill` ia tidak berefek. Untuk dorong ke kanan,
induk `flow: Right` dengan anak `Fit` di kiri.

## Diagnosa cepat

| Gejala | Periksa |
|---|---|
| Elemen tak terlihat | `height`, `new_batch`, `show_bg`, warna teks |
| Tumpang tindih | `flow`, `spacing`, posisi absolut |
| Runtuh jadi nol | `Fill` tanpa tinggi induk, `MapView` ber-`Fill` |
| Tidak bisa dirujuk | anak tanpa `:=` |
| Animasi diam | `animator` di `Label`/widget tanpa dukungan |
