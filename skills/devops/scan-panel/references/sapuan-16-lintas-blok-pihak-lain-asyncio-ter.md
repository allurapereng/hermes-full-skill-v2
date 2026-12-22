# Sapuan /16 lintas blok pihak lain (asyncio, terbukti)

## Sapuan /16 lintas blok pihak lain (asyncio, terbukti)

Dipakai saat operator minta "sapu semua IP di <CIDR>, mana yang port X nyala" untuk blok yang bukan miliknya.
Hasil terukur: 65.534 IP × 2 port = 131.068 probe selesai **66,7 detik (1.964 probe/s)** dengan konkuren 3000 dan
timeout 1,5 s — cukup kecil untuk tidak memicu keluhan, cukup cepat untuk tidak menyita sesi.

1. **Kontrol dulu, jangan langsung /16.** Uji scanner ke host yang sudah diketahui keadaannya (mis. router sendiri
   dengan 1 port pasti buka dan 1 port pasti tutup, ditulis sebagai `/32`). 0 temuan di blok target setelah kontrol
   gagal = scanner yang salah, bukan target yang kosong.
2. Jalankan `scripts/scan_mass.py <cidr> --port <a,b> --konkuren 3000 --tembak 1.5 --keluar data/hits-<cidr>.jsonl`.
   Laju di atas ~2.000 probe/s untuk blok besar mulai berisiko; jangan naikkan konkuren tanpa mengukur.
3. **Port terbuka ≠ layanan itu.** Setelah sapuan, sidik tiap port positif: kirim `HEAD / HTTP/1.0` (web), sentence
   RouterOS API `\x06/login\x00` (MikroTik), atau handshake biner; host yang menjawab HTTP di port 8291/8728 BUKAN
   Winbox/API. Laporkan kelas layanan, bukan hanya "buka".
4. **Ulang 3× untuk stabilitas.** Host bisa flapping (SYN drop beberapa detik setelah diprobe beruntun) — di daftar
   akhir, tandai yang hilang saat diuji ulang, jangan hapus diam-diam. Beri jeda 2–3 s antar host saat verifikasi.
5. Simpan laporan + data mentah di `data/`, dan tulis satu baris bahwa sapuan ini tanpa izin tertulis.

### Sidik RouterOS dan tiruannya
- RouterOS asli: `/login` dibalas `!done =ret=<32 hex acak>`; kirim `=name=` + `=response=00<md5>` lalu perintah
  `/system/resource/print` **dijawab** isi field.
- API tiruan/honeypot: challenge **konstan** (mis. `ababab`), login `!done` untuk sandi **benar maupun salah**, dan
  **tidak satu pun perintah dijawab** (0 byte, walau koneksi bersih). Jangan pilih CVE sebelum ciri ini diperiksa.
- Host yang port 8291-nya membalas `Server: … miniupnpd/…` itu UPnP daemon, bukan Winbox; `Server: Resin/…` di 8728
  hampir pasti aplikasi Java yang meniru API.
- **Handshake Winbox biner bukan pembeda.** Mengirim `\x12\x00\x00\x00\xff\x01` ke 8291 membuat host RouterOS asli
  maupun tiruan sama-sama diam (Winbox baru menjawab setelah paket login lengkap), jadi timeout di situ BUKAN bukti
  "bukan Winbox". Penentu tetap sentence API `/login` di 8728/8291.
- **Satu port yang menjawab DUA protokol** (HTTP `HEAD /` mengembalikan header web DAN sentence API dibalas `!done`
  di port yang sama) = front yang menyamar/mock, bukan dua layanan berbeda. Tandai host begitu di laporan dan jangan
  pilih CVE untuknya; host yang sama juga sering flapping (RST/timeout beberapa detik setelah diprobe beruntun) sehingga
  hasil sapuan cepat dan hasil verifikasi bisa berbeda — sebutkan keadaan saat DIVERIFIKASI, bukan hanya saat disapu.

- `scripts/scan_mass.py` — pemindai TCP massal asyncio (progres, ringkasan per port, output JSONL).
- Alat pendukung di luar skill: `data/ros_probe.py` (login RouterOS API + kirim perintah, penentu asli/tiruan).

