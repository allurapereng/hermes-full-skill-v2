# Heap pwn (glibc)

Sangat peka versi. Tentukan versi dulu: `./libc.so.6` → `strings | grep -i 'glibc .* release'`.

| Versi | Perubahan yang mengubah exploit |
|---|---|
| 2.26+ | tcache ada (bin baru, jalur cepat) |
| 2.29 | tcache double-free dicek (`key`) |
| 2.32+ | safe-linking: pointer fd di-xor `(addr >> 12)` |
| 2.34 | hook (`__free_hook`, `__malloc_hook`) dihapus → sasaran `_IO_2_1_stdout_`, `_IO_list_all`, `exit_funcs` |

## Pola

1. Tentukan primitive dari bug: overflow tcache chunk, UAF, double free, off-by-one null.
2. Pilih sasaran sesuai versi: `tcache_perthread_struct` (2.26–2.31), `_IO_FILE`/`_IO_str_jumps`
   (2.34+), atau `__exit_funcs`.
3. Susun: spray → free → tulis pointer (safe-linking: tulis `target ^ (pos >> 12)`) → alokasi → timpa.
4. Bukti: `pwn` shell atau `malloc` mengembalikan alamat di luar heap; jalankan 2× untuk kestabilan.

## Jebakan

- Batas 7 chunk per ukuran: lebih dari itu jatuh ke fastbin; ukuran dibulatkan 16 byte.
