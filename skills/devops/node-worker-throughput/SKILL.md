---
name: node-worker-throughput
description: Use when a Node scanner worker is slow or stalls.
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: devops
---

# Throughput worker pemindai Node

Kelas kerja: skrip Node yang menembak banyak target (IP/URL/probe) lalu menulis hasil. Tujuan: laju naik, akurasi tetap, kontrak berkas (sumber, output, progress, bentuk log) TIDAK berubah supaya panel dan resume lama tetap jalan.

## When to Use — kapan dipakai

- Worker pemindai lambat, seolah macet, atau berhenti lama sebelum satu baris log keluar.
- Target yang tak menjawab menahan proses (tarpit, port tertutup).
- Masukan memuat range/IP bertumpuk sehingga target yang sama discan berkali-kali.
- Operator minta "lebih cepat tanpa mengubah fungsi".
- Bukan untuk: menulis pemindai dari nol, memperbaiki bug akurasi protokol, atau menaikkan laju dengan menurunkan cakupan; itu tugas berbeda (cek `hx-peta-permukaan-target` untuk pemetaan target, `watchers` untuk penjadwalan berkala).

## Aturan kerja

1. **Ukur dulu, sebelum menyentuh.** Siapkan berkas uji dan server lokal yang benar-benar menjawab; simpan versi asli (`cp x.js x.js.bak`). Tanpa angka "lama", klaim "lebih cepat" tak bisa dibuktikan.
2. **Kontrak tetap:** nama berkas, path `tmp/*`, format baris log, dan kunci progress JSON tidak berubah. Kalau perlu port uji selain 80/443, buat port bisa diatur env (`..._PORTS`) — itu bagian dari perubahan, bukan jalan pintas uji.
3. **Ketergantungan berurutan dijadikan paralel** dengan **tenggat keras per target** dan pembatalan sisa probe begitu satu cocok. Rangkaian `for (const p of PATHS) await probe(p)` dengan timeout t adalah jebakan klasik: biaya per target = jumlah path × t.
4. **Hapus batch barrier.** Antrean mengalir: produsen mengisi, sejumlah pekerja tetap mengambil; progress disimpan berkala, watermark hanya maju melewati baris yang benar-benar selesai.
5. **Penghitung O(1).** Jangan `Buffer.byteLength(body + chunk)` per potongan (itu O(n²)); tambahkan panjang potongan ke penghitung.
6. **Dedupe masukan sebelum ekspansi:** baca semua baris → parse → `sort` → gabung interval yang bertumpuk → ekspansi hanya pada gabungan. Laporkan jumlah digabung/ditolak; jangan diam-diam membuang.
6b. **Periksa ulang batas per-baris sesudah merge.** Merge membuat interval yang lebih besar dari masukan; batas lama (mis. 65.536) jadi membuang justru blok yang baru digabung. Kalau operator bilang "tanpa batas", jadikan batas sebagai env opsional dan buktikan dengan blok terbesar (satu `/16` = 16,7 juta baris): hitung baris hasil, cek IP pertama dan terakhir, dan sebut bahwa gerbang berikutnya pindah ke modul pembaca berkas.
7. **Dedupe keluaran terhadap isi berkas hasil** saat resume/ulang supaya baris kembar tidak menumpuk.
8. **Keluar tegas setelah flush:** sisa socket/timer bisa menahan proses belasan detik sampai menit. `closeStream()` lalu `setTimeout(() => process.exit(0), 150).unref()`. Tanpa ini, ringkasan tertulis "selesai 1 detik" padahal proses menggantung.
9. **Bukti wajib tiga arah:** (a) laju lama vs baru pada data uji yang SAMA, (b) hasil benar tetap benar (target hidup tersimpan, target mati tidak), (c) resume: jalankan ulang → 0 target diproses ulang, 0 baris kembar.

## Alur Kerja

1. Salin berkas ke `*.bak`, catat waktu versi lama pada data uji (mis. 60 hidup + N mati).
2. Cari pola reretan: `for (const x of daftar) await …`, `await Promise.all` per-batch yang menahan batch berikutnya, timer per-fase tanpa tenggat per-target.
3. Ganti dengan pool antrean + daftar penunggu (`templates/pola-pool-dan-tenggat.js`); tenggat per target dipasang di level target, bukan hanya di socket.
4. Kalau ada ekspansi range: sort+merge dulu.
5. Pasang keluar tegas, lalu jalankan `node --check` semua berkas yang disentuh.
6. Uji: kasus positif (server lokal), kasus negatif (IP TEST-NET `192.0.2.x`), resume ganda, dan masukan bertumpuk. Bandingkan waktu dengan versi `*.bak` pada berkas uji yang sama.
7. Tulis `PERBAIKAN-<topik>.md`: tabel lama→baru, sebab mekanis tiap cacat, setelan env baru, dan batas yang belum diuji.

## Perintah Nyata

```bash
# 0. Simpan versi lama + cek sintaks cepat sebelum/ sesudah edit
cp -n worker.js worker.js.bak
node --check worker.js && echo "syntax OK"

# 1. Ukur wall-clock versi lama pada berkas uji yang SAMA (bukan dari log internal)
/usr/bin/time -f 'lama %e s  maxrss %M KB' node worker.js.bak \
  --input fixtures/60-hidup.txt --out tmp/out-lama.txt 2>&1 | tail -3

# 2. Server lokal untuk kasus positif (port acak; jangan pakai 80/443 yang bisa terpakai)
node -e 'require("http").createServer((q,s)=>{s.end("ok")}).listen(18081,()=>console.log("up 18081"))' &
curl -s -o /dev/null -w 'server lokal: %{http_code}\n' http://127.0.0.1:18081/

# 3. Kasus positif + negatif (TEST-NET-1, RFC 5737: tidak boleh menjawab)
node worker.js --input fixtures/60-hidup.txt --out tmp/out-baru.txt
printf '192.0.2.1\n192.0.2.2\n' > fixtures/negatif.txt
node worker.js --input fixtures/negatif.txt --out tmp/out-negatif.txt
wc -l tmp/out-baru.txt tmp/out-negatif.txt     # positif > 0, negatif harus 0

# 4. Resume ganda: jalankan dua kali, hitung baris kembar dan target terproses ulang
node worker.js --input fixtures/60-hidup.txt --out tmp/out-baru.txt
sort tmp/out-baru.txt | uniq -d | wc -l        # harus 0

# 5. Masukan bertumpuk: merge harus menurunkan jumlah target, bukan menaikkan
node worker.js --input fixtures/tumpuk.txt --out tmp/out-merge.txt --dry-run
node worker.js --input fixtures/tumpuk.txt --out tmp/out-merge.txt

# 6. Bukti keluar tegas: waktu perintah harus dekat dengan waktu ringkasan
/usr/bin/time -f 'baru %e s' node worker.js --input fixtures/60-hidup.txt --out tmp/out-baru2.txt 2>&1 | tail -2

# 7. Blok besar tanpa batas: hitung baris, cek IP pertama/terakhir
node worker.js --input fixtures/satu-slash16.txt --out tmp/out-slash16.txt
wc -l tmp/out-slash16.txt && sed -n '1p;$p' tmp/out-slash16.txt
```

## Jebakan

- **Batas per-baris adalah kehilangan data senyap.** Baris yang ditolak lewat cabang `SKIP` tidak terlihat lagi di hilir; sesudah merge, satu baris bisa mewakili jutaan target. Hitung ulang terhadap ukuran interval gabungan, dan tampilkan `TANPA BATAS` secara eksplisit saat batas dimatikan.
- **Label yang ditambahi penanda tiap merge** (`label += '+'` 255 kali) tidak terbaca lagi. Simpan label dasar + penghitung: `3.0.0.0/16 (+255 digabung)`.
- **Blok raksasa tanpa progres terlihat menggantung.** Cetak progres tiap beberapa juta baris; kalau tidak, operator mengira proses mati padahal sedang menulis 200 MB.
- **Penunggu antrean satu slot.** `bangun = () => resolve()` yang ditimpa tiap pekerja hanya membangunkan SATU penunggu; dengan 400 pekerja laju jatuh ke ±1,5 detik/target dan terlihat seperti jaringan lambat. Pakai array penunggu: `tunggu.push(r)` + `tunggu.shift()(item)`, dan lepas semua dengan `null` saat antrean ditutup.
- **`agent:false` + ratusan socket** wajar; tapi plafon nyata ada di NAT router, jadi sediakan env konkurensi (`..._CONC`) untuk diturunkan operator tanpa menyunting kode.
- **Timeout socket bukan tenggat.** `req.on('timeout')` hanya memantau idle; server yang mengirim byte setengah-setengah tetap menahan sampai batas badan. Tambahkan `setTimeout` keras per target dan musnahkan request saat selesai.
- **Mengklaim "lebih cepat" dari log internal.** Log internal bisa bilang 1 detik sementara proses keluar 130 detik kemudian; ukur wall time proses pembungkus.
- **Menurunkan cakupan diam-diam** demi kecepatan (mis. berhenti di path pertama tanpa urutan prioritas yang sama). Pilih hasil dengan urutan prioritas ASLI, bukan yang tercepat menjawab.
- **Uji tanpa server lokal** membuat kasus positif tak pernah terbukti; port 80 sering sudah dipakai layanan lain di mesin ini, jadi uji di port acak dan pastikan isinya benar sebelum menilai.

## Format laporan

Tabel `uji | lama | baru | rasio`, sebab mekanis per cacat, bukti benar-salah (positif tersimpan, negatif tidak), bukti resume, setelan env, batas yang belum diuji. Angka dari wall clock, bukan perkiraan.

## Referensi
- `templates/pola-pool-dan-tenggat.js` — potongan pool antrean, tenggat keras + pembatalan, dan merge interval yang bisa disalin.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://nodejs.org/api/http.html — `http.request`/`Agent` (`maxSockets`, `agent:false`), timeout dan destroy request.
- https://nodejs.org/api/cli.html — `--max-old-space-size`, `--check`, dan perilaku keluar proses.
- https://www.rfc-editor.org/rfc/rfc5737 — TEST-NET-1 `192.0.2.0/24` untuk target negatif yang tidak boleh menjawab.
- https://nodejs.org/api/timers.html — `setTimeout(...).unref()` dan `setImmediate` untuk keluar tegas setelah flush.
