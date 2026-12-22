# lanjutan

14. **Pola fallback di dalam kode aplikasi:** pakai proxy dulu, lalu ULANG permintaan yang sama lewat jalur langsung bila
   (a) target membalas 403/429 lewat proxy, atau (b) proxy gagal konek. Tanpa cabang (b) satu proxy mati mematikan
   seluruh pekerjaan. Keluarga galat yang WAJIB ditangkap bersama: `httpx.ConnectError`, `httpx.ProxyError`,
   **`httpx.ConnectTimeout`, `httpx.ReadTimeout`, `httpx.RemoteProtocolError`** — proxy mati paling sering muncul sebagai
   ConnectTimeout, dan menangkap ConnectError saja membuat "fallback" tak pernah jalan (gejalanya: status diam-diam
   `pakai: 0`). `requests` butuh PySocks (`import socks`) atau melempar `InvalidSchema: Missing dependencies for SOCKS
   support`; pasang dengan interpreter yang benar-benar menjalankan skrip (`python -c "import socks"` dulu — venv
   Hermes bisa tanpa `pip`).
15. **Penghitung di modul yang di-`import` butuh `global` untuk SETIAP nama yang di-`+=`**, bukan hanya yang pertama:
   `global proxy_pakai` tanpa `global proxy_gagal` menghasilkan `UnboundLocalError` yang muncul hanya di jalur cadangan
   (jadi lolos uji normal, gagal saat proxy mati — tepat saat paling dibutuhkan).
16. **Statistik lintas-proses harus lewat berkas.** API dan worker berjalan di proses berbeda; penghitung di memori
   selalu terbaca 0 dari proses yang tidak melakukan request. Tulis `{pakai,gagal,ts}` ke berkas state dan biarkan
   pembaca status menghitung umurnya.
17. **Kalau butuh IP residensial cepat, panen dari daftar publik lalu saring TINGKAT ASN — jangan percaya label berkas.**
   Repo daftar (mis. `solproxy/sol-free-proxy-list`, berkas `residential.txt`) memberi ratusan host; uji tiap kandidat
   dengan permintaan HTTPS sungguhan ke `api.ipify.org` (yang gagal = MITM/putus), lalu klasifikasi IP keluarnya lewat
   `ip-api.com/json/<ip>?fields=countryCode,isp,hosting` dan BUANG yang `hosting` true. Hasil lapangan: 436 kandidat →
   116 lolos TLS, dan hanya 2 benar-benar residensial AS. Simpan `{proxy, ip}` di JSONL supaya tidak menguji ulang dari nol.
   Dua jebakan: port di daftar dan port hasil uji bisa BERBEDA (ambil dari objek JSONL, bukan menebak `:3128`), dan
   `403` pada target ber-WAF adalah jawaban normal untuk `curl` (bukan proxy mati) — yang menentukan hidup/mati hanya
   uji `api.ipify.org`. Proxy ber-bayar operator yang tiba-tiba menjawab `User was rejected by the SOCKS5 server`
   berarti kredensialnya dirotasi: minta satu baris baru, jangan menyimpulkan host mati (TCP-nya masih terbuka).


