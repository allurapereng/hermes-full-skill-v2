# Memverifikasi halaman WebGL & memasang karakter skinned

Catatan lapangan untuk membuktikan halaman three.js/WebGL **benar-benar menggambar** dan untuk
memasang detail karakter di atas animasi rekaman. Semua angka diukur di VPS ini (Chrome headless,
SwiftShader, tanpa GPU).

## 1. CLI screenshot TIDAK menangkap kanvas WebGL

```
chrome --screenshot …          -> 34.926 B, 2.024 warna   (kanvas kosong)
chrome --headless=new --screenshot …  -> 2.014 warna       (kanvas kosong)
CDP Page.captureScreenshot     -> 290.158 B, 29.492-32.676 warna  (frame nyata)
```

Ambang pemeriksaan: halaman 1280x577 yang benar berisi **> 8.000 warna** dan **gelap < 10 %**;
angka ~2.000 warna = layar datar, jangan dipakai sebagai bukti.

Resep CDP yang bekerja (websocket-client tersedia di `/root/hermes3d/venv`):

1. Jalankan Chrome `--headless` (**headless LAMA**; `--headless=new` tidak pernah membuka port debug di
   build ini) dengan `--remote-debugging-port`, `--user-data-dir` **baru** (`--no-first-run`), dan flag WebGL:
   `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
2. Tunggu `GET /json/version` menjawab; ambil tab `type=page` dari `/json/list` → `webSocketDebuggerUrl`.
3. `Page.enable` → `Page.navigate {url}` → tunggu → `Page.captureScreenshot {format:png}` → base64 → berkas.
4. Skrip siap pakai: `/root/hermes3d/cdp_shot.py <url> <out.png> [tunggu_detik]`
   (`CDP_PORT=<beda per proses>` bila menjalankan beberapa sekaligus).

## 2. Port uji sering sudah ditempati proyek lain

Server statis sisa sesi lama tetap hidup (mis. 8811, 8841) dan **menyajikan proyek lain** — screenshot
lalu memperlihatkan game yang sama sekali berbeda dan pemeriksa gambar melaporkan hal yang tidak pernah dibuat.

- Pilih port acak; sebelum percaya apa pun, verifikasi isi: `curl -s http://127.0.0.1:<port>/index.html | grep -o '<penanda judul halaman>'`.
- Cek pemakai port dengan `ss -ltnp | grep ':<port>'`; matikan hanya proses yang jelas milik sesi ini (PID), bukan `pkill` bermotif.

## 3. Detail karakter DI ATAS animasi rekaman (GLB skinned)

Pola yang bekerja pada model ber-`mixamorig:` (Khronos Soldier):

- **Temukan tulang** sekali saat membuat pemain: `model.traverse(o => { if (o.isBone) bones[o.name] = o })`.
- **Nomor punggung harus menempel tulang, bukan sprite di langit-langit kamera**: `Mesh(PlaneGeometry, MeshStandardMaterial({map: canvasTexture}))`
  lalu `spine.add(plate)` pada `mixamorig:Spine2` (fallback `Spine1`/`Spine`), `rotation.y = Math.PI`, offset belakang `-0.20`.
  Tekstur angka dibuat dari canvas 128x128 (`font 800 76px`, `textAlign center`). Nomor yang menempel ikut berputar & miring saat pemain lari.
- **Peran khusus** (kiper): mesh tambahan langsung di tulang (`mixamorig:LeftHand`/`RightHand` + `SphereGeometry` = sarung tangan).
- **Aksi prosedural MENIMPA animasi rekaman**: panggil setelah `mixer.update(dt)`, timpa rotasi tulang
  (`hip.rotation.x = -1.55*k`, `shin.rotation.x = 0.55*k`, lengan penyeimbang `arm.rotation.x = 0.95*k`) dengan
  `k = kickCd / durasi_kick`, dan JANGAN lakukan saat `kickCd <= 0` (kalau tidak, animasi Idle/Run mati).
- **Ayunan lengan & langkah**: akumulasi fase sendiri (`p.phase += dt*(4.2 + spd*1.7)`), lalu
  `arm.rotation.x = ±sin(phase)*min(0.9, 0.28+spd*0.13)`, `hips.rotation.y = sin(phase)*0.14`,
  `group.position.y = |sin(phase)|*0.04`. Ini yang membuat gerak terbaca "berlari", bukan meluncur pada T-pose.
- **Selebrasi**: bendera per pemain (`p.celebrate = 2.2` untuk semua pemain tim pencetak gol), lalu
  lompat `|sin(t*6)|*0.42` + `rotation.y += dt*6.5`; kembalikan `position.y = 0` saat selesai.
- Durasi tendangan yang terbaca: **0,42 s** untuk tendangan pemain dan **0,5 s** untuk sepakan AI (0,22 s terlalu cepat untuk terlihat).

## 4. Membuktikan perbaikan warna dengan angka, bukan kata sifat

Operator menolak "lebih bagus"; ia menuntut angka. Ukur dari PNG hasil CDP:

```python
cols = im.getcolors(400000); tot = w*h
dark  = sum(c for c,(r,g,b) in cols if r+g+b < 45)
lum   = sum((0.2126*r+0.7152*g+0.0722*b)*c for c,(r,g,b) in cols)/tot
print(len(cols), 100*dark/tot, lum)      # warna unik | % gelap | luminansi rata-rata
```

Hasil nyata satu perbaikan pencahayaan/palet: **gelap 6,3 % → 0,0 %**, **luminansi 168,9 → 185,1**,
warna unik 32.676 → 29.492 (tidak perlu naik — yang penting tidak ada piksel mati).

Tuas yang menaikkan angka itu, dari yang paling besar:

| Tuas | Sebelum → sesudah |
|---|---|
| `scene.background` + `Fog` | `#05080f` → `#0a1c33` (dan fog 95/210 → 90/205) |
| `HemisphereLight` | 1,1 → 1,45 (ground color diganti hijau stadion) |
| `AmbientLight` / `DirectionalLight` | 0,4 / 1,5 → 0,62 / 1,85 |
| lampu sorot | 1,3 → 1,7 |
| material tribun | `#111c2d`/`#16243a` → `#1d3054`/`#27416e` |
| kit pemain | biru kusam `#2f7bff` → `#1f6bff`; merah pucat `#ff4d6d` → `#ff2b52`; kiper `#ffd400` |

## 5. Screenshot tidak membuktikan GERAK

Empat frame yang diambil pada detik berbeda dari halaman yang sama bisa keluar **byte-identik**
(headless menangkap frame pertama; `time.sleep` tidak memajukan rAF). Jangan kirim contact sheet empat
frame sebagai "bukti animasi". Untuk gerak: rekam `Page.startScreencast` (CDP) lalu susun GIF/MP4,
atau nyatakan terus terang bahwa bukti gerak belum ada dan tawarkan rekaman itu.

## 6. Ukuran berkas untuk batas platform

Screenshot 1280x577 hasil CDP ±290 KB; banyak platform mematok **262.144 B per berkas**. Kuantisasi aman:

```python
im.convert('RGB').quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(out, optimize=True)
```

Terukur: 4 frame 290 KB → **107–110 KB** (PSNR masih layak), semua di bawah cap.
