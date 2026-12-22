# Browsing berat: periksa lima hal ini, bukan CPU

## Browsing berat: periksa lima hal ini, bukan CPU

CPU tinggi pada router ini biasanya AKIBAT, bukan sebab. Periksa berurutan dan laporkan angkanya; CPU hanya
konteks di baris terakhir.

1. **MSS clamp — penyebab paling sering, paling murah diperbaiki.** PPPoE ber-MTU 1480 sementara paket internet
   datang 1500: paket besar di-drop, browser menunggu lalu retransmisi (gejala: sebagian situs gagal, ping normal).
   Ukur dulu: hitung rule `change-mss` yang AKTIF (`/ip/firewall/mangle/print`, cari `mss`). Nol rule aktif =
   clamp tidak ada. Perbaikan satu baris, aman: `add chain=forward protocol=tcp tcp-flags=syn action=change-mss
   new-mss=1400 passthrough=yes`.
2. **Jumlah queue.** Ratusan queue simple (mis. 700+) berarti tiap paket dicek ke ratusan antrian — jalur
   forwarding memanjang dan CPU ikut naik. Laporkan jumlahnya; pemindahan ke queue tree + PCQ adalah proyek,
   bukan tambalan malam.
3. **DNS terbuka.** `allow-remote-requests=yes` tanpa satu pun rule port 53 = router melayani query seluruh
   internet; `cache-max-ttl` berjam-jam menyimpan IP basi untuk CDN. Dua-duanya menambah "loading lama".
4. **`connection tracking` udp-timeout.** 4 dtk (default 10) memutus QUIC/HTTP3 terus-menerus sehingga browser
   turun ke TCP.
5. **NAT masquerade tanpa `out-interface`.** Rule umum dievaluasi untuk semua paket sementara varian yang lebih
   spesifik justru `disabled` — periksa mana yang aktif sebelum menyimpulkan NAT salah.

Bukti wajib sebelum melapor: angka tiap butir di atas (jumlah rule aktif, jumlah queue, nilai timeout) + satu
kalimat CPU sebagai konteks. Jangan menyarankan `fasttrack` sebagai obat umum pada router yang memakai queue
per pelanggan — fasttrack melewati queue sehingga batas kecepatan pelanggan ikut hilang.

Bangun panel web monitoring RouterOS: trafik ethernet (pilih antarmuka), user PPPoE
aktif/mati, CPU/uptime/memori, dan hotspot online. Dashboard publik, **setelan API
hanya admin**.

