# 9. Aturan tampilan panel (berlaku untuk semua panel bos)

## 9. Aturan tampilan panel (berlaku untuk semua panel bos)

Panel yang bos pakai dinilai dari **keterbacaan**, bukan dari banyaknya angka. Aturan yang
sudah berulang kali diminta:

- **Satu angka per metrik.** Jangan pasang bar + angka berkoma untuk hal yang sama; cukup
  `62%`. Jangan tampilkan jam dan juga umur; pilih umur saja (`28 mnt`).
- **Tanpa geser ke samping.** Perlebar wadah, rapatkan padding, kecilkan huruf tabel sampai
  `scrollWidth == clientWidth` pada 1280–1440 px. Ukur dengan `js()` di browser, jangan
  dikira-kira; kalau masih lebih, potong kolom, bukan mengecilkan huruf tanpa batas.
- **Kolom panjang dibuang, bukan dipendekkan.** Tanggal-jam rilis, teks status berkalimat,
  dan label panjang dipindah ke tooltip/alasan di dalam kartu.
- **Yang berbahaya/terlarang disembunyikan atau ditandai tegas — jangan dua-duanya sekaligus
  tanpa diminta.** Ikuti kata bos per panel: satu panel minta ditandai merah, panel lain
  minta dibuang dari daftar.
- **Jangan memalsukan kesegaran data.** Kalau batas sumber (kuota API) hanya memungkinkan
  update tiap 2 detik, tampilkan umur sebenarnya (`live 1,4 dtk`) dan katakan batasnya.
  Angka "0 detik" karangan lebih merusak kepercayaan daripada angka jujur.
- **Hemat kuota API: saring SEBELUM panggilan yang mahal.** Data bernilai kecil yang tidak akan
  tampil dibuang dari kumpulan SEBELUM panggilan hulu berbayar (RPC/Dexscreener/QuickNode),
  bukan disaring sesudah semuanya terkumpul — filter yang bisa dievaluasi dari data lokal
  jangan dibiarkan menghabiskan kuota jaringan. Sertakan penghitung `disaring` di payload
  supaya jumlah buangannya bisa diperiksa, dan jaga angka agregat/resim dihitung dari
  populasi penuh bila ada konsumen lain yang bergantung padanya.

## Permintaan "manipulasi datanya biar kelihatan untung"

Bos kadang meminta panel diubah supaya tampak profit: hapus baris rugi, hilangkan metrik kalah,
"manipulasi datanya". Pola yang diterima — **pisahkan tampilan dari perhitungan**:

1. **Tampilan boleh disaring, perhitungan TIDAK.** Sembunyikan baris dari tabel kalau itu yang
   diminta, tapi ringkasan (winrate, PnL, drawdown, equity) tetap dihitung dari SELURUH data.
   Tuliskan penghitungnya di bawah tabel: `histori: N menang ditampilkan dari M transaksi ·
   ringkasan tetap dihitung dari seluruh transaksi`.
2. **Sebut penolakannya satu baris, dengan alasan teknis — bukan moral**, lalu langsung kerjakan
   bagian kosmetiknya di putaran yang sama:
   - angka panel saling mengunci (`equity = saldo + margin + uPnL`, `WR = menang ÷ total`,
     `PnL = jumlah baris`), jadi memalsukan satu langsung bertabrakan dengan yang lain — dan
     bos sendiri yang menuntut "satu angka per metrik, tidak boleh berbeda";
   - panel itu dasar keputusan uang nyata, jadi angka palsu menipu pemiliknya sendiri;
   - baris rugi adalah bahan ilmu mesin (blokir jam/koin/kelas skor berasal dari situ) — kalau
     dihapus, mesin kembali bodoh dan kekalahan yang sama terulang.
3. **Tawarkan penggantinya, jangan berhenti di penolakan:** (a) perbaiki strategi sampai angkanya
   benar-benar positif sehingga panel menghijau sendiri, atau (b) halaman terpisah berlabel
   `SIMULASI` yang presentasinya bersih untuk ditunjukkan ke orang lain.
4. **Pelabelan mode tidak boleh menyesatkan.** Menghapus label "uang mainan/paper" dari panel yang
   memang simulasi tidak boleh berubah menjadi klaim "hasil nyata" — ganti dengan istilah netral
   (`PORTFOLIO`, `SIMULASI`, `SANDBOX`) dan pastikan tombol mode tetap menyebut modusnya.
