# Gerbang kenaikan, gerbang level, dan lantai likuiditas

Dipakai kalau operator bilang: *"ubah setingan beli, gak harus nunggu mcap $6k, kalau hijau 3%
langsung beli"* atau *"daftar layak beli wajib likuiditas paling kecil $1k"*.

## 1. Gerbang kenaikan (dari titik acuan per-token)

Aturan: **beli begitu mcap NAIK >= X% dari titik ACUAN**, di mana acuan = **mcap TERENDAH yang
pernah terlihat** sejak koin dipantau (`mcap_min`). Bukan harga awal kurva, dan BUKAN mcap tampilan
pertama.

Kenapa bukan harga awal kurva: koin yang sudah lari +500% sebelum bot sempat lihat akan lolos syarat
"naik >= 3% dari kurva" dan langsung dibeli di puncak.

Kenapa bukan mcap tampilan pertama: acuan "tampilan pertama" bikin syarat masuk bergantung pada
KEBERUNTUNGAN WAKTU pengamatan — koin yang sempat rontok 40% sebelum bot meliriknya dituntut naik
40%+ hanya untuk kembali ke titik nol, sementara koin yang kebetulan terlihat persis di dasarnya
cukup naik 3%. Dua koin dengan lintasan harga identik bisa dapat keputusan berbeda cuma karena mana
yang lebih dulu dilihat bot. Dengan acuan = nilai terendah yang pernah dilihat, syaratnya jadi sifat
lintasan harga koin itu sendiri, bukan sifat waktu bot mulai menonton:

| lintasan koin | acuan tampilan pertama | acuan nilai terendah |
|---|---|---|
| naik terus | sama dengan tampilan pertama | identik dengan aturan lama |
| rontok lalu pulih | sering TIDAK pernah beli | beli saat pemulihan |
| sedang rontok | tidak beli | tidak beli (`sekarang` = `min` → 0%) |

Baris terakhir itu yang mempertahankan sifat anti-beli-di-puncak: koin yang sedang merosot selalu
duduk di dasar miliknya sendiri, jadi syarat kenaikan otomatis menahannya tanpa gerbang tambahan.

Implementasi — acuan disimpan di wadah KHUSUS yang tahan, bukan cuma di entri daftar-tunggu:

```python
acuan = {}                            # mint -> [mcap_acuan, ts]; TIDAK di-pop saat koin lolos

def acuan_catat(mint, v):             # ratchet: hanya boleh TURUN
    v = float(v or 0)
    if v <= 0 or not mint:
        return
    lama = acuan.get(mint)
    acuan[mint] = [min(float(lama[0]), v), time.time()] if lama else [v, time.time()]
    if len(acuan) > 600:              # wadah ini tumbuh terus — pangkas yang paling tua
        for k in sorted(acuan, key=lambda x: acuan[x][1])[:200]:
            acuan.pop(k, None)

def acuan_ambil(mint):
    return float((acuan.get(mint) or [0])[0] or 0)

acuan_catat(mint, mc)                 # saat koin masuk daftar pantau...
acuan_catat(mint, min(mcap_min, mc))  # ...dan tiap putaran pantau (ratchet turun)
_a = acuan_ambil(mint)
naik = (mc / _a - 1) * 100 if _a > 0 else None
```

Di tampilan pertama kenaikan selalu 0% (sekarang = min), jadi jalur "lolos langsung" tetap harus
mati selama ambang > 0 — koin masuk daftar pantau dulu.

### Jebakan 1 — satuan persen vs fraksi (pernah kejadian)

Config gaya proyek ini menyimpan persen sebagai **fraksi** (`sl_pct: -0.5`, `tp1_pct: 1.0`). Kalau
ambang kenaikan disimpan fraksi (`0.03`) sementara pembandingnya PERSEN (`3.0`):

```
naik +1.0%  ->  1.0 >= 0.03  ->  BELI   # SALAH, harusnya tunggu
```

Selalu bagi 100 sebelum banding, dan untuk tampilan kalikan 100:

```python
return "beli" if (naik_pct / 100.0) >= amb_hijau else "tunggu"
f"tunggu naik {amb_hijau*100:+.1f}%"        # -> "+3.0%", bukan "+0.0%"
```

Uji di angka kritis sebelum melapor: 2,9% harus TUNGGU, 3,0% harus BELI.

### Jebakan 2 — gerbang lain yang menempel ke ambang level ikut mati

Ada gerbang pengaman yang syaratnya berbunyi: *"buang kalau jatuh >=50% dari puncak **DAN**
mcap < $amb"*. Begitu ambang level diset 0 (karena operator tidak mau nunggu $6k lagi), klausa
`mc < amb` jadi selalu False dan **seluruh gerbang buang-koin-ampas mati tanpa suara** — koin yang
sudah lari lalu balik ampas bakal kebeli di harga sisa.

Aturan umum: setiap kali ambang level dibuat jadi "tidak wajib", **grep semua tempat yang memakai
ambang itu sebagai syarat gabungan** dan lepas gantungnya. Jangan cuma ubah angka config.

### Jebakan 3 — acuan hilang saat koin LOLOS (semua beli jadi batal)

Kalau acuan menumpang di entri daftar-tunggu dan entri itu **di-pop begitu koin lolos** ke antrean
beli, tahap revalidasi tepat sebelum beli tidak menemukan acuan lagi → acuan dibaca `$0` → `naik`
`None`/0% → koin **dibatalkan**; dan karena penyebabnya deterministik, **tidak ada satu pun beli yang
tuntas** selama syarat kenaikan > 0. Tanda tangannya di log:

```
[MCAP-LOLOS] EDGE NAIK +60.1% dari acuan $6.886 -> ANTREAN BELI
[BELI]       EDGE skor 97 umur-antre 0.9s $10 (dry)
[BATAL-BELI] EDGE — kenaikan +0.0% dari acuan $0 < +10.0%      <-- acuan hilang
```

Aturan: **satu nilai keputusan harus punya satu rumah yang tahan sepanjang hidup koin itu.** Jangan
biarkan pembanding tinggal di struktur antrean/pending yang siklus hidupnya lebih pendek daripada
konsumen terakhirnya. Perbaikan yang dipakai:

1. wadah terpisah yang tidak pernah di-pop saat lolos (kode di atas), ratchet ke titik terendah;
2. revalidasi membacanya sebagai sumber pertama, entri daftar-tunggu jadi cadangan;
3. kalau acuan benar-benar tidak ada (kasus proses baru restart), **lewati syarat kenaikan** untuk
   koin itu — jangan batal-buta. Koin itu baru lolos gerbang beberapa detik sebelumnya, dan melewati
   syarat di sini tetap aman karena gerbang mcap/kenaikan sudah ditempuh di tahap sebelumnya.

Jebakan pendamping: setelah memperbaiki kodenya, buktikan dengan **nol baris `[BATAL-BELI]` sesudah
timestamp boot baru** — bukan dengan argumen "logikanya sekarang benar".

## 1b. Gerbang level dan gerbang kenaikan itu SAHABAT, bukan saling menggantikan

Operator bisa bolak-balik dalam satu sesi: mula-mula *"gak usah nunggu $6k, hijau 3% aja"*, lalu
*"aktifkan lagi syarat mcap $6.8k + liq $1k"*. Jadi jangan rancang salah satu sebagai pengganti yang
lain — keputusan beli = **AND dari semua gerbang yang aktif**, masing-masing dengan kunci config
sendiri (0 / False = tidak wajib):

- likuiditas: `liq >= min_liq_usd`, nilai tak-terbaca = TAHAN
- level: `mc >= min_mcap_usd`
- kenaikan: `(mc/mcap_min - 1)*100 >= min_hijau_pct*100`

Urutkan evaluasi dari yang paling murah & paling sering gugur (likuiditas → level → kenaikan) dan tulis
ALASAN gugur yang spesifik di log, supaya operator bisa lihat gerbang mana yang sedang menahan koin.
Saat dia menyalakan kembali gerbang level, koin yang dulu kebeli harus terlihat kembali ditahan — itu
bukti toggle-nya bekerja, bukan regresi.

## 2. Lantai likuiditas untuk daftar layak beli

Likuiditas tidak seragam antar launchpad, jadi normalisasi lewat satu helper:

```python
def liq_usd(k, px_sol):
    """pump.fun: SOL masuk kurva x harga SOL. stonkfun: angka USD dari Jupiter."""
    v = float(k.get("likuiditas_usd") or 0.0)
    return v if v > 0 else float(k.get("terangkat_sol") or 0.0) * float(px_sol or 0)
```

- Ambang dipasang sebagai syarat **pertama** di fungsi keputusan beli, dan nilai `None`/
  tak-terbaca diperlakukan **TAHAN** (fail-closed) — jangan lolos. Karena harga SOL sudah ada
  cache-nya, biaya cek ini nol.
- Pasang di DUA jalur: putaran pantau mcap DAN revalidasi tepat sebelum beli. Jalur revalidasi yang
  ketinggalan bikin koin tetap kebeli walau pantauan sudah menahannya.
- Skala kasar untuk membaca hasilnya: $1.000 = 8,6 SOL masuk kurva pada SOL ~$116, jadi lantai ini
  jelas jauh lebih ketat daripada syarat anti-rug "min raised 0,5 SOL".
- Efek samping yang wajar dan bukan bug: frekuensi "masuk antrean" turun tajam untuk koin baru,
  karena kurva tipis belum punya $1k.

## 3. Membuktikan toggle-nya berlaku di proses yang hidup

Empat lapis, jangan kurang (baris log sebelum boot terakhir datang dari proses LAMA):

1. baca file config;
2. panggil **loader yang sama dengan bot** dan cetak nilai efektifnya;
3. hitung baris log pola itu **sesudah timestamp boot terakhir** (`awk '/<ts boot>/,0'`);
4. **jalankan rantai penuh sampai ada posisi yang benar-benar kebuka.** Gerbang mem-return `beli`
   bukan berarti beli terjadi — antrean → revalidasi → eksekusi masih bisa membatalkan (lihat
   Jebakan 3). Untuk perubahan ambang, tonton log setidaknya satu kali koin lewat gerbang, lalu cari
   pasangan `[BELI]` → `[BATAL-BELI]`; nol batal + ada posisi terbuka/tertutup = barulah sah disebut
   jalan.

Tambahan yang paling meyakinkan: **cari satu trade asli yang perilakunya berubah**. Contoh dari sesi
nyata — setelah lantai kenaikan dipasang, satu koin masuk antrean di mcap $4.291 (naik +9,1% dalam
11 detik) membuktikan aturan baru jalan, karena dengan ambang lama $6.000 koin itu tidak akan pernah
kebeli.

## 4. Kenyamanan panel

Sediakan tombol untuk ambang yang sering diubah (naik 5/10/15/20%, liq 0,5k/1k/2k/5k), tulis nilainya di
label tombol, dan tampilkan baris efektif di layar setelan (`beli kalau NAIK`, `wajib sentuh`,
`arah hijau`, `likuiditas min`). Operator mengubah aturan lewat tombol, jadi label yang basi = dia
mengira aturannya masih yang lama. **Set tombolnya wajib mencakup nilai yang sedang dipakai DAN arah
naik**: set lama (naik 3/5/10%) langsung jadi jebakan begitu operator memindahkan default ke 10% —
dia tidak punya jalan menaikkan lagi dari panel dan harus turun ke shell. Saat default digeser naik,
sebutkan juga akibatnya di laporan: ambang kenaikan lebih tinggi = **frekuensi tembakan turun tajam**,
plus ingatkan tombol lunak (5%) sebagai jalan pulang.
