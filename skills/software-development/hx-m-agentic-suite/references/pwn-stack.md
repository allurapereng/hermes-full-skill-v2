# Stack pwn

Prasyarat: biner + libc yang **tepat** (bukan tebakan), dan `checksec` dibaca dulu.

| checksec | Arti | Jalan |
|---|---|---|
| NX off | stack eksekutabel | shellcode langsung |
| Canary | overflow terdeteksi | leak canary (format string / forked / partial read) |
| PIE | alamat acak | leak alamat kode dulu |
| Full RELRO | GOT tak bisa ditulis | ret2libc / one_gadget |
| Partial RELRO | GOT bisa ditulis | timpa GOT |

## Urutan

1. Offset presisi: `cyclic(200)` → jalankan → `cyclic_find` dari `fault_addr`/`core.rsp`.
2. Leak canary, lalu leak satu fungsi libc (`puts@got`); hitung basis `libc.address = leak - libc.sym['puts']`.
3. Pilih `one_gadget ./libc.so.6` yang constraint-nya bisa dipenuhi, atau ROP `pop rdi; bin_sh; system`.
4. 64-bit: sisipkan satu `ret` untuk menyelaraskan `rsp` 16 byte (`movaps` pada rsp tidak selaras = SIGSEGV).
5. Kirim ke remote hanya sesuai izin; jangan berhenti di "lokal jalan" — libc/ASLR/jaringan remote beda.

## Jebakan

- libc salah versi = offset salah; balikkan lewat libc-database dari leak.
- ASLR remote aktif: alamat harus dihitung ulang tiap koneksi.
