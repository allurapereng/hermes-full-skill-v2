## Aturan

1. Selalu `doctor` **sesudah** pindah profil, sebelum request bernilai (login, submit, scrape mahal).
2. Jangan kirim kredensial lewat profil `res` kalau `us` sudah lolos `doctor`.
3. Jangan percaya IP dari cache/sesi lama — cek ulang di awal sesi baru (`egress-browser ip`).
4. Proxy microsocks **hanya** listen di veth internal (10.200.0.2:1080); jangan pernah expose 1080.
5. `rotate` butuh **≥2 VPS US**. Satu VPS = satu IP; peer dalam satu VPS keluar lewat IP yang sama.
6. Semua perintah butuh root (`sudo`); `/etc/sudoers.d/egress` sudah mengizinkan tanpa sandi.
7. Kalau provider memblokir **fingerprint** (bukan cuma IP), proxy tidak cukup — laporkan, bukan dipaksa.
8. **Jangan pernah `pkill -f` / `pkill openvpn`** untuk tunnel atau proxy: pola teks ikut membunuh shell
   lain di VPS bersama dan `pkill openvpn` mematikan tunnel yang sedang hidup. Matikan lewat PID file
   atau `systemctl`.
9. Setiap perubahan `prep.sh`, unit, atau CLI WAJIB lolos **uji fail-closed** sebelum diklaim aman:
   `bash scripts/uji-failclosed.sh`, lalu matikan tunnel hidup-hidup (curl lewat proxy harus `000`
   sementara IP asli VPS masih terlihat saat diakses langsung). Rute default yang salah **tidak
   menghasilkan error apa pun** — hanya trafik mati.
10. **`TZ`/locale harus ikut IP keluar, bukan angka tetap.** `egress-ctl env` kini mengambil zona dari IP keluar
   (cache 5 menit) — env yang bilang `America/New_York` sementara exit IP-nya Phoenix adalah kontradiksi yang bisa
   dilihat target. Bila zona keluar baru berubah, panggil `env` sekali supaya cache disegarkan.
11. **Proxy gratis sering MEMOTONG TLS.** Sebagian besar host `pool` yang "hidup" memakai sertifikat self-signed
   (`curl: (60) SSL certificate problem: self-signed certificate in certificate chain`) dan hanya lolos karena probe
   punya jalur cadangan HTTP polos. Karena itu: host `pool` hanya sah masuk daftar kalau lulus probe HTTPS TANPA
   cadangan HTTP, dan jangan pernah lewatkan kredensial, cookie, atau kunci API dari proxy `pool`. Untuk
   `curl`/Python pakai `socks5h://`, untuk browser `socks5://`.
12. **Host `pool` mati dalam hitungan jam.** Panen ulang (`pool-isi` + `pool-pilih`) sebelum dipakai, dan jangan
   menyimpulkan "target memblokir kita" dari proxy yang jamak mati — uji exit IP-nya dulu.
13. **Proxy ber-bayar milik operator = sumber PRIORITAS, bukan sumber terakhir.** Disimpan satu baris di berkas 0600
   (`host:port:user:pass`), dibaca fungsi `prio_proxy()` dan ditaruh PALING DEPAN urutan `auto`; mengganti proxy =
   mengganti isi berkas itu, tanpa menyentuh kode. Cek hidupnya dengan satu `curl --socks5-hostname user:pass@host:port`
   ke `cloudflare.com/cdn-cgi/trace` dan baca `ip=`/`loc=` — jangan percaya label negara dari berkas.

> lanjut: `references/aturan-2.md`
