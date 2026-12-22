## 2. Aturan dua sumber untuk ANGKA

Setiap angka bersatuan (persen, juta, orang, jam, dolar) wajib:

| Jumlah sumber independen | Status | Boleh ditulis sebagai |
|---|---|---|
| 0 | tanpa sumber | **tidak boleh dimuat** |
| 1 | satu sumber | "menurut <sumber>, N …" |
| ≥2 | dua sumber | fakta ("N orang, menurut A dan B") |
| dokumen primer | primer | fakta + sebut dokumennya |

`claim_check.py` menarik semua angka dari draf, mencocokkannya ke berkas bukti,
dan menandai yang tanpa sumber. Ini bukan formalitas: satu angka karangan
menghanguskan seluruh kredibilitas edisi.

