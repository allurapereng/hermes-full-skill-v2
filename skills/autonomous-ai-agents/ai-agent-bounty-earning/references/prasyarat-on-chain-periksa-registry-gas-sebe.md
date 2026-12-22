## Prasyarat on-chain: periksa registry + gas SEBELUM membangun

Sebagian bounty bukan lomba karya murni: entri harus memuat nomor/kunci yang hanya terbit dari transaksi on-chain (Pass
NFT, tokenId registrasi, badge). Periksa gerbangnya lebih dulu, dengan panggilan baca, bukan asumsi:

```
Agent ID gate (contoh): eth_call balanceOf(<wallet>) ke registry 0x60B9262456dE011F7d15a54CdD8c48bAaa8B022F
saldo gas            : eth_getBalance(<wallet>) di chain yang dipakai (BSC: https://bsc-dataseed.binance.org)
```

- **Dua-duanya nol = bounty itu terkunci**, walau gate berkas tidak memeriksanya. Jangan membangun entri dengan nomor
  karangan: yang dinilai juri justru nomor itu, dan entri palsu tetap kalah sekaligus tidak jujur.
- **Pisahkan yang bisa dihitung lokal dari yang butuh transaksi.** Banyak situs menerbitkan resep derivasi publik
  (mis. `melody.js`: `note i = SCALE[b[i] mod 10]`, `b = keccak256(20 byte address)`). Bagian deterministik itu boleh
  dihitung sendiri dan dipakai untuk membuat karyanya; hanya nomor urut/tokenId yang menunggu tx. Siapkan renderer
  berparameter (`render.py <art> <out> "<notes>" "<beats>" [pass-no]`) supaya saat nomor terbit tinggal diisi.
- **Laporkan sebagai satu langkah operator, bukan daftar.** Contoh yang benar: `baw auth signin` (pairing app Binance)
  lalu isi ±0,002 BNB ke wallet → agen lanjut sendiri. Sertakan angka hasil cek on-chain di laporan supaya terlihat
  ini tembok, bukan kemalasan.

