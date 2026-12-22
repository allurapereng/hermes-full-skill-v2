# Warisan & prototype

Empat aturan, semuanya eager:

1. **Eager copy** — semua properti induk disalin saat definisi.
2. **Override** — anak boleh menimpa properti induk apa pun.
3. **Extend** — anak boleh menambah properti baru.
4. **Nested override** — objek bersarang boleh ditimpa sebagian; sisanya tetap.

```rust
Parent = {
    a: 1
    nested: { x: 10, y: 20 }
}

Child = <Parent> {
    a: 2               // timpa a
    b: 3               // properti baru
    nested: { x: 30 }  // hanya x; y tetap 20
}
```

## Pola

- Prototype gaya: `PrimaryButton = <Button> { draw_bg: { color: #06C } }`, pakai `<PrimaryButton> { … }`.
- Override seminimal mungkin; salin hanya yang berubah.
- Nama anak yang dirujuk dari Rust harus stabil dan deskriptif (`save_button`, bukan `b1`).
- Jangan menimpa seluruh blok `draw_bg` bila hanya satu properti berubah.

## Jebakan

- Menimpa `text` di prototype yang punya `text` bawaan tidak menghapus properti lain — hanya nilai.
- Warisan bersarang dalam: perubahan induk menjalar ke semua anak pada kompilasi berikutnya,
  termasuk yang tidak diinginkan. Batasi kedalaman.
- Prototype yang didefinisikan sesudah pemakaian tidak terlihat; urutkan definisi ke atas.
- Dua prototype dengan nama sama: yang terakhir menang tanpa peringatan.
- `:=` hanya menandai anak bisa dialamatkan; ia tidak mewarisi apa pun.
