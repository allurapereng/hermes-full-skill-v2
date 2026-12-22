# Provider Ubah Aturan Program: Audit Biaya + Watcher Endpoint Publik

Kelas masalah: proyek airdrop/points mengubah aturan di tengah jalan — memindahkan biaya
on-chain ke user, mengganti ID quest, memindahkan hari reset, atau menjanjikan jalur baru
"minggu depan". Bot yang dibangun di aturan lama akan bengong, membakar modal, atau
melaporkan P&L bohong.

Diverifikasi di Nuxaris (Sep 1 2026, fee Canton dibebankan ke user). Detail implementasi
kode ada di skill `nuxaris-bot-development` →
`references/nuxaris-fee-patch-implementation-and-route-watcher.md`.

---

## 1. Checklist audit saat provider memindahkan biaya ke user

Jangan cuma naikkan angka reserve. Enam titik yang harus dicek, urut dari yang paling
sering terlewat:

1. **Fee flat atau persen?** Fee FLAT membalik strategi sizing. Persentase efektif
   berbanding balik dengan ukuran swap (fee tetap 3,8 unit: order $11 → 32%, order $120 → 3,2%).
   Kalau bot punya cap/random yang mengecilkan order (mis. "maksimal 80% saldo"), cap itu
   sekarang MERUGIKAN. Ganti jadi "sebesar mungkin + jitter tipis 95–100%" untuk anti-pola.
2. **Reserve cukup untuk ≥1 transaksi?** Reserve lama biasanya dikira "gas receh".
   Kalau fee baru > reserve, all-in akan menghabiskan saldo dan transaksi berikutnya gagal
   → dana nyangkut di aset lain. Pakai buffer 3× fee.
3. **Arah transaksi yang MENAMBAH aset juga kena fee?** Titik paling sering kelewat.
   Intuisi bilang "swap masuk kan nambah saldo, kenapa butuh saldo?" — tapi fee dibayar di
   sisi chain asal. Saldo nol = SEMUA arah gagal, termasuk yang seharusnya mengisi ulang.
4. **Fee muncul di response quote?** Biaya on-chain biasanya TIDAK ada di `quote.fees`
   (itu biaya chain, bukan biaya provider). Kalau tidak ditambahkan manual ke ledger,
   laporan fee tampak 0,1% padahal biaya nyata berkali-kali lipat. Tambahkan kategori
   ledger terpisah + log baris eksplisit `provider $x + chain N unit ($y) = TOTAL $z`.
5. **Model "1 modal muter ke N akun" masih jalan?** Kalau tiap akun wajib punya saldo
   sendiri untuk bayar fee, rotasi modal tunggal MATI. Hitung biaya per akun per hari dan
   sampaikan angkanya — operator perlu tahu ini sebelum menyalakan bot.
6. **Hari/jam reset berubah?** Jangan hardcode hari. Bikin `resetDow` + `resetHour`
   configurable, lalu uji tanggal batas (hari-H sebelum jam reset harus jatuh ke periode
   sebelumnya). Sumber kebenaran = field `weekStartsAt`/`weekResetsAt` dari API, bukan
   teks announcement.

## 2. Harga poin vs nilai poin — hitung SEBELUM menyarankan farming

Program lotere/pool menyediakan angka untuk menghitung ini langsung dari API:

```
nilai 1 poin = potCc / projectedWeekPoints      (dari endpoint pot/rewards)
harga 1 poin = biaya per aksi yang menghasilkan 1 poin
```

Nuxaris Sep 2026: harga 3,8 CC vs nilai 0,32 CC = **rugi 12×**. Bahkan mengejar rank-10
di leaderboard tetap rugi walau MENANG. Angka ini yang mengubah rekomendasi dari perasaan
jadi berbasis data.

Jangan berhenti di situ: cek juga apakah ada klausa hadiah jangka panjang (alokasi token,
"poin sejak awal dihitung"). Peserta yang tetap membakar biaya mungkin sedang membeli
posisi alokasi token, bukan mengejar hadiah mingguan — dan itu keputusan spekulasi yang
harus dinyatakan sebagai spekulasi, bukan sebagai farming yang menguntungkan.

## 3. Watcher endpoint publik — deteksi kapan janji provider benar-benar mendarat

Banyak provider mengumumkan "jalur baru minggu depan". Jangan polling manual atau
mengandalkan Discord. Kalau ada endpoint publik tanpa auth yang mendeskripsikan katalog
(daftar rute, daftar quest, daftar tier), snapshot + diff endpoint itu.

Pola:

```
1. Ambil katalog → normalisasi jadi array objek datar
2. Kunci unik per entri = gabungan field STRUKTURAL (mis. `${from}>${to}|${kind}|${flag}`)
3. Simpan snapshot ke disk; diff added / removed / changed
4. Riwayat perubahan di-append ke .jsonl (audit trail)
5. Notif opsional; kalau kredensial notif kosong, watcher tetap jalan & nge-log
6. Mode --daemon untuk PM2, mode sekali-jalan untuk cek manual
```

### PITFALL WAJIB: pisahkan field struktural dari field harga

Field seperti `minAmountUsd` / `maxAmountUsd` ikut harga token real-time → berubah tiap
detik. Versi naif langsung melaporkan "3 perubahan" pada pengecekan kedua padahal tidak
ada yang berubah secara nyata. Watcher jadi generator kebisingan dan operator berhenti
mempercayainya.

```js
const PRICE_FIELDS = new Set(['minAmountUsd','maxAmountUsd','minAmount','maxAmount']);
const TOL = 0.10; // 10%
function fieldChanged(field, from, to) {
  if (from === to) return false;
  if (!PRICE_FIELDS.has(field)) return true;   // fee/flag/nama SELALU penting
  return Math.abs(to - from) / Math.abs(from) > TOL;
}
```

Uji diff dengan data sintetis (jangan menunggu perubahan nyata untuk tahu watcher-nya
benar): buat array "lama" dan "baru" buatan yang memuat satu entri baru + satu perubahan
fee, lalu pastikan `diff()` melaporkan keduanya. Setelah toleransi dipasang, dua
pengecekan berturut-turut pada data live harus melaporkan "tidak ada perubahan".

Tandai entri yang menarik secara eksplisit (mis. `kind === 'direct' && feePercent === 0`)
supaya notif langsung bisa dibaca tanpa menafsirkan.

## 4. Probe read-only sebelum menyalakan bot

Saat aturan berubah, JANGAN nyalakan bot untuk "lihat apa yang terjadi". Bikin script
read-only: login per akun, print saldo/poin/quest/tier, **nol tulis file**. Gate keputusan:
apakah saldo tiap akun ≥ `providerMin + feePerTx`? Kalau tidak, menyalakan bot hanya
menghasilkan kegagalan berulang.

Rate limit auth biasanya ikut mengetat bersamaan dengan perubahan aturan — jeda antar akun
yang dulu cukup bisa jadi tidak cukup (2,5 detik → 4 dari 7 akun kena 429; butuh ≥10 detik).
Kalau probe multi-akun gagal sebagian, pola dari akun yang berhasil biasanya sudah cukup
untuk menyimpulkan; jangan paksa semua akun dan malah memperpanjang cooldown.
