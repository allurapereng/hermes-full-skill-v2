# Hukum 4b — rupa harus MODERN; "kuno" adalah kegagalan, bukan selera

## Hukum 4b — rupa harus MODERN; "kuno" adalah kegagalan, bukan selera

Operator menolak halaman bergaya koran klasik dengan kata "kuno". Yang membuat halaman terbaca kuno
(terukur, bukan kesan): latar kertas POLOS tanpa tekstur, tag status berupa TEKS KECIL (bukan bar warna
selebar kartu), kartu tanpa bayangan (menempel rata), tanpa badge nomor, ilustrasi garis tipis monokrom.

Cara mengukur kekayaan rupa — tiga angka, sama untuk semua halaman:

```python
from PIL import Image
im = Image.open(p).convert('RGB'); c = im.getcolors(maxcolors=3000000) or []; c.sort(reverse=True)
area = im.size[0]*im.size[1]
print(len(c), len([x for x in c if x[0] >= 24]), round(sum(x[0] for x in c[:10])/area*100, 1))
#            warna unik     palet nyata (>=24 px)          10 warna teratas, % area
```

Pita juara (10 entri >=98 %): warna unik **55.000–107.000** · palet nyata **3.169–4.222** ·
10 warna teratas **22–34 % area**. Halaman kita 30.439 / 2.685 / 45–51 % = datar, bukan "bersih".
Rincian teknik (grid halus 10 px, header bar region, badge, shadow, flat 3–5 warna):
`references/palet-juara-98.md`.

**Kalau arah rupa belum disetujui operator: buat 10 varian sekali jalan dan kirim semuanya untuk dia
nilai — jangan kirim satu usulan lalu berdebat.** Varian untuk memilih arah boleh dibuat dengan
perlakuan citra (grid, tint, kontras, halftone) di atas PNG jadi, TAPI itu hanya alat memilih arah:
varian hasil filter tidak boleh dikirim sebagai entri — entri harus lahir dari mesin render dengan
kartu/ilustrasi/header bar yang benar, bukan tekstur ditempel di halaman selesai.

Pilih varian dengan angka, bukan selera: yang menang harus masuk pita juara di KETIGA metrik.
Duotone (mis. cool slate) terbukti membunuh palet (488 warna) — jangan dipakai.

