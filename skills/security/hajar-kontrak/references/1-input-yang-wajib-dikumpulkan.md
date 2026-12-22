# 1. Input yang wajib dikumpulkan

## 1. Input yang wajib dikumpulkan
Source (Solidity/Rust/Cairo/Move/Vyper) · alamat deploy + chain · explorer/verifikasi · commit/diff terbaru · whitepaper/docs/spec · scope & out-of-scope · framework severity · aset yang diserang + sumber oracle.
Kalau ada yang kosong: tarik sendiri (explorer, `cast code`, Sourcify, repo) dan tulis asumsinya. Jangan menunda kerja karena input kurang.

### Gate 0 — buktikan dulu bahwa target MEMANG punya permukaan kontrak
Sebelum FASE 0, lakukan tiga pemeriksaan ini; kalau ketiganya kosong, tulis verdict **"tidak ada permukaan kontrak"** dengan buktinya. Melanjutkan FASE 1–7 di sini hanya menghasilkan temuan karangan.

**Verdict itu BUKAN akhir pekerjaan.** Program wallet/klien (scope = repo aplikasi, kontrak pihak ketiga eksplisit
OOS) tetap punya permukaan "kontrak" yang setara: inti tanda tangan (Rust/WASM), konstruksi transaksi (PCZT/PSBT),
modul voting/oracle. Terjemahkan mandat: "hajar kontrak" → audit inti signing/konstruksi-tx; "hajar web" → permukaan
ekstensi (jembatan pesan, dApp handler). Checklist kelasnya: `security/hajar-web` →
wallet-extension-audit.md (belum dibuat). Pindah ke sana, jangan berhenti di verdict kosong.
1. Teks scope program: apakah menyebut repo kontrak, alamat kontrak, atau nama chain? Program "auth / application logic / misconfigured cloud" bukan program kontrak.
2. `grep -hoE '0x[0-9a-fA-F]{40}'` pada seluruh bundel JS + HTML produksi target. Nol hasil = tidak ada alamat kontrak yang diekspos.
3. Repo publik organisasi: `curl -s https://api.github.com/orgs/<org>/repos?per_page=20` — kalau isinya miner/bot/SDK (bukan kontrak), itu software klien, bukan objek audit.

### Identitas kode ter-deploy (wajib, jangan audit repo HEAD tanpa ini)
```bash
cast storage <proxy> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC  # impl EIP-1967
curl -sL "https://eth.blockscout.com/api/v2/smart-contracts/<impl>" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['name'],d['compiler_version'],d['file_path'])"
```
Blockscout memberi `source_code` + `additional_sources[]` (tulis semuanya ke `recon/deployed/`), lalu bandingkan **sha256 per file** dengan repo. Sourcify sering 404/307 untuk kontrak baru — satu kegagalan bukan bukti "tidak terverifikasi".
Selisih file **bukan otomatis drift**: diff dulu berkas yang mengatur otorisasi (`Agent`, `Upgrade`, `Call`, proof util). Kalau bedanya hanya line-wrap/formatter, tulis "tidak ada drift semantik" dan lanjut audit pada kode ter-deploy.

### Repo bentuk fork/vendored copy: pisahkan kode sendiri vs warisan upstream SEBELUM audit
Kalau repo target ternyata fork/kopi dari proyek lain, cari pin upstream + commit-nya (`UPSTREAM.md`, field repo/version di `Cargo.toml`/`package.json`, git remote, string versi di source), klon upstream di commit yang SAMA, lalu `diff -ru` pohon `src/`. **Diff nol = kode itu pristine upstream → seluruh permukaan audit bergeser ke lapisan integrasi**: modul baru buatan fork, wrapper yang memanggil handle upstream, dan cara konfigurasi/framework dipasang. Jangan bakar putaran mengaudit ulang kode upstream yang sudah matang; diff yang hidup = daftar delta itulah daftar baca wajib pertama. Teknik ini berlaku juga saat scope repo (hajar-web §4c) terbukti fork.

