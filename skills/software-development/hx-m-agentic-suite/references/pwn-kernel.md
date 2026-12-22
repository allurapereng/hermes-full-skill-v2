# Kernel pwn

Prasyarat: `vmlinux`, `bzImage`, `initramfs.cpio.gz`, modul rentan, dan **flag CPU** dari baris qemu.

```bash
grep -o '+smep\|+smap\|+pti\|+kaslr' run.sh   # ada/tidaknya menentukan bentuk rantai
```

## Urutan

1. Baca `run.sh`: tanpa `+smep +smap` vtable user-space bisa dipakai; dengan keduanya harus ROP kernel.
2. Leak KASLR sekali: `/proc/kallsyms` (bila terbuka) atau slab spray data tak terinisialisasi; simpan
   satu alamat, sisanya offset.
3. Spray objek seukuran bug: `tty_struct`, `msg_msg`, `pipe_buffer`, `seq_operations`.
4. Primitive tulis → arahkan ke stack pivot (`xchg eax, esp; ret`), lalu ROP:
   `prepare_kernel_cred(0)` → `commit_creds` → `swapgs; iretq` → `execve("/bin/sh")`.
5. Jalan pintas: timpa `modprobe_path` dengan path skrip milik kita, lalu picu modprobe (bin format asing).

## Jebakan

- KPTI aktif → butuh trampoline `swapgs_restore_regs_and_return_to_usermode`.
- Header `msg_msg` berubah di 5.x+; cek struct versi itu.
- `commit_creds(prepare_kernel_cred(0))` di kernel 6.x kadang butuh `init_cred` langsung.
