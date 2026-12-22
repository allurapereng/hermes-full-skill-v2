## 5. HUD: terbaca di 1280×720 **dan** 390 px

Angka lapangan dari entri kita (GELANGGANG, kanvas 1280×720):

| Viewport | Kanvas | Skala | Teks 16 px jadi | Kesimpulan |
|---|---|---|---|---|
| 1280×720 | 1280×720 | 1,00 | 16 px | terbaca |
| 390×844 | 390×**219** | 0,305 | **4,9 px** | tidak terbaca |

Karena itu HUD tidak boleh digambar di dalam kanvas untuk versi HP. Aturan:
- HUD utama (skor, nyawa, waktu) digambar sebagai **HTML di atas kanvas**
  (`position:absolute`, `font-size: clamp(14px, 2.6vw, 22px)`), bukan `fillText`
  di kanvas, kecuali teks itu ≥ 24 px di ruang dunia.
- Kalau tetap di kanvas: ukuran minimum = `24 / skala`; untuk skala 0,305 berarti
  font kanvas ≥ 78 px (boros) — lebih baik HTML.
- Di 390 px, kanvas boleh letterbox (tinggi 219 px) asal HUD HTML tetap terbaca
  dan tombol start bisa disentuh (≥ 44 px).

