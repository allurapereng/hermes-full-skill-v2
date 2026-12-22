# 11. Jebakan (gejala → sebab → perbaikan)

## 11. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| Karakter menembus dinding saat fps turun | posisi diubah di handler input, atau `dt` variabel | akumulator + gerak di `simulasi(TICK)` |
| Game "berat" di mesin juri lalu kalah | sim bergantung fps | langkah tetap, maks 5 langkah per frame |
| Tangkapan layar kosong/hitam | tidak ada GL yang jalan di Chrome headless, atau kanvas belum digambar | WebGL/3D: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=7000`; kanvas 2D: `--use-gl=swiftshader --enable-unsafe-swiftshader`, tunggu ≥900 ms. Flag sudah benar tapi tetap hitam? **Ambil ulang lewat `/root/hermes3d/cdp_shot.py` (CDP) sebelum menyalahkan kode**: jalur `chrome --screenshot` tidak selalu menyajikan frame WebGL (terukur 97% gelap + ~2.000 warna, padahal frame CDP dari URL yang sama berisi 255 warna & <6% gelap) |
| Semua tangkapan > 262.144 B | PNG 24-bit 1280×720 = 480–517 KB | konversi terindeks 192 warna (142/104 KB, PSNR 31–33 dB) |
| Teks HUD tak terbaca di HP | HUD di dalam kanvas yang menyusut ke 390×219 | HUD HTML `clamp(14px,2.6vw,22px)` |
| Banner status besar menutupi bola di tengah lapangan | teks "KICK-OFF"/"GOAL" digambar di `H/2` dengan 40 px | pindahkan ke atas garis lapangan (`pitch.y + 42`) dan kecilkan ke ~30 px; juri membacanya sebagai kekacauan, bukan drama |
| Tombol Space menggulir halaman | tidak `preventDefault()` | cegah pada keydown Space/panah |
| Hasil berbeda tiap jalan | `Math.random`/`Date` di sim | RNG ber-seed, waktu dari tick |
| Dua kali jalan beda byte padahal kelihatan sama | urutan iterasi `Object.keys`/waktu nyata | pakai array, seed tetap, tanpa `Date` |
| Smoke lulus tapi juri bilang bukan game | tidak ada keadaan mulai/akhir | tambah layar judul + baris hasil |
| Satu frame jauh lebih kecil dari frame lain (mis. 26 KB vs 180 KB) | kamera terlalu jauh / mode overhead → bidang nyaris kosong | pakai kamera siaran untuk sampul; ukuran berkas adalah petunjuk pertama bahwa frame kosong, bukan tanda kompresi bagus |
| Halaman memuat penanda gagal (mis. "SQUAD FAILED TO LOAD") dan jam diam di 00:00, padahal berkas entrypoint lebih BESAR dari versi lama | sesi build mati di tengah (kredit model habis / timeout) dan meninggalkan entrypoint separuh jadi | simpan salinan versi terakhir yang terverifikasi SEBELUM rebuild (`cp game/index.html /tmp/index-terverifikasi.html`); uji hasil baru tanpa mata: `chrome --headless --dump-dom <url> | grep -c 'FAILED TO LOAD'` harus 0 dan elemen jam bukan `00:00`; kalau gagal, pulihkan salinan itu + salinan screenshots lama lalu commit — jangan pernah kirim tulisan separuh |
| Tangkapan layar menampilkan aplikasi LAIN, bukan game kita | `python3 -m http.server` dari sesi lama masih hidup di port yang dipakai ulang dan menyajikan proyek lain; Chrome memuat apa pun yang menjawab | pilih port baru tiap render dan buktikan isinya sebelum screenshot dipercaya: `curl -s "http://127.0.0.1:$PORT/index.html" \| grep -c "<penanda game>"` harus ≥1; penyewa port lama dicari dengan `ss -ltnp \| grep <port>` |
| File game > 993 entri | node_modules/aset mentah ikut | vendor sebagai `*.min.js` tunggal |
| Halaman three.js ber-`import 'three'` (ESM) 404 saat disajikan `http.server` | contoh repo bergaya Vite butuh bundler + `node_modules`; bare specifier tak bisa di-resolve browser | pakai contoh satu-berkas mandiri, atau tulis halaman vendored (`<script src="three.min.js">` tanpa CDN); jangan jalankan instalasi berjaringan asing tanpa izin |
| Warning `Property .outputEncoding has been removed. Use .outputColorSpace instead` | r152+ memakai `outputColorSpace`; berkas "r150" yang beredar bisa sebenarnya r160 | deteksi fitur: `if ('outputColorSpace' in renderer) renderer.outputColorSpace = THREE.SRGBColorSpace; else renderer.outputEncoding = THREE.sRGBEncoding;` — cetak `THREE.REVISION` dulu |
| Bos bilang "warnanya buruk/pucat" | latar hampir hitam + ambient rendah + kit kusam → 6–70 % piksel nyaris hitam | naikkan latar ke biru malam, ambient/hemi/matahari dinaikkan, kit disaturasi; gerbangnya angka: **gelap ≤5 % dan warna unik >10.000**; ukur sebelum→sesudah dan kirim gambar pembanding — lihat §13 |
| Bos bilang "animasinya buruk/kaku" | hanya klip Idle/Run diputar apa adanya, tanpa lapis prosedural; tendangan 0,22 dtk terlalu cepat untuk terbaca | ayunan lengan + putaran pinggul + langkah naik-turun di atas `mixer.update` (§8); tendangan 0,42 dtk, selebrasi 2,2 dtk; nilai lengkap di `references/visual-dan-animasi-terukur.md` |
| Membuktikan gerak lewat tangkapan diam | 4 frame pada detik berbeda tampak **identik** — headless menyajikan frame pertama untuk WebGL | jangan klaim "animasi jalan" dari screenshot; catat bahwa frame diam tidak membuktikan gerak, lalu tawarkan/pakai **screencast CDP** (`Page.startScreencast`) untuk GIF/video |

