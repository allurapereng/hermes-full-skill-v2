# Panel kendali operator untuk alat berisiko (ON/OFF + edit input + progres)

Pola yang diminta operator: satu panel pribadi dengan **tombol ON/OFF**, **editor input**, dan **progres**.
Panel ini menjalankan perintah di VPS — jadi panel itu adalah permukaan berbahaya, bukan sekadar dashboard.

## 1. Tombol ON wajib melewati gerbang kepemilikan, bukan langsung mengeksekusi
Sebelum apa pun dijalankan, periksa isi input terhadap **allowlist yang diisi operator sendiri**
(mis. `queue/RANGE-MILIK-SENDIRI.txt` untuk daftar CIDR). Yang tidak ada di allowlist → **ditolak dengan alasan**
(baris per baris, ditampilkan di panel + dicatat ke log), bukan dijalankan diam-diam.

- Jangan pernah menyambungkan tombol ke mesin yang menyapu ruang alamat pihak ketiga (masscan `--rate=100000`
  ke blok ISP, brute force, dsb.). Kerugiannya teknis dan langsung: abuse report ke penyedia → IP VPS di-nullroute,
  dan SEMUA proses lain di VPS itu ikut mati. Sebutkan angka nyatanya ke operator (mis. `3 × /16 = 196.608 IP`)
  supaya penolakannya bisa dinilai, bukan terdengar seperti moralisasi.
- Tawarkan pengganti setara: (a) jalankan hanya pada rentang milik operator, (b) laju dibatasi, (c) tanpa tahap
  brute/eksploit, atau (d) ganti mesinnya dengan pemindai yang aman (TCP connect murni Python: `sock.connect_ex`
  + thread pool + jeda per percobaan) ketika biner eksternal tidak tersedia — jangan mengandalkan biner yang
  tidak ada, karena prosesnya gagal senyap dan panel melaporkan "selesai".
- Batasi jumlah entri per run (mis. maks 32 CIDR / 4096 host) dan tulis batas itu di halaman panel.

## 2. Autentikasi panel yang bisa MENGUBAH apa pun
Panel read-only boleh publik; panel yang bisa menekan tombol **wajib** terkunci. Basic-auth dengan sandi
ter-hash (sha256) di berkas 0600 sudah cukup, dan wajib diperiksa di **setiap rute** (GET dan POST), bukan hanya di halaman depan.

## 3. Progres harus berasal dari proses yang benar-benar berjalan
- Runner menulis state progres sendiri (`tmp/panel-state.json`: `jalan`, `progres`, `fase`, `log`) setiap fase;
  panel hanya MEMBACA state itu — jangan menghitung persentase dari waktu.
- Halaman menyediakan **tombol Refresh** dan auto-refresh 5 detik (`setTimeout(()=>location.reload(),5000)`)
  plus endpoint JSON (`/api`) untuk refresh ringan.
- Tampilkan juga alasan penolakan + isi allowlist di halaman, supaya operator tahu kenapa tombol ON tidak jalan.

## 4. Tombol OFF harus benar-benar menghentikan
`Popen.terminate()` → tunggu 1 detik → `kill()` bila masih hidup; set state `jalan=False`, dan **jangan** memakai
`pkill`/`pgrep -f` di VPS bersama (bisa membunuh proses lain).

## 5. Perintah penghentian: tiga lapis, bukan satu
Operator mengucapkan "matikan scan X". Yang harus terjadi bersamaan: (1) `pm2 delete` notifier + mesin target itu,
(2) berkas saklar `<TARGET>-NOTIFY-STOP`, (3) host-nya masuk daftar kecuali sehingga mesin generik berhenti
mengetuknya juga. Bukti/temuan lama dibiarkan utuh, dan tulis panduan `CARA-NYALAKAN-LAGI.md` berisi perintah
menyalakan kembali.
