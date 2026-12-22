# Perintah skrip
`<skill>` = folder pemasangan Taste. `--help` dulu.

## character
```bash
node "<skill>/scripts/mascot.mjs"                     # daftar aksi + ID
node "<skill>/scripts/mascot.mjs" --from rest,walk    # gambar sekali; pose/warna/waktu di index.html
node "<skill>/scripts/poster.mjs" "Judul" --drawing art.json
```

## operations
```bash
node "<skill>/scripts/rates.mjs" --help               # dua periode + count publik
```

## photographic
```bash
node "<skill>/scripts/layout.mjs" shot.jpg --keep 35,20,61,73 --title "Kata"   # kiri,atas,kanan,bawah %
node "<skill>/scripts/aperture.mjs" shot.jpg --largest                        # silhouette bersih
```

## space
```bash
node "<skill>/scripts/aperture.mjs" room.webp --mode light --fill hull
```

## print
```bash
node "<skill>/scripts/poster.mjs" "Judul" --image object.webp
node "<skill>/scripts/ink.mjs" --image object.webp
node "<skill>/scripts/ink.mjs" --plate a.png --plate b.png --register  # ink.html sendirian di .work
# lipat: foldout + assets/paper/paper.css + paper.js, set --ts-paper-stock, --ts-page-min
```

## signal
```bash
node "<skill>/scripts/gradient.mjs" "#f4f1ea,#c9d6c2,#22301f" --shape prism --at mid-left
# --light pada penanda light: --start --type --words labels.json, tanpa flag media
```

## type
```bash
node "<skill>/scripts/sign.mjs" "Nama"                # proof.html lebar + sempit
node "<skill>/scripts/poster.mjs" "Judul" --image object.webp --alt "deskripsi"
node "<skill>/scripts/cast.mjs" "Nama" --material wool   # chrome/lacquer/glass + --motion
```

Teks tetap di `sign.html`; dua baris pas di `opening.css`; `use.txt` untuk catatan poster.
