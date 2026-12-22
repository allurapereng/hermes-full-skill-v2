# lanjutan

- **`claim()`/`claim(uint256)` pada presale/IDO hampir selalu kosong bagi wallet acak** — ia membayar porsi pembeli yang terdaftar. Sepuluh klaim presale berturut-turut bisa sukses (`status 1`) dengan saldo kita tetap 0; jangan ulangi kelas ini tanpa mendaftar dulu.
- **`eth_call` lolos BUKAN bukti dana pindah.** Kontrak ber-`fallback` menjawab selektor apa pun dengan sukses; 20 dari 20 PoC bisa gagal walau eth_call "lolos". Arbiter tunggal = PoC fork yang mengukur saldo sebelum/sesudah (`scripts/poc_oper.py`).
- **Pemegang token sering EOA.** Saring `eth_getCode` dulu (kode > 2 byte) sebelum cek `balanceOf`. Tanpa itu 26 dari 39 hasil adalah dompet paus dan seluruh PoC gagal dengan gejala "saldo korban tidak turun".
- **Slot admin EIP-1967 = 0x0 belum berarti bisa diambil**: implementation bisa tetap `Ownable` dan `upgradeTo` revert "caller is not the owner" walau `owner()` balas 0x0. Uji `upgradeTo` lewat eth_call, jangan simpulkan dari slot.
- **Selektor & alamat factory wajib diverifikasi, jangan dihafal.** `getPool(address,address,bool)` = `0x79bc57d5`, sedangkan `0xa1671295` adalah `getPool(address,address,uint24)` milik UniV3 — tertukar = 0 pair. Alamat factory Aerodrome yang BENAR `0x420DD381b31aEf6683db6B902084cB0FFECe40Da` (diambil dari `defaultFactory()` router `0xcF77a3Ba…`); alamat lama `0x420DD381b53Ee8A…` tidak berkode.
- **Pool tanpa likuiditas memberi harga sampah**: pool UniV3 belum diinisialisasi punya `sqrtPriceX96 <= 4295128740`; pool tipis membuat selisih terlihat besar tapi tak bisa dieksekusi. Filter `liquidity()==0`.
- **Selisih harga bukan laba**: hitung round-trip nyata lewat QuoterV2 (`quoteExactInputSingle` dua arah) di beberapa ukuran; di pool tipis hampir selalu rugi (DEGEN: selisih 0,8% tapi −0,1% s/d −407 USD di semua ukuran karena pool jual hanya 2,85e19 likuiditas).
- **Alamat di berkas Solidity WAJIB checksum EIP-55.** `cast` menolak literal huruf campur tanpa checksum ("invalid checksum") dan alamat dari JSON/RPC sering huruf kecil semua — normalisasi dengan `cast to-check-sum-address` di generator PoC, jangan di kode manual tiap kasus.
- **Template PoC jangan pakai `.format()`**: kurung kurawal Solidity bentrok → `ValueError: unexpected '{' in field name`; pakai penanda `__ADDR__/__FN__/__RPC__` dan ganti string.


