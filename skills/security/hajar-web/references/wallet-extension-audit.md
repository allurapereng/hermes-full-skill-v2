# Audit wallet klien: browser extension + inti signing (Rust/WASM)

Checklist kelas untuk program bounty yang scope-nya repo aplikasi dompet (extension MV3, core WASM, adapter,
SDK) — bukan host dan bukan kontrak milik sendiri. Urutan kerja: manifest → jembatan pesan → alur tanda tangan →
modul auxiliary pemegang uang.

## 1. Peta permukaan (30 menit pertama)
- **Manifest dulu**: `permissions`, `host_permissions`, `content_scripts` (world + matches), dan ada/tidaknya
  `externally_connectable`. Tanpa `externally_connectable` + tanpa `onMessageExternal`/`onConnectExternal` =
  jembatan eksternal-browser TERTUTUP; serang dari content-script/inject-provider, bukan dari web sembarangan.
- Grep jembatan: `addEventListener('message'`, `event.source`, `sender.` (id/tab/frameId/origin),
  `postMessage(`. Untuk tiap handler, catat PENJAGA yang dijalankan sebelum efek.
- Daftar file terbesar per direktori (`wc -l` sort desc) — modul uang hampir selalu file raksasa
  (dapp-handler, worker, coordinator). Petakan `pub fn` inti WASM (`grep -n 'pub fn'`) dan cari PEMANGGILNYA di
  extension sebelum menganggapnya permukaan.

## 2. Penjaga yang kalau SUDAH begini = jangan diulang (kelas mati)
Grep pola ini; kutip barisnya di ledger, lalu pindah ke tepi:
- Verifikasi pengirim memakai `sender` **dari runtime** (id+tab.id+frameId+origin), bukan field payload —
  spoofing origin via payload gugur.
- Popup approval terikat route + windowId + `consume()` take-once + penghitung revisi otorisasi —
  TOCTOU approval (approve lalu ganti param) gugur.
- Konfirmasi transfer memvalidasi format alamat (semua varian), memo hanya shielded, fee quote diikat ke
  param + re-check saat signing, konteks akun di-recheck berulang — confirm-vs-sign mismatch gugur.
- PCZT/PSBT hardware flow: hitungan tanda tangan per pool, sighash dipatok, verifikasi role Signer —
  tampering blind-sign gugur.
- Swap/quote: binding quote berisi asset-in/out, min-out, fee bps, expiry, chain — manipulasi slippage gugur.

## 3. Pola mati yang memakan putaran
- **Fungsi broadcast yang diekspor tanpa pemanggil = dead API, bukan permukaan.** Grep pemanggilnya di seluruh
  extension + worker sebelum menulis kandidat "transfer tanpa approval"; tanpa pemanggil hidup, tak ada jalur
  eksploit.
- Fungsi admin/param tanpa cap sering `abort`/deprecated di badan — baca badannya, bukan namanya.
- Best-practice nyata (CSP, storage terenkripsi, rate limit) = bukan temuan; program klien hampir selalu
  menolak hardening-only.

## 4. Tempat bug uang masih bersembunyi (serang di sini setelah jalur utama gugur)
- **Modul auxiliary raksasa** yang jarang diaudit orang: voting/ballot (sering ratusan ribu baris), swap cluster,
  mesin refund/escrow, lifecycle kredensial. Program fresh + leaderboard sepi = modul ini kemungkinan belum
disentuh siapa pun.
- **Konversi amount**: parser desimal yang menerima notasi ilmiah (`"5e-9"`) lalu membulatkan HALF_UP ke unit
  terkecil bisa menandatangani nilai berbeda dari yang ditampilkan. Bedakan: bug pembulatan yang BERUBAH
  nilainya layak analisa; pembulatan yang hanya memotong nilai ~trivial = tidak layak klaim.
- **Panic pada data internal**: parser journal/state sync yang `unwrap()`/index tanpa cek = DoS-Low di data
  bawaan sync, biasanya plafon Low — tulis kandidatnya apa adanya, jangan naikkan.
- **Tepi jembatan**: iframe/frameId, origin per-port, izin lintas-origin, jalur WASM antar worker — penjaga
  jalur utama jarang direplikasi di tepi.

## 5. Gerbang laporan (sama dengan gerbang FP global, diterapkan ke klien)
- Tiap kandidat: kutip jalur PEMANGGIL lengkap (penjaga beberapa baris di bawah header fungsi sering lewat).
- Bandingkan dengan jalur tetangga yang MEMANG memunculkan prompt — perbedaan = bukti niat; kemiripan total =
  desain.
- Tulis plafon dampak apa adanya ("tanda tangan tetap syarat" = consent-boundary, bukan High). Kandidat tanpa
  jalang kehilangan dana tidak pernah dinaikkan severity.
- Verdict akhir: TEMUAN n / CELAH TIPIS + daftar kelas BELUM diuji (modul auxiliary, tepi jembatan, SDK
  terpublish) — itu antrean putaran berikut, bukan kegagalan.
