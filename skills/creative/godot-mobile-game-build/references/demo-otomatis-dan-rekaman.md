# Demo otomatis & rekaman

Tujuan: satu node yang **memainkan game sendiri** lewat jalur input yang sama
dengan jari pemain, dipakai sebagai gerbang (bug kontrol) dan sebagai sumber
rekaman video.

## 1. Prinsip: tekan tombol, jangan panggil method

```gdscript
# BENAR: melewati bus input -> kalau demo jalan, kontrolnya benar
controls.joystick.simulate(Vector2(0.0, 1.0))
controls.press("gas", true)
InputState.queue_interact()

# SALAH: memanggil gameplay langsung -> demo hijau padahal tombolnya mati
player.enter_vehicle(car)
```

Bus input-nya: satu autoload (`InputState`) dengan sumber berprioritas
(`DEMO > TOUCH > KEYBOARD`) dan fungsi baca yang mengambil nilai maksimum antar
sumber. Dengan begitu demo, sentuhan nyata, dan keyboard memakai jalur yang sama.

## 2. Tabel fase sebagai data

```gdscript
enum Kind { WAIT, LOOK, WALK, ENTER_CAR, DRIVE, STOP_AND_EXIT, PAUSE_MENU, QUIT }

# tiap entri: kind, time (batas), name, plus muatan per jenis
{"kind": Kind.DRIVE, "time": 80.0, "name": "drive-to-drop", "points": rute}
```

- `time` = batas fase; tambahkan **watchdog** (`if _t > time + 15: print("[demo]
  WATCHDOG …"); finished = true`) supaya satu fase macet tidak menggantung demo.
- Setelah fase selesai: reset `_point`, `_stuck`, `_interact_sent`.
- Node demo ber-`PROCESS_MODE_ALWAYS` (fase PAUSE_MENU membekukan tree).
- **Baris debug per detik** memuat posisi, heading, error kemudi, kecepatan —
  inilah yang menunjukkan "gas tidak sampai" vs "menabrak sesuatu".

## 3. Fase mengemudi: pure pursuit look-ahead

Rute = daftar **titik belok** (waypoint di persimpangan), lalu dirapatkan:

```gdscript
static func _densify(corners: Array, step: float) -> Array:
    var out := []
    for i in corners.size():
        var a: Vector3 = corners[i]
        if i == corners.size() - 1:
            out.append(a); break
        var b: Vector3 = corners[i + 1]
        var n := maxi(1, int(a.distance_to(b) / step))
        for k in n: out.append(a.lerp(b, float(k) / float(n)))
    return out
```

Kendali tiap frame:

1. Majukan indeks selama titik sekarang < `LOOKAHEAD` (≈7 m) dari mobil → target
   adalah titik ~7 m di depan.
2. `desired = atan2(-d.x, -d.z)`; `err = wrapf(desired - car.rotation.y, -PI, PI)`.
3. **Tanda kemudi diturunkan, bukan ditebak:** `forward = (-sin θ, -cos θ)`,
   jadi θ naik = belok kiri; mobil belok kanan saat stick +x → `stick.x = -err`.
   Salah tanda = mobil berputar menjauhi rute (pernah menempuh satu blok ke arah
   yang salah).
4. Kasus 180°: `wrapf` memberi +π atau −π acak → mobil bergoyang. Simpan
   `_turn_sign` saat titik berganti dan paksa `err = _turn_sign * 2.6`.
5. Kecepatan: `CRUISE` (~10 m/s) bila `|err|` kecil, `TURN` (~6 m/s) saat
   kemudi terisi, dan **jangan** berhenti di dekat tujuan — pakai kecepatan
   merayap (~3 m/s) supaya tidak macet 8 m dari titik akhir.
6. Penanganan macet: bila `abs(speed) < 0,5` selama >2,5 dtk, lepas gas, tekan
   brake (masuk mundur setelah ~0,45 dtk tahan) sambil menyetir berlawanan,
   lalu lepas setelah 2,5 dtk lagi.

Aturan rute: **satu kaki = satu sumbu**. Jangan pernah memasangkan dua waypoint
yang membuat garis diagonal melewati blok — mobil akan menembus bangunan dan
macet dengan `is_on_wall() = true`. Tikungan 90° terjadi di dalam persimpangan.

Radius belok harus < `LOOKAHEAD`: pada 10 m/s dengan batas kemudi penuh, radius
≈5 m — aman untuk look-ahead 7 m. Kalau kecepatan dinaikkan, naikkan look-ahead
atau turunkan `TURN`.

## 4. Rekaman

```bash
godot --path game --write-movie out.avi --fixed-fps 30 -- --demo
ffmpeg -y -i out.avi -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p \
  -profile:v high -c:a aac -b:a 128k -ar 48000 -movflags +faststart out.mp4
ffprobe -v error -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 out.mp4
```

- Movie Maker menulis AVI **MJPEG** 1280×720 ≈ 5 MB per detik + audio PCM.
- Waktu dinding ≈ 1,5–2× durasi klip di llvmpipe (≈55 ms/frame); ukuran frame
  yang dijanjikan = `window/size/viewport_*` di `project.godot`.
- Godot mode movie mencetak ringkasan `CPU render time / GPU render time /
  Encoding time` di akhir — pakai itu untuk menganggar rekaman berikutnya.
- **Verifikasi visual**: `ffmpeg -ss <t> -i out.mp4 -frames:v 1 f.png` pada 6–8
  titik (termasuk sebelum/sesudah momen penting), lalu periksa dengan vision:
  "apakah benar pemain berjalan/menyetir? apakah HUD dan minimap terlihat?
  ada artefak?".
- Sunting setelah rekaman: hapus AVI (ratusan MB), simpan MP4; kalau brief
  meminta 1–3 menit, atur durasi demo dari tabel fase, bukan dari kecepatan
  potong.

## 5. Dua gerbang sebelum submit

```bash
# 1) verifikasi self-playing pada pohon yang DIKIRIM
godot --path game -- --demo          # baris akhir: mission state=SUCCESS money=…
# 2) jalan dingin (tanpa .godot) untuk membuktikan proyek bisa dibangun
rm -rf game/.godot && godot --headless --path game --import && godot --path game -- --benchmark 5
```

Keluaran fase + baris `[demo] complete in … s` dan `[demo] mission state=SUCCESS
finished=true money=<n>` adalah bukti keras bahwa misi bisa diselesaikan — masukkan
ke teks submisi apa adanya.
