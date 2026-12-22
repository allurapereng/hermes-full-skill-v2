# Diagnosa sesi PPPoE — pelanggan tidak mau konek walau redaman bagus

## Perintah

```
/ppp/active/print                 # sesi hidup + uptime + alamat
/ppp/secret/print                 # tally per profil, cek disabled, last-logged-out, last-caller-id
/interface/print                  # bandingkan interface dinamis <pppoe-NAMA> dengan jumlah sesi aktif
/log/print                        # cari "pppoe" — perhatikan cakupan waktunya
/ppp/profile/print                # only-one, rate-limit, insert-queue-before, queue-type
/interface/pppoe-server/server/print   # authentication, keepalive-timeout, one-session-per-host
/ip/pool/print + /ip/pool/used/print   # pemakaian pool per rentang
/interface/print                  # rx-error/rx-drop pada port menghadap OLT
```

## Tabel tafsir log (yang menentukan arah diagnosis)

| Pesan | Arti |
|---|---|
| `terminating... - peer is not responding` | Perangkat pelanggan berhenti membalas LCP (listrik dicabut / ONU hang). **Router tidak menolak siapa pun.** |
| `authenticated` / `connected` beberapa detik sesudah putus | Router langsung menerima — bukti kuat tidak ada setelan yang memblokir. |
| Ada pesan gagal autentikasi untuk user itu | Baru ini masalah sisi router (profil, sandi, `only-one`). |
| Setelah putus TIDAK ada baris log apa pun untuk user itu | Permintaan tidak pernah sampai ke router → masalah jalur depan (ONU/OLT/kabel), bukan CCR. |
| `terminating...` tanpa `peer is not responding` | Pelanggan/ONU menutup rapi (restart sendiri) — biasanya langsung konek lagi. |

## Klasifikasi cepat

- **Hitung per-dusun/area** sebelum menyimpulkan gangguan PON/OLT: kalau mayoritas tetangga di dusun
  yang sama tetap konek, masalahnya per-perangkat (ONU), bukan port PON atau setelan server.
- **Zombie sesi**: jumlah interface dinamis `<pppoe-NAMA>` harus sama dengan jumlah `/ppp/active`. Kalau
  interface lebih banyak, ada sesi nyangkut yang bisa menolak PADI baru.
- **Pool habis**: bandingkan `/ip/pool/used` dengan ukuran rentang; pool penuh = pelanggan baru tidak
  dapat IP.
- **Gunakan ledger flap** (fitur panel) untuk melihat pelanggan yang putus-nyambung berulang: angka
  putus-nyambung per user jauh lebih berguna daripada "banyak yang tidak bisa konek".
- Pola berulang pada user yang SAMA menandakan perangkat/adaptor/power pelanggan itu, bukan kapasitas
  router.

## Yang JANGAN disebut "perubahan"

`only-one=yes` pada profil, `one-session-per-host=true`, dan `keepalive-timeout` 10-11 detik adalah
keadaan historis (ada di snapshot bulan-bulan sebelumnya). Bandingkan snapshot sebelum mengklaim
"setelan ini yang berubah" — kalau memang sama, katakan apa adanya dan cari penyebab lain.

## Format rate-limit yang sah (sumber masalah yang mudah terlewat)

```
rx/tx [burst-rx/burst-tx [threshold-rx/threshold-tx [burst-time-rx/burst-time-tx [priority [limit-at-rx/limit-at-tx]]]]]
```

Field burst-time harus memakai satuan waktu. Pola seperti `15M/15M 18M/18M 13M/13M 8/8 4 1M/1M`
(burst-time ditulis `8/8`) **tidak sah** dan bisa membuat profil ditolak — kalau profil itu sampai
terpasang ke sebuah secret, pelanggan yang memakainya tidak bisa konek. Periksa semua profil untuk
pola ini; profil cacat yang menganggur dibersihkan (backup, buktikan 0 pemakai, hapus, verifikasi sesi
aktif tidak turun).

## Tindakan untuk perangkat yang benar-benar mati

1. Power-cycle ONU pelanggan.
2. Kalau tetap tidak konek: periksa status ONU di OLT (online/offline, redaman, VLAN).
3. Kalau OLT menyatakan online tapi PPPoE tetap tidak jalan: konfigurasi VLAN/PPPoE di ONU hilang
   (khas setelah mati listrik lama) → provisioning ulang ONU.
4. Untuk pelanggan yang cuma lambat pulih: turunkan `keepalive-timeout` supaya sesi mati lebih cepat
   dibersihkan, dan pertimbangkan `one-session-per-host=false` bila jaringan memang sering reboot cepat
   — kedua ini perubahan produksi, minta persetujuan lebih dulu.
