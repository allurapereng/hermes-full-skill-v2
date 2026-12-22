## 5. Buktikan gameplay dengan demo yang menekan tombol asli

Tulis satu node "demo director" yang menggerakkan **joystick on-screen** dan
**menekan tombol on-screen**, bukan memanggil method gameplay langsung. Kalau
demonya benar, kontrolnya benar — dan kalau salah, yang ketangkap bug nyata,
bukan bug tes.

Bentuk yang terbukti:
- **Tabel fase sebagai data** (`WAIT/LOOK/WALK/ENTER_CAR/DRIVE/STOP_AND_EXIT/PAUSE_MENU/QUIT`),
  tiap fase punya `time` + **watchdog** supaya satu fase tidak menggantung selamanya.
- **Baris debug per detik** dari kode yang sama yang mengemudikan (posisi, heading,
  error kemudi, kecepatan). Inilah yang melokalisasi macet, bukan log umum.
- Fase kendaraan dijalankan dengan **pure pursuit look-ahead** di rute yang sudah
  dirapatkan; resepnya di `references/demo-otomatis-dan-rekaman.md`.
- Node demo ber-`process_mode = PROCESS_MODE_ALWAYS`, kalau tidak ia ikut membeku
  saat fase PAUSE_MENU (lihat tabel jebakan).

Demo ini **menemukan bug yang tidak terlihat dari boot headless**: interaksi
keluar-mobil tidak pernah dibaca saat pemain jadi penumpang; menu pause yang
membekukan dirinya sendiri; satu penekanan tombol tiruan hilang di frame
pergantian konteks; dan tanda kemudi terbalik. Perlakukan demo sebagai gerbang,
bukan hiasan.

