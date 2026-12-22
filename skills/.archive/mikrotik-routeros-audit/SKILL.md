---
name: mikrotik-routeros-audit
description: Use when auditing MikroTik RouterOS config and health.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [mikrotik, routeros, audit, dns, pppoe, firewall, isp]
metadata:
  hermes:
    tags: [mikrotik, routeros, audit, dns, pppoe, firewall, isp]
    related_skills: [mikrotik-monitoring-panel, mikrotik-hotspot-template]
---

# Audit setelan & kesehatan router MikroTik (RouterOS 6.x)

## When to Use

- Operator bertanya "cek setingan X router saya, ada yang salah?" — DNS, PPPoE, hotspot, firewall,
  queue, pool — atau curiga ada setelan yang diubah orang lain.
- Ada gejala lapangan: pelanggan tidak bisa konek / konek-putus-putus, "padahal redaman bagus",
  halaman login hotspot tidak muncul, browsing lambat atau sebagian situs gagal dibuka.
- Perlu membuktikan fitur pemantau sendiri tidak merusak apa pun ("apakah alatmu yang bikin rusak?").

Bukan untuk membangun panel: itu `mikrotik-monitoring-panel`. Template hotspot pelanggan:
`mikrotik-hotspot-template`.

## Cara membaca router

- Klien stdlib, tanpa pustaka luar: `<folder-panel>/app/routeros.py` →
  `RouterosAPI(host, user, sandi, port).buka()` lalu `.jalankan(perintah, *attr)`. Kredensial ada di
  `<folder-panel>/data/setelan.json` (0600) — jangan pernah cetak sandinya.
- **Satu galat meracuni socket**: balasan `koneksi kotor (balasan sebelumnya tidak habis)` membuat semua
  perintah berikutnya di objek itu ikut gagal. Bungkus tiap perintah dengan `try/except` yang mencatat
  galat per perintah, dan buat objek/koneksi baru begitu ada galat.
- Beberapa `/print` besar (mis. `/ip/dns/cache/print`, `/ip/address/print` di router ISP) mengembalikan
  ribuan baris — ringkas dulu (hitung, contoh 5-10 baris) sebelum mencetak.
- Jangan pakai `pkill/pgrep -f` untuk membersihkan proses pemeriksa; matikan lewat PID sendiri.

## Hukum pertama: BUKTI, bukan opini

Pertanyaan "adakah setingan yang dirubah?" hanya boleh dijawab dengan DIFF, bukan ingatan.

- Panel menyimpan snapshot periodik: `data/snap-ccr-lengkap.json`, `data/snap.json`, arsip
  `data/analisa.json`, `data/audit-*.json`. Bandingkan field-per-field.
- Bandingkan juga **jumlah daftar** (rule filter, mangle, NAT, queue type, profil PPP) — bukan cuma field
  yang ditanya; perubahan menyelinap di jumlah, bukan di nilai yang dicari.
- Snapshot lama sering memakai proplist terbatas: field yang `None`/tidak ada di sisi lama **bukan**
  perubahan. Periksa bentuk snapshot lebih dulu sebelum melaporkan "berubah".
- Uji fungsional lebih kuat daripada membaca nilai: `ping <domain>` membuktikan resolver bekerja
  end-to-end; hitungan sesi vs zombie membuktikan router menerima klien.
- Simpan catatan hasil ke `data/CATATAN-<topik>.md` supaya operator bisa memeriksa sendiri.

## Modul checklist

1. **DNS** → `references/checklist-audit-dns.md` (server, cache, TTL, MTU EDNS, open resolver,
   bug dns-name hotspot).
2. **Sesi PPPoE / "tidak bisa konek"** → `references/diagnosa-sesi-pppoe.md`.
3. **Firewall input & NAT**: `/ip/firewall/filter/print` (chain=input), `/ip/firewall/nat/print`.
   Yang dicari: port 53 tanpa pembatasan, tidak ada drop-all di input, redirect hotspot
   (`chain=hotspot`, dst-port 53/443) yang memang wajar.
3. **Hotspot**: `/ip/hotspot/profile/print` — **satu nama `dns-name` dipakai banyak profil = bug**
   (RouterOS hanya menyimpan SATU entri statis; klien VLAN lain diantar ke alamat salah).
4. **Interface & queue**: rx-error/rx-drop pada port ke OLT, `/queue/simple/print`, ketersediaan
   `/ip/pool/print` + `/ip/pool/used/print`.
5. **Buktikan alat pemantau itu read-only** bila dicurigai: daftarkan semua perintah yang dijalankan
   kode (`grep -rn 'api.jalankan'`) — hanya `/print`, `/ping`, `/interface/monitor-traffic` yang
   tidak menulis apa pun ke router.

## Bentuk laporan yang diminta operator

- Dua blok: "yang sudah BENAR" dan "yang perlu DIPERBAIKI"; tiap butir = bukti angka + dampak nyata +
  perbaikan siap-tempel.
- Sebut tingkat paparan sebelum menaikkan nada: alamat uplink privat (/32 di belakang NAT ISP) ≠
  terekspos internet. Jangan menyebut "open resolver" sebagai kritis sebelum memeriksa `/ip/address`.
- Tanpa pertanyaan balik: akhiri dengan daftar perintah siap-jalan dan pilihan ("bilang saja mana yang
  kuperbaiki"), bukan "apakah boleh saya…".
- Setiap angka yang diklaim harus berasal dari keluaran perintah pada sesi itu.

## Jebakan yang sudah memakan waktu

- **Jangan menyimpulkan dari satu bacaan log**: buffer RouterOS ±1000 baris (beberapa jam). Pertanyaan
  "kapan berubah" dijawab snapshot, bukan log. Sebutkan cakupan waktu buffer saat melapor.
- Kata kunci penyaring log jangan longgar: `invalid` menangkap juga "login failed: invalid username"
  milik hotspot, bukan masalah router.
- Profil/queue type menganggur tapi cacat (mis. format `rate-limit` tak sah) tetap dibersihkan:
  backup dulu, buktikan 0 pemakai lewat tally `/ppp/secret/print`, hapus, lalu verifikasi jumlah sesi
  aktif tidak berkurang.
- Perubahan konfigurasi produksi hanya setelah operator menyetujui — sebelum itu sediakan perintah
  siap-tempel. Pembersihan berkas kerja milik sendiri yang menganggur boleh langsung.
- Saat membandingkan kunci keamanan antar device: jangan menyimpulkan "dihapus" dari respons
  `not enough permissions`; izin API yang sempit ≠ fitur tidak ada.

## Detail references

- `references/checklist-audit-dns.md` — pemeriksaan DNS: nilai acuan, ambang batas, perbaikan siap-tempel.
- `references/diagnosa-sesi-pppoe.md` — membaca log/sesi PPPoE: bedakan gangguan sisi pelanggan vs router.
- `references/ip-cidr-math.md` — hitungan prefiks/IP saat operator minta daftar atau perencanaan alamat.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
