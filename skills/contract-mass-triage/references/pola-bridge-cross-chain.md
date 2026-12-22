# Bridge / cross-chain: yang diperiksa lebih dulu, dan yang sering disalah-tuduh

Bridge adalah kelas dengan uang paling besar dan bug paling mahal (pesan lintas-domain dipercaya). Urutan periksa
berikut menutup jalur-jalur yang benar-benar dipakai uang, sekaligus mencegah laporan palsu.

## 1. Auth dua arah — wajib KONSISTEN dengan mekanisme pengiriman

Path L1→L2 dan L2→L1 masing-masing punya guard sendiri. Yang menentukan benar/salah bukan nama guard, melainkan
**apakah pengirim pesan benar-benar dialias/diverifikasi**:

- L1→L2 lazim memakai retryable ticket (sender dialias). Guard L2 harus membandingkan `msg.sender` dengan
  `applyL1ToL2Alias(counterpart)`. **Kalau sisi pengirim memakai varian NoAliasing sementara guard membandingkan
  alias, guard tidak akan pernah cocok** — verifikasi dulu (jangan tulis temuan sebelum semantik varian itu dipastikan).
- L2→L1 harus lewat outbox aktif: `require(msg.sender == bridge)` **lalu**
  `IOutbox(bridge.activeOutbox()).l2ToL1Sender() == counterpart`. Cek yang hanya memeriksa `bridge` tanpa
  `l2ToL1Sender()` = siapa pun bisa menyamar kiriman dari kontrak L2 mana pun.

## 2. Invariant supply ↔ escrow

`totalSupply(token L2) == balanceOf(escrow L1)` adalah invariant inti. Penarikan di L1 menarik dari escrow hanya
dengan `amount` dari pesan L2 — kalau invariant bisa dilanggar, escrow terkuras. Sumber pelanggaran yang dicari:
- jalur `mint`/`burn` yang bisa dipanggil di luar gateway (ward, spell, peran admin) tanpa setoran padanan;
- `burn` yang tidak memeriksa saldo/izin pemilik, atau `burn` dijalankan atas `from` dari calldata sementara
  pengirim adalah router (pemalsuan `from` bila pengirim bisa menjadi router);
- finalisasi masuk yang tidak menautkan `amount` ke pesan asal (replay / nilai karangan).

## 3. Nilai balik & parameter yang diabaikan

- `transferFrom` / `transfer` / `burn` yang **nilai baliknya tidak dicek** = rapuh (aman hanya untuk token yang revert).
- Parameter yang didekode tapi tak dipakai (mis. `exitNum`) → berarti proteksi lokal tidak ada; catat sebagai Info,
  bukan Medium.
- `to = address(0)` / `amount = 0`: mint di sisi tujuan revert atau membuat pesan kosong. Info, bukan bug uang.

## 4. Pola permit (EIP-2612) — nonce dibakar walau gagal

`nonces[owner]++` yang dievaluasi **di dalam** `abi.encode(...)` sebelum `require(ecrecover(...) == owner)` akan menaikkan
nonce meski tanda tangan salah. Akibatnya pihak ketiga bisa mengirim permit invalid untuk membakar nonce korban dan
membatalkan permit sah yang sudah beredar (front-run). Label: LIKELY/Low sampai ada PoC; PoC-nya murah di fork
(kirim permit invalid dari akun lain, buktikan `nonces` naik dan permit sah korban ditolak).

## 5. Yang sering disalah-tuduh (jangan dilaporkan tanpa bukti)

- `delegatecall` ke target sembarang di relay governance: sah selama state penting `immutable` (tidak bisa ditimpa).
- Fungsi publik `outboundTransfer` tanpa `auth`: itu desain — pengguna menyetor sendiri.
- `wards`/`rely`/`deny` sebagai satu-satunya otorisasi: pola DAI yang lazim, bukan temuan.
- Guard `onlyL1Counterpart` di L2 yang memakai alias: benar bila sisi L1 memakai retryable ticket ber-alias.

## 6. Harness yang layak ditulis lebih dulu

1. PoC permit-griefing (§4) — deterministik, murah, tidak perlu fork besar.
2. Uji invariant `totalSupply == escrowBalance` dengan Echidna: aksi `deposit`, `withdraw`, `mint` (bila ada peran),
   `burn` dari pihak lain; invariant pecah = ada jalur asimetris.
3. Uji palsu `from` lewat router: panggil gateway dengan mensimulasikan pemanggil router.
