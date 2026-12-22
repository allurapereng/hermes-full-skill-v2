# 12. Jebakan Godot (gejala → sebab → perbaikan)

## 12. Jebakan Godot (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| `Parse Error: Could not find type "X" in the current scope` padahal skrip benar | `.godot/global_script_class_cache.cfg` tidak ada | `godot --headless --path . --import` sekali, atau buka lewat editor; ikutkan `.godot/` di deliverable |
| Menu pause terbuka lalu **tidak bisa di-unpause** | `get_tree().paused = true` membekukan simpul ber-`process_mode` INHERIT, termasuk tombolnya sendiri | `process_mode = Node.PROCESS_MODE_ALWAYS` di menu; lakukan juga di tiap node yang harus tetap hidup saat pause (agen perekam, penjaga) |
| Demo/pemain **tidak bisa keluar mobil**, padahal masuk bisa | `set_physics_process(false)` pada pemain saat mengemudi mematikan juga jalur baca input dan sinkronisasi posisi | tetap hidupkan physics, `return` dini di dalamnya; jangan matikan proses untuk "menghemat" |
| Tombol tiruan ditekan tapi nilainya 0 terus | signal hanya menyala saat **berubah** (`_down == value → return`), jadi penekanan di frame yang sama dengan pergantian konteks hilang | saat mensimulasikan tahan-tombol: kalau status sudah sama, **pancarkan ulang** signal-nya tiap frame |
| Mobil AI berbelok ke arah yang salah | tanda kemudi ditebak, bukan diturunkan dari konvensi yaw (`forward = (-sin, -cos)`; `rotation.y` turun saat kanan) | turunkan tanda dari rumus, lalu uji satu tikungan 90° sebelum menulis rute panjang |
| Rute AI memotong bangunan di tikungan | pasangan waypoint diagonal melewati blok; titik tikungan diletakkan di luar persimpangan | rapatkan rute (titik tiap 4 m) + pure pursuit, dan taruh titik belok **di dalam** persimpangan |
| `Class "X" hides a native class` | `class_name` bentrok nama kelas bawaan engine (mis. `VirtualJoystick`) | ganti nama berkas **dan** `class_name`; cari kelas yang belum dipakai |
| `Cannot infer the type … because the value is "null"` | `static var x := null` | beri anotasi eksplisit: `static var x: CylinderMesh = null` |
| `Assigned value for constant "Y" isn't a constant expression` | array berisi `preload()` dipakai sebagai `const` | jadikan `preload` sebagai `const` terpisah, lalu susun array dari konstanta itu |
| Export "selesai" tapi APK tidak bisa dipasang | log berhenti di 98% karena keystore release kosong; berkas .apk tetap tertulis | baca log baris terakhir; siapkan keystore di luar repo (§8) |
| Skrip exporter mencetak sha/size APK seolah sukses, padahal APK-nya BERKAS LAMA (mtime tidak berubah) dan log memuat `Target folder does not exist or is inaccessible` | jalur output RELATIF: Godot meresolusi `--export-release <path>` terhadap direktori PROYEK (salinan scratch), bukan cwd; lalu `if os.path.exists(out)` melihat APK lama dan laporannya lolos | `out = os.path.abspath(argv[1])`, `os.remove(out)` SEBELUM export, dan gagal keras bila `returncode != 0` atau `getsize(out) < 1e6` — jangan pernah memakai 'berkasnya ada' sebagai bukti ekspor sukses |
| Ingin membuktikan APK benar berasal dari sumber yang dikirim (bukan revisi lama) | tidak ada tanda versi di dalem APK | bandingkan entri deterministik: `assets/scripts/<...>.gdc` (size + CRC-32) di APK vs kompilasi dari `.gd` yang dikirim; `Main.scn`/`assets.sparsepck` TIDAK deterministik antar build, jadi jangan pakai keduanya sebagai pembanding |
| Ragu video lama masih mewakili build sekarang | rekaman ulang memakan ~5 menit CPU | rekam ulang ke path lain lalu bandingkan STREAM-nya, bukan byte berkas: `ffmpeg -i a.mp4 -map 0:v -f framemd5 - | md5sum` pada kedua berkas — md5 sama = isi piksel identik (perbedaan byte hanya timestamp kontainer) |
| `chrome --screenshot` memberi kanvas kosong untuk 3D | jalur CLI tidak selalu menyajikan frame WebGL | Godot: pakai CDP atau `--write-movie`; jangan simpulkan kode rusak |

