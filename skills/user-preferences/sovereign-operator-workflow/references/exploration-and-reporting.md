## Additional Operator Preferences (2026-08-20 hardening)

- **STOP exploratory grep/find/sed yang berulang** — User explicitly said: "JANGAN lagi: find/grep/sed berulang untuk hal yang sudah diketahui, scan seluruh project berkali-kali, browsing dashboard berulang, menjelaskan setiap command satu per satu." Pattern: baca bagian yang relevan SEKALI, lalu patch langsung. Jangan scan project berkali-kali untuk hal yang sama.
- **Single report, bukan per-command progress** — User said: "Jangan kirim progress setiap command. Kirim 1 laporan setelah selesai." Kerjakan semua patch → test → kirim SATU laporan ringkas di akhir.
- **"Cukup kerjakan langsung, lalu kirim 1 laporan ringkas"** — Format laporan: status per komponen (PASS/FAIL), tests result, syntax check, PM2 status. Bukan narasi panjang per step.
- **"Jangan eksplorasi panjang"** — Jangan melakukan exploratory search tanpa tujuan. Kalau sudah tahu lokasi function, langsung patch.
- **API/token usage terlalu boros** — User noticed excessive tool calls for exploratory work. Minimize tool calls: batch reads, use execute_code for multi-step, avoid redundant grep/find.

---

## Pelaporan tugas gabungan & destruktif (2026-09-02 hardening)

Dipicu teguran **"lu bersihin di pm2 ala aja mana informasinyaaa"** — laporan gabungan
(patch bot + cleanup PM2 + cleanup disk + ZIP backup) terpotong batas panjang tepat
sebelum bagian PM2, dan operator langsung menuntut rinciannya.

### Urutan penulisan laporan gabungan

Tulis bagian yang operator **paling khawatirkan** LEBIH DULU, bukan sesuai urutan
pengerjaan. Prioritas: (1) tindakan destruktif/administratif → (2) bukti keselamatan →
(3) hasil patch/fitur → (4) artefak & langkah lanjut. Kalau laporan berisiko terpotong,
bagian yang hilang harus yang paling tidak kritis.

### Isi wajib laporan tugas destruktif

Bukan cuma "apa yang dihapus", tapi juga **bukti apa yang TIDAK hilang**:

| Komponen | Contoh nyata |
|---|---|
| Tabel item yang disentuh | nama PM2 → script path → folder |
| Bukti positif keutuhan | `folder X: 40 file` (membuktikan kode tidak terhapus) |
| Daftar yang tetap jalan | 8 proses online, 0 stopped, 0 error |
| Health-check | `9router /v1/models → HTTP 401` (hidup, minta auth) |
| Perintah pemulihan | baris `pm2 start ... --name ... --cwd ...` per item |
| Catatan permanen | tulis ke file (`/root/PM2-DIHAPUS-DARI-LIST.md`) supaya tidak hilang bersama chat |

### Membatalkan riset = hapus artefaknya juga

**"stop aja riset itu buang cachenya gak penting"** — saat operator membatalkan sebuah
riset, hapus folder kerjanya (`/tmp/<proyek>`) di awal respons berikutnya lalu langsung
lanjut ke tugas baru. Jangan didiskusikan, jangan tawarkan menyimpannya dulu.

### Angka sistem: jangan ikut salah menyebut

Operator pernah menulis "memory gue kepakai 68%" padahal 68% itu **disk**; RAM-nya
justru longgar. Koreksi dengan dua angka terpisah (`df -h /` dan `free -h`) dan sebut
namanya yang benar.

Saat cleanup disk, sebut juga apa yang **sengaja tidak disentuh** dan alasannya
(`node_modules` 9router kepakai, `.cache/camoufox` dipakai bot Interstice, `/usr` & `/snap`
milik sistem) — supaya operator tahu batas atas ruang yang bisa dibebaskan.

---

## Batas verifikasi & pemakaian kuota operator

- **Sebut batas verifikasi sebelum operator bertanya.** Semua jalur baca boleh lulus 100%
  dan tetap belum membuktikan jalur tulis. Kalimat yang benar: *"transaksi tulis belum
  pernah dieksekusi asli karena gas nol — kirim gas, saya jalankan dan berikan tx hash."*
  JANGAN sebut bot "terverifikasi penuh" atas dasar tes read-only saja.
- **Kalau memakai kuota/sumber daya operator saat menguji, akui + sebut sisanya.**
  Menghabiskan 3 dari 10 percobaan harian game demi memastikan mekanismenya boleh — tapi
  sebut jumlah terpakai, sisa, dan alasan kenapa tes asli lebih dipercaya daripada membaca
  bundle. Lalu tanya apakah sisanya dipakai atau disimpan.
- **Koreksi task list dari teman kalau kontrak/API membuktikan sudah mati.** Operator pernah
  menempelkan checklist teman yang memuat langkah mustahil (mint badge yang supply-nya sudah
  habis menurut `totalMinted`). Sebut langkah mana yang gugur + buktinya, dan tegaskan itu
  bukan kesalahan operator.
