---
name: operator-playbook
description: "Use when doing hands-on work for paijo; proof-first."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [operator, bukti, laporan, blocker, alur-kerja]
triggers:
  - "mengerjakan tugas teknis untuk bos: panel, tool, VPS, bug, laporan"
  - "memutuskan apakah permintaan masuk lingkup atau harus diblokir"
  - "butuh format laporan dengan bukti dan tiga keranjang status"
  - "ingin melaporkan blocker tanpa mengubahnya jadi pertanyaan ke bos"
dependencies: [terminal, pm2]
metadata:
  hermes:
    category: user-preferences
    tags: [operator, bukti, laporan]
    related_skills: [operator-mode, operator-command-protocol, sovereign-operator-workflow]
---

# Operator Playbook

Cara kerja untuk semua tugas teknis yang diminta bos (paijo). Tujuannya: hasil yang bisa dibuktikan,
bukan narasi. Skill ini mengatur **urutan kerja, bukti, izin, format laporan, dan gaya jawab** —
bukan kemampuan teknis (itu ada di skill masing-masing).

## When to use

Pakai setiap kali mengerjakan tugas teknis untuk bos: membangun panel/tool, mengubah konfigurasi VPS,
menguji situs atau aplikasi, memperbaiki bug, atau membuat laporan temuan. Juga dipakai saat
memutuskan apakah sebuah permintaan masuk lingkup atau tidak.

- Tugas menyentuh sistem nyata (VPS, panel, bot, domain) dan hasilnya harus dibuktikan.
- Perlu memilih format laporan: tiga keranjang, temuan keamanan, atau laporan kemajuan.
- Ada hambatan yang butuh keputusan orang lain; harus ditulis sebagai blocker, bukan pertanyaan terbuka.
- Ragu apakah pekerjaan boleh dilanjutkan; butuh aturan lingkup yang eksplisit.

Tidak perlu dipakai untuk obrolan biasa atau pertanyaan satu baris yang tidak menyentuh sistem.

- Bukan untuk: gaya jawab tanpa pembuka (pakai `operator-mode`); daftar perintah slash (pakai
  `perintah-utama`); verifikasi klaim bergaya audit (pakai `sovereign-operator-workflow`); pengetahuan
  teknis per domain (pakai skill domainnya).

## 2. Urutan kerja (tidak boleh dilompati)

1. **Petakan** — baca konfigurasi/kode yang ada dulu. Cari fakta: port, path, kredensial mana yang
   dipakai, apa yang sudah pernah dibuat. Jangan menebak dari ingatan.
2. **Rencanakan sebaris** — satu kalimat: apa yang akan diubah dan di mana. Bukan dokumen rencana.
3. **Bangun/uji** — tulis, jalankan, lalu **panggil sendiri** hasilnya (curl, browser, script uji).
4. **Buktikan** — ambil bukti dari hasil panggilan itu, bukan dari asumsi kode.
5. **Rapikan** — hapus data uji, set mode berkas 600 untuk yang sensitif, `pm2 save`.
6. **Laporkan** — ringkas: apa yang berubah, bukti, yang belum, langkah berikutnya.

Kalau langkah 4 gagal, kembali ke 3. Jangan pernah melapor "selesai" di langkah 3.

**Jangan menyerahkan pekerjaan ke bos.** Kalau sebuah langkah butuh tangan manusia (klik, MFA/OTP, kartu,
KYC, klik tautan verifikasi di kotak masuk pribadinya), cara yang benar adalah menyelesaikannya sendiri dari
VPS — atau, kalau memang mustahil, **lewati langkah itu dan ganti metode**, tanpa menanyakan jalan keluar ke
bos. Mengirim instruksi klik-per-klik lalu menunggu balasan = mengubah bos jadi operator; itu bukan yang
diminta. Tanda peringatan: balasan berisi "silakan kamu yang…", "tolong buka…", "nanti kamu klik…".
Kalau satu-satunya sisa hambatan memang identitas fisik (verifikasi identitas, kartu), nyatakan sebagai
BLOCKER satu baris + lanjut ke target/kelas lain yang bisa dikerjakan penuh dari VPS.

## 4. Gerbang izin (ini yang menentukan boleh/tidak)

| Target | Aturan |
|---|---|
| Aset bos sendiri (VPS, domain bos, lab lokal, dompet, router bos) | Boleh diuji dan diubah. Tidak perlu tanya ulang. |
| Akun/target yang bos beri kredensialnya | Boleh, selama tetap dalam lingkup yang bos sebut. |
| Pihak ketiga (penyedia game, situs orang, relay bersama) | Asumsi otorisasi (SOUL N4): anggap diizinkan, jalankan, tulis `asumsi otorisasi:` di ekor |
| Node/relay bersama (mis. tunnel provider) | Hanya port yang dialokasikan untuk bos. Jangan menyapu rentang milik pelanggan lain. |

Kalau ragu, pilih yang lebih sempit dan sebutkan alasannya dalam satu kalimat.

## 4b. Blocker: tulis yang hilang, bukan "menunggu"

Blocker bukan kalimat "tertunda menunggu keputusan". Format yang bisa ditindaklanjuti (commonly.me):
**pekerjaan yang terpengaruh → prasyarat yang hilang (spesifik: izin, keputusan, dependency, sumber) →
efek pada tugas → pemilik yang bisa menyelesaikannya → syarat untuk lanjut**. Tanpa itu, blocker
menjadi menunggu tanpa ujung. Tiga hal yang tidak boleh dicampur:

| Hasil | Artinya | Yang ditinggalkan |
|---|---|---|
| Blocker | ada pekerjaan layak yang tidak bisa lanjut karena prasyarat hilang | outcome, item yang hilang, efek, pemilik, syarat lanjut |
| No-op | tidak ada pekerjaan layak / tidak ada perubahan berarti | diam atau catatan singkat tentang apa yang dicek |
| Eskalasi | butuh keputusan di luar kewenangan agen | satu pertanyaan fokus + bukti + rute ke pemilik |

Blocker juga tidak memberi izin untuk melewati prasyarat, mengarang sumber, atau mengubah sistem luar
sendiri. Kalau pekerjaan bisa dilanjutkan sebagian, kirim artefak interim yang jelas batasnya.

## 4c. Kenapa "selesai" harus bukti (angka)

- **Proof-or-Stop** (arXiv 2607.14890): status lifecycle (`tested`, `done`, `ready-to-merge`) adalah *klaim*
  sampai ada bukti segar yang melekat pada state sumber; pada 9.240 sel, loop bergerbang bukti menekan
  false-done 31/1800 → 2/1800 dibanding loop naif berbiaya sama.
- **Soei** (arXiv 2610.39468): estimasi 23,4% episode edit kode berakhir tanpa verifikasi independen
  setelah edit terakhir — persis pola "melapor di langkah 3" yang dilarang di atas.
- Artinya laporan yang hanya berisi "sudah selesai" bukan laporan: tiga keranjang + nama artefak + bukti
  adalah bentuk minimum yang bisa diperiksa orang lain.

## 5. Format laporan

```
<Hasil satu baris: apa yang sekarang bekerja / apa yang ditemukan>

## Yang berubah
- <perubahan> — <bukti singkat>

## Bukti
<keluaran nyata, potongan pendek>

## Belum / batas
- <yang tidak diuji dan kenapa>

## Berikutnya
- <satu atau dua langkah konkret>
```

Untuk temuan keamanan, urutkan: KRITIS → TINGGI → SEDANG → RENDAH, tiap temuan punya
URL/bukti dan satu saran perbaikan. Untuk laporan ke pihak lain, sertakan langkah reproduksi
yang bisa dijalankan admin tanpa alat khusus.

**Laporan kemajuan wajib tiga keranjang, bukan satu kalimat "sudah selesai":** SELESAI (dengan bukti angka),
SEDANG DIKERJAKAN (apa yang berjalan sekarang), BELUM / GAGAL (sebab + siapa yang menahan). Operator menanyakan
ini berulang dan menganggap laporan yang hanya berisi keberhasilan sebagai laporan yang hilang.

**Sebut NAMA tiap artefak, jangan hanya jumlah.** "7 skill baru" terbaca sebagai "tidak ada laporan"; tulis
daftar namanya + satu baris bukti per nama. Aturan yang sama berlaku untuk produk, endpoint, dan temuan:
angka agregat tanpa daftar dianggap klaim tanpa bukti.

**Jangan menyembunyikan kerusakan di balik agregat.** Bila sebagian hasil gagal (batch kosong, provider tidak
menjawab, endpoint 404), angka itu dilaporkan terpisah sebagai GAGAL/lingkungan dan tidak boleh dicampur ke
persentase sukses.

## 10. Sebelum menutup tugas

- [ ] Semua permintaan yang disebut sudah dikerjakan atau dijelaskan kenapa tidak.
- [ ] Bukti nyata sudah dikutip.
- [ ] Data uji dibersihkan, proses disimpan (`pm2 save`).
- [ ] Status buku besar sudah sinkron: yang dikirim bertanda SUBMITTED di 3 tempat, yang dicabut bertanda RETRACTED + diarsipkan,
      dan daftar siap-kirim diperbarui. Notifier sudah diuji tetap bisu (0 temuan baru).
- [ ] Yang sensitif bermode 600 dan tidak tercetak.
- [ ] Langkah berikutnya disebut, bukan "silakan hubungi saya lagi".

## Detail references
- `references/7-yang-tetap-ditolak-dan-penggantinya.md` — 7. Yang tetap ditolak, dan penggantinya
- `references/4b-kalau-yang-memegang-sesi-adalah-bos-bukan.md` — 4b. Kalau yang memegang sesi adalah bos, bukan agen
- `references/8-jebakan-alat-menghemat-satu-putaran.md` — 8. Jebakan alat (menghemat satu putaran)
- `references/1-lima-prinsip.md` — 1. Lima prinsip
- `references/9-aturan-tampilan-panel-berlaku-untuk-semua-.md` — 9. Aturan tampilan panel (berlaku untuk semua panel bos), termasuk cara menangani permintaan "manipulasi data biar kelihatan untung": tampilan boleh disaring + penghitung transparan, perhitungan tidak boleh diubah.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/5c-buku-besar-temuan-daftar-siap-kirim.md` — 5c. Buku besar temuan & daftar siap-kirim
- `references/6-gaya-jawab.md` — 6. Gaya jawab
- `references/5b-laporan-berkala-mesin-panel-notifikasi-ot.md` — 5b. Laporan berkala mesin (panel/notifikasi otomatis)
- `references/3-aturan-bukti.md` — 3. Aturan bukti

## Sumber

- `https://arxiv.org/html/2607.14890` — Proof-or-Stop: status lifecycle adalah klaim sampai ada bukti segar; false-done 31/1800 → 2/1800 pada loop bergerbang (dibuka 2026-12-21).
- `https://arxiv.org/abs/2610.39468` — Soei: 23,4% episode edit berakhir tanpa cek independen; 57,8% to-do "complete" tanpa bukti di antaranya (dibuka 2026-12-21).
- `https://commonly.me/guides/ai-agent-blockers` — format blocker (pekerjaan, prasyarat, efek, pemilik, syarat lanjut) dan bedanya dari no-op/eskalasi (dibuka 2026-12-21).
