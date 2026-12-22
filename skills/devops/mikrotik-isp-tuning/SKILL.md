---
name: mikrotik-isp-tuning
description: 'Use when tuning RouterOS queues, DNS or CPU for clients.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: devops
---

# Tuning RouterOS untuk ISP kecil (queue, DNS, CPU)

## When to Use

- Operator menaikkan paket pelanggan, mengganti SFP/uplink, atau bertanya "settingan X sebaiknya berapa".
- Router mulai lambat/latency naik padahal bandwidth belum penuh.
- Sebelum menyarankan angka: selalu baca keadaan router dulu, jangan menjawab dari default pabrik.

- Bukan untuk: menambah/menghapus user PPPoE atau hotspot harian → `devops/mikrotik-netops`; mengubah template halaman login hotspot → `devops/mikrotik-hotspot-template`; membangun panel monitoring Grafik → `devops/mikrotik-monitoring-panel`.

**Pemicu tambahan:**
- Setelah ganti SFP/uplink atau menaikkan paket, pelanggan mengeluh lambat/latency naik.
- `cpu-load` tinggi di CCR padahal trafik belum penuh.
- Diminta "settingan queue/DNS sebaiknya berapa" untuk profil tertentu.

## Alur Kerja — prosedur (urutan ini yang benar)

1. **Baca keadaan nyata** lewat API, bukan WebFig manual. Klien stdlib ada di `/root/mikrotik/app/routeros.py`
   (kelas `RouterosAPI`, bukan `RouterOS`; metode `jalankan(cmd, *attr)`, satu koneksi untuk beberapa perintah):
   ```python
   from app.routeros import RouterosAPI
   api = RouterosAPI(host, user, sandi, port)
   with api:
       api.jalankan("/queue/type/print")
   ```
   Perintah wajib saat ditanya soal kecepatan/DNS: `/interface/ethernet/print` (speed/auto-negotiation),
   `/interface/print` (running), `/queue/type/print`, `/queue/simple/print`, `/ppp/profile/print`,
   `/ip/dns/print`, `/system/resource/print` (cpu-load, board, uptime).
2. **Cocokkan angka dengan kapasitas fisik.** Sebelum menaikkan paket, pastikan link-nya memang naik: interface
   baru bernama "SFP 10 G" dengan `speed: 1Gbps` masih link 1G — menaikkan paket di atas kapasitas hanya
   memindahkan antrean ke buffer (latency naik, throughput tidak).
3. **Ukur beban CPU dulu.** `cpu-load` di atas ~60% pada CCR1009 dengan ratusan PPPoE berarti plafonnya CPU,
   bukan uplink; tuning queue tidak akan menambah kapasitas. Prioritas: fasttrack untuk trafik tanpa queue,
   lalu pisah beban dua router (hotspot vs PPPoE).
4. **Sebut angka sekarang → saran → alasan**, dalam satu tabel. Operator memutuskan dari perbandingan, bukan
   dari satu angka telanjang.
5. **Eksplisit minta perintah sebelum menerapkan.** Ini router produksi: tunjukkan perintah siap tempel, tawarkan
   "bilang terapkan", lalu backup nilai lama (`/export` atau simpan output `/queue/type/print`) sebelum mengubah.

## Angka acuan (terukur pada CCR1009-7G-1C-1S+, ROS 6.49.23, ~340 PPPoE + ~370 hotspot)

| objek | nilai yang sering ada | saran | alasan |
|---|---|---|---|
| `default-small` (pfifo) | 100 | **50** | dipakai profil PPP per pelanggan; buffer 50 paket ≈ 6 ms @100M, cukup untuk 50–100M tanpa menahan antrean |
| `ethernet-default` (pfifo) | 50 | **200** | link 1G/10G dan burst hotspot; 50 terlalu kecil |
| `hotspot-default` (pfifo) | 200 | **300** | login page + burst voucher |
| `pcq-download-default` / `pcq-upload-default` | pcq-limit 50 | **200**, total-limit 2000 | fairness antar-pelanggan saat uplink lega |
| `default` | 50 | biarkan | jarang dipakai |
| `cache-size` (DNS) | 2048–9900 KiB | 9900 (maks praktis 10240) | 700 klien menghasilkan ribuan entri; 27% terpakai = sehat |
| `cache-max-ttl` | 3h | **12h** | hemat query upstream; di bawah 1h membebani resolver |
| `max-concurrent-queries` | 100–500 | **800** | puncak pagi/malam; 500 mulai mengantre saat semua online |
| `max-concurrent-tcp-sessions` | 20–50 | **100** | klien yang fallback ke TCP/DoT |
| `max-udp-packet-size` | 4096 | **4096** | 8192 memicu fragmentasi; EDNS 1232–4096 cukup |

Perintah:
```
/queue type set default-small pfifo-limit=50
/queue type set ethernet-default pfifo-limit=200
/queue type set hotspot-default pfifo-limit=300
/queue type set pcq-download-default pcq-limit=200 pcq-total-limit=2000
/queue type set pcq-upload-default pcq-limit=200 pcq-total-limit=2000
/ip dns set max-concurrent-queries=800 max-concurrent-tcp-sessions=100 cache-max-ttl=12h
```

## DNS upstream

- Tiga resolver, jangan lebih — makin banyak makin sering timeout karena `query-server-timeout` dihabiskan di
  server yang lambat.
- Pola yang seimbang untuk Indonesia: satu global cepat (1.1.1.1), satu penyaring malware (9.9.9.9), satu lokal
  berlatensi rendah untuk domain `.id` (mis. 180.131.144.144); 8.8.8.8 sebagai cadangan, bukan primer.
- Verifikasi latency dari router (bukan dari laptop) sebelum memutuskan; urutan `servers` menentukan urutan coba.
- `allow-remote-requests=yes` dengan **nol aturan firewall port 53** = open resolver. Itu sumber DNS amplification
  dan jalur blacklist. Selalu pasang penutup di `input` untuk interface uplink:
  ```
  /ip firewall filter add chain=input protocol=udp dst-port=53 in-interface="<uplink>" action=drop comment="DNS hanya dari LAN"
  /ip firewall filter add chain=input protocol=tcp dst-port=53 in-interface="<uplink>" action=drop comment="DNS TCP hanya dari LAN"
  ```

## Jebakan

- **Jangan menyimpulkan kecepatan link dari nama interface.** Nama "SFP 10 G" bisa tetap `speed: 1Gbps`; baca
  `/interface/ethernet/print`. Modul, kabel, dan port sisi ISP semuanya bisa menahan di 1G, dan itu tidak bisa
  diperbaiki dari software.
- **`queue-type` di `/ppp/profile` adalah satu-satunya antrean per pelanggan.** Mengubah `queue/simple` tidak
  menyentuh PPPoE kalau profilnya memakai `default-small`; periksa `queue-type` tiap profil sebelum menyimpulkan.
- **Menambah `pfifo-limit` bukan selalu memperbaiki.** Buffer besar menaikkan throughput burst tapi menambah
  bufferbloat; untuk trafik interaktif buffer kecil (50) lebih baik daripada 200.
- **Nama objek queue type tidak menjamin isinya — baca field-nya.** Entri buatan tangan bernama `3MB DOWN` bisa
  memuat `pcq-rate 13000000` (13 Mbps), dan `pcq-limit`/`pcq-total-limit` sering masih 50 bawaan. Sebelum menyarankan
  angka, cetak `{name, kind, pcq-rate, pcq-limit, pcq-classifier, pfifo-limit}` untuk SETIAP entri — menyarankan
  berdasarkan nama akan mengubah pelanggan ke kecepatan yang salah.
- **Jangan pakai `pkill -f` / `pgrep -f` di VPS bersama.** Untuk mematikan proses, pakai PID; untuk koneksi API,
  tutup socket lewat context manager.
- **Satu koneksi API per rangkaian perintah.** Galat "no such command prefix" muncul saat socket dipakai ulang
  setelah balasan tidak habis dibaca — buka koneksi baru, jangan menambal dengan retry.
- **Uptime pendek = router baru reboot.** Cek `uptime` di `/system/resource/print`: perubahan konfigurasi atau
  link yang belum stabil sering terbaca sebagai "tuning gagal" padahal belum 5 menit berjalan.

## Laporan ke operator

Satu tabel `parameter | sekarang | saran | alasan`, lalu perintah siap tempel, lalu satu kalimat temuan fisik
(link speed / CPU) yang lebih menentukan daripada angka queue. Tanpa itu, angka tuning terlihat seperti jaminan
kecepatan padahal bukan.

## Perintah

```text
# lewat SSH (satu perintah per panggilan)
ssh admin@192.0.2.1 '/interface ethernet print detail'
ssh admin@192.0.2.1 '/interface print'
ssh admin@192.0.2.1 '/queue type print detail'
ssh admin@192.0.2.1 '/queue simple print'
ssh admin@192.0.2.1 '/ppp profile print'
ssh admin@192.0.2.1 '/ip dns print'
ssh admin@192.0.2.1 '/system resource print'
```

```python
# jalur API: satu koneksi untuk rangkaian perintah
from app.routeros import RouterosAPI
with RouterosAPI(host, user, sandi, port) as api:
    print(api.jalankan("/queue/type/print"))
    print(api.jalankan("/system/resource/print"))
```

## Sumber

- https://help.mikrotik.com/docs/spaces/ROS/pages/18350234/Queue+Types
- https://help.mikrotik.com/docs/spaces/ROS/pages/24805377/PCQ
- https://help.mikrotik.com/docs/spaces/ROS/pages/12289/DNS
- https://mikrotik.com/download/changelogs

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
