## Memilih fungsi: baca bytecode, jangan menebak

Kontrak menyimpan selektor fungsi yang benar-benar ada di dispatch table-nya. Itu bisa dibaca langsung:

1. Ambil runtime code (`eth_getCode`), kumpulkan pola **PUSH4** (`0x63` + 4 byte) — kandidat selektor.
2. Terjemahkan tiap selektor lewat 4byte.directory (`/api/v1/signatures/?hex_signature=0x…`, gratis, satu per satu) — jangan mengarang hex.
3. Saring nama yang memindahkan nilai (`withdraw|sweep|rescue|recover|claim|harvest|release|collect|drain|skim|redeem|distribut|payout|exit|emergency|tap|drip|faucet`).
4. Susun argumen dari tipe di tanda tangannya: `address` → token/wallet yang relevan (beberapa varian), `uint` → besar. Uji `eth_call --from <wallet>`; hanya yang tidak revert yang dikirim.

Hasilnya nyata: nama seperti `ownerWithdraw(address,address,uint256)`, `withdrawStake(address)`, `rescueERC20(address,address,uint256)`, `collectProtocolFees(address,address,uint256)` hanya muncul dengan cara ini. Alat: `scripts/pilih_selector.py` (ekstrak+terjemah) lalu `scripts/tembak_sel.py` (uji+tembak, verifikasi saldo).

`pilih_selector.py` butuh daftar RPC per rantai; untuk rantai yang belum ada di kamusnya, tambahkan 2–3 endpoint publik dulu (tanpa itu skrip melaporkan "0 selektor" padahal kontraknya berisi).

Kalau sumber terverifikasi tersedia (Sourcify), baca ABI/sumber langsung — lebih akurat daripada bytecode; ekstraksi selektor adalah jalur untuk kontrak tanpa sumber.

Cara eksekusi, pencatatan biaya, dan pagar paralel: `references/eksekutor-dan-akuntansi.md`.

