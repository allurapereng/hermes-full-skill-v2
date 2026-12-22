# Migrasi simbol antar-versi biner (binary diff)

Dipakai saat punya hasil reverse versi lama dan butuh alamat/fungsi yang sama di versi baru:
kernel tanpa PDB baru, program ter-update, atau proteksi yang bergeser.

## Alur

Tiup dulu `/root/.hermes/skills/security/tool-index.md` (ketersediaan alat) dan catat preseden di
field-journal bila operasinya menyimpang dari rutin.

1. Buka dua IDB: lama (bersimbol) dan baru (tanpa simbol). Beri nama `old`/`new`.
2. Ambil **anchor** di keduanya: fungsi ekspor, string unik, atau konstanta. Anchor harus muncul di
   kedua versi; anchor yang hanya ada di satu sisi tidak dipakai.
3. Dari anchor, telusuri pemanggil/pemanggil-nya sampai menemukan pasangan fungsi. Petunjuk urutan:
   target panggilan, signature, bentuk kontrol alur, dan silang-rujukan harus cocok.
4. Ekspor per fungsi: disassembly + pseudocode **kedua sisi**, plus daftar `insn_va` (selalu instruksi
   yang memuat displacement/pointer target, bukan alamat fungsi).
5. Kirim pasangan itu ke LLM dengan prompt tetap (lihat bawah); LLM hanya memutuskan "baris mana
   berpasangan", tidak menghitung offset.
6. Keluaran LLM = YAML `{old_va, new_va, kind, bukti}`, diurai program lalu diterapkan massal ke IDB
   baru; simpan berkas pemetaan + skrip penerap sebagai bukti.

## Bentuk prompt (tetap, isi diprogram)

```text
I have disassembly and pseudocode of the same function in two builds.
Reference (old, symbolized): <disasm> <pseudo>
Target (new, stripped): <disasm> <pseudo>
Return YAML list: old_va, new_va, kind (call/jump/data), evidence.
```

## Jebakan

- LLM hanya untuk pencocokan; offset, tipe, dan penerapan dihitung program.
- Fungsi yang berubah algoritma tidak dipaksakan berpasangan — tandai `kind: changed` dan periksa manual.
- Konfirmasi pasangan dengan xref sebelum menamai ulang; nama salah menyebar ke seluruh IDB.
