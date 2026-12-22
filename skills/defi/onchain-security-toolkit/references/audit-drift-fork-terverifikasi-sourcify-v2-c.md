# Audit drift fork terverifikasi (Sourcify v2 + `cast`) — jalur tercepat untuk kontrak terdeploy

## Audit drift fork terverifikasi (Sourcify v2 + `cast`) — jalur tercepat untuk kontrak terdeploy

Dipakai saat target adalah kontrak yang SUDAH terdeploy (bridge, portal, oracle, predeploy) dan yang dicari adalah
perbedaan dari implementasi kanonik upstream — bukan bug di kode yang belum pernah diaudit.

1. **Ambil alamat dari aplikasi, bukan dari ingatan.** Bundel JS frontend memuat objek `{AddressManager, L1CrossDomainMessenger,
   L1StandardBridge, OptimismPortal, L2OutputOracle}`; itulah peta kontrak. Grep `L2OutputOracle:"0x…"` pada bundel
   (`cd … && curl -s <url> -o x.html`, lalu kumpulkan semua `*.js` dan grep) — di OP-style app, nilai di bundel bisa
   berupa DEFAULT SDK/local-hardhat, jadi cocokkan dulu ke dokumen resmi sebelum dipakai.
2. **Pisahkan impl vs proxy sebelum membaca.** Baca slot implementasi: ERC-1967 `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`;
   proxy gaya ZeppelinOS lama (`Proxy` OP-lama) `0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3`.
   `cast storage <proxy> <slot> --rpc-url <rpc>` lalu buang 24 byte pertama. Kalau slot kosong, alamat itu memang
   implementasi/proxy yang tertukar — dokumen resmi sering mendaftar keduanya berdampingan.
3. **Baca peran & parameter langsung.** `cast call <proxy> "GUARDIAN()(address)"`, `"CHALLENGER()(address)"`,
   `"PROPOSER()(address)"`, `"paused()(bool)"`, `"FINALIZATION_PERIOD_SECONDS()(uint256)"`, `"SUBMISSION_INTERVAL()(uint256)"`,
   `"owner()(address)"`. Bandingkan peran yang seharusnya terpisah: **satu alamat memegang dua peran berbeda**
   (mis. GUARDIAN portal == CHALLENGER oracle) itu temuan kelas sentralisasi/trusted-role — catat sebagai Info,
   karena program bounty biasanya menyatakannya OOS.
4. **Sumber terverifikasi: Sourcify v2.** `curl "https://sourcify.dev/server/v2/contract/<chainId>/<address>?fields=sources"`
   → `{sources:{path:{content:…}}}` + `match:"match"`; simpan tiap berkas ke disk lalu baca/diff. **Nama field wajib sah**:
   `?fields=match` dibalas `400 invalid_parameter` ("Field selector match is not a valid field") — galat itu mudah terlewat dan
   membuat semua kolom `verified` jadi `false` (nol palsu). Untuk status verifikasi pakai endpoint TANPA `fields` lalu baca
   `match`/`runtimeMatch`/`matchId`, atau `?fields=all`. Uji ke satu alamat yang pasti terverifikasi sebelum mempercayai kolom itu.
   Endpoint lama
   `https://sourcify.dev/server/files/any/<chain>/<addr>` DAN `https://repo.sourcify.dev/contracts/full_match/…` sudah
   membalas 403 (tersimpan di `/contracts/full_match/…` saja, tanpa isi) — jangan simpulkan "tidak terverifikasi" dari 403 di
   jalur lama, cek v2 satu kali.
5. **Bukti drift = diff byte-for-byte.** Bandingkan berkas yang sama dari dua kompilasi berbeda (mis. versi kontrak yang
   berdiri sendiri vs yang ikut terkompilasi di kontrak lain) dengan `diff`; 0 baris beda = tidak ada modifikasi fork di
   kontrak itu, dan itu hasil yang sah untuk dilaporkan.
6. **Matriks versi predeploy sebagai detektor drift.** Untuk OP-style L2, baca `version()(string)` pada seluruh predeploy
   `0x42000000000000000000000000000000000000{00,01,02,06,07,10,11,12,13,14,15,16,17,19,1a,1b}` dan bandingkan
   pasangan L1↔L2. Pasangan yang seragam = normal; satu pasangan tertinggal (mis. `L2ERC721Bridge 1.0.0` vs
   `L1ERC721Bridge 1.1.0` sementara CM & StandardBridge seragam) = **kandidat**, bukan temuan — labelnya harus tetap
   "kandidat" sampai terbukti ada fungsi/perbaikan yang hilang. Peta alamat + snapshot matriks: `references/bnb-chain-opbnb-addresses.md`.
7. **Jangan menyimpulkan dari selector hasil regex bytecode.** Ekstraksi `63([0-9a-f]{8})` dari `cast code` menangkap
   konstanta acak dan fragmen string (derau puluhan entri). Kalau impl tidak terverifikasi di Sourcify, dekompilasi
   berurut atau berhenti di label `kandidat`.

