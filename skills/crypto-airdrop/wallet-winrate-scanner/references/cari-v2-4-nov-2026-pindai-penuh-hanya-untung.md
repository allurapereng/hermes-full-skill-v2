# CARI v2 (4 Nov 2026) — pindai PENUH + HANYA UNTUNG

## CARI v2 (4 Nov 2026) — pindai PENUH + HANYA UNTUNG
Kebutuhan bos ku: tempel CA → pindai SEMUA pembelian dari transaksi PERTAMA sampai
tombol ditekan → tampilkan HANYA dompet untung → tiap dompet untung dipindai PnL 7
hari + winrate + link GMGN. Implementasi di `/root/cari/cariapp/{kumpul,server,dompet7}.py`:
- **Paginasi penuh**: `getSignaturesForAddress` `before=` sampai halaman < 1000 (maks
  30 hal / 30k sig, budget 30 dtk) + alamat pool AMM dari Dexscreener (koin lulus kurva).
- **Semua pemilik dihitung, tapi transfer diharga jujur**: delta per pemilik; keluaran
  yang nilainya PERSIS sama dengan masukan pemilik lain = TRANSFER antar dompet →
  biaya 0 (token gratis, seperti GMGN) DAN harga satuan transaksi TIDAK dipakai untuk
  mereka — kalau dipakai, penerima airdrop 29M token "beli $0,01" untung 8000× palsu
  (kasus nyata terukur). Aliran kurva/pool = sisa masukan yang tak cocok; satuan =
  SOL pembayar ÷ token dari kurva. Trade tanpa harga sama sekali (sebelum swap
  pertama) DILEWATI, bukan dihitung gratis.
- **Hanya untung**: `saring_menang()` buang pnl ≤ 0, hanya-jual (tanpa modal), dan
  alamat sistem (pool/pair/kurva/mint) — pool AMM muncul sebagai "dompet" dengan PnL
  ribuan dolar; alamatnya = `pairAddress` Dexscreener. Panggil Dexscreener 3× retry
  (sering 429); kalau gagal, pair tetap tertangkap dari pemanggil kedua.
- **Kecepatan**: batch getTransaction 32 per POST × 2 POST serentak = 15k transaksi
  ±3 menit (v1: 12 berurutan, 3 halaman). 7 hari: 40 dompet pararel 8, budget 14 dtk.
- Harga/nama koin dari Dexscreener PILIH PAIR JUJUR (AMM ≥$8k → liq terbesar, else
  pumpfun) — RPC `app.sol_audit.kurva` kadang kosong; jangan andai selalu ada.
- **Jangan batasi hasil di `rangkum`** — potong HANYA di tampilan. Terukur: potong di
  rangkum membuat "rugi: 0" padahal 160+ dompet rugi (semua rugi terpotong).

