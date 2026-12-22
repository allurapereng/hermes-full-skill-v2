# Laporan hasil analisis/uji

Tulis setelah ada temuan sah (reverse selesai, vuln terverifikasi, CTF terpecahkan), atau saat diminta.

## Bentuk

Buka berlapis: satu kalimat → contoh jalan → referensi penuh → arsitektur. Peringatan dan
prasyarat di paling atas, bukan di ekor.

- Lokasi: direktori proyek pengguna (bukan direktori skill); bila ada `docs/`, taruh di sana.
- Nama: `YYYY-MM-DD_[jenis]-[target]-report.md`, UTF-8, bahasa mengikuti percakapan.
- Judul sentence case ("Membuka berkas", bukan "Membuka Berkas").
- Rantai wajib: **Evidence → Finding → Path**: kutipan bukti mentah, temuan, lalu jalur ke akar masalah.
- Semua blok kode bisa dijalankan atau berkonteks; tanpa TODO/placeholder; token/URL internal disamarkan.
- Reproduksi harus bisa diikuti pihak ketiga dari nol (versi, perintah, prasyarat).

## Flavor

| Sinyal | Flavor |
|---|---|
| APT, kampanye, C2 bertahap, phishing tertarget | `apt` |
| Sampel jelas jahat (trojan, stealer, sideload) | `malware` |
| Permintaan analisis CVE/patch | `flavor null` + overlay tipis `vuln` |
| Reverse biasa, pentest, CTF, analisis signature JS | `flavor null`, template tugas |

Struktur dokumen mengikuti tugas (mis. `case-init.ps1` menyiapkan `scope.md`/`timeline.md` untuk case),
bukan menyalin laporan vendor.
## Jebakan

- Tanpa bukti, IOC/atribusi dikarang dari judul ("APT").
- Placeholder/TODO lolos ke laporan; jalankan ulang tiap blok perintah.
