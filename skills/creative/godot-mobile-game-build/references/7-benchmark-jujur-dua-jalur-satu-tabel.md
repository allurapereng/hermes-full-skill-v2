## 7. Benchmark jujur: dua jalur, satu tabel

Jalankan **dua kali** dan bedakan artinya:

```bash
godot --path game -- --benchmark 20 --benchmark-out bench.json          # render (llvmpipe)
godot --path game --headless -- --benchmark 15 --benchmark-out bench2.json  # logika saja
```

- Jalur windowed = fill-rate + logika; **`--headless` = biaya CPU murni**
  (0 draw call, ~7 ms/frame pada kota kecil) — inilah angka yang benar-benar
  berpindah ke perangkat.
- Yang berpindah ke HP: **draw call, primitif, memori statis, frame CPU**. Yang
  tidak: fps llvmpipe.
- Tulis tabel apa adanya dan beri satu paragraf pembacaan: "angka X adalah
  software rasteriser, jadi batas bawah, bukan ramalan".
- **fps di perangkat nyata = `belum terverifikasi`** kecuali benar-benar diukur
  di HP/emulator. Ini aturan tetap bos ku: tiap angka wajib punya sumber, klaim
  yang tak bisa diverifikasi ditulis apa adanya.

