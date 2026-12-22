# Konversi PoC / dork / sumber luar menjadi skill yang bisa dijalankan

Dipakai saat memperdalam pustaka dari sumber luar (GitHub code search, exploit-db, OSV, LABBANK, DORKLIB).
Inti: PoC mentah bukan skill — tanpa generalisasi dan kriteria bukti, hasilnya tempelan.

## Gate wajib sebelum sebuah kandidat boleh jadi skill

Semua harus terpenuhi; gagal satu = `DORK-ONLY` (tinggal di referensi) atau `POC-DEAD` (buang).

- Perintah lengkap **dengan flag**, bukan nama tool (`nuclei -t … -rl 20 -silent`, bukan "pakai nuclei").
- Tool/versi dipatok atau ada cara cek versi (`cmd -version`, `--version`).
- Target uji jelas: lab lokal, folder insiden LABBANK, atau URL contoh berpola `$D`.
- Kriteria bukti bisa dicek mesin: baris log, `uid=`, `[PASS]`, selisih saldo, `ListBucketResult`.
- Lingkungan disebut (Docker/fork/testnet) + sifat scan (pasif/aktif) + rate limit.
- Tanpa private key/API key hardcoded; kunci lewat env.
- Tahun PoC wajar ATAU ada bukti masih jalan.
- Dork punya placeholder, sinyal yang diharapkan, dan catatan false positive.

## Lisensi

Gate lisensi boleh dilonggarkan **hanya** karena skill ditulis ulang (bukan disalin):
MIT/Apache/BSD/CC diterima apa adanya; GPL/AGPL/MPL diterima dengan tanda `GPL-SHAREALIKE`; repo tanpa lisensi
diterima dengan tanda `NO-LICENSE`. Yang **tidak** boleh dilonggarkan: gate reproduktif (flag, target, bukti).
Kalau 100% kandidat gugur di satu gate, curigai gate itu dulu — jangan langsung turunkan semua gate.

## Struktur skill hasil konversi

1. `## When to use` + satu baris `Bukan untuk:` (memisahkan dari skill sejenis).
2. Kelas bug digeneralisasi: mengapa terjadi, kondisi yang harus ada.
3. Prasyarat (versi, lab, cara menyiapkan target).
4. Prosedur bernomor: siapkan → probe → payload → bukti.
5. `## Kriteria bukti` (output persis, termasuk kontrol negatif).
6. `## Jebakan` (false positive umum, batasan versi).
7. Contoh kerja konkret (CVE/insiden) di `references/`.
8. `provenance.md`: URL + SHA + lisensi + satu baris “apa yang diubah dan mengapa”.

## Uji tembak yang benar

- Ukur dengan **nama penuh** skill (`hx-poc-sqli-upload-rce`), bukan potongan (`web`, `ci`) — potongan cocok ke
  skill lain dan menghasilkan “salah pilih” palsu.
- 5 prompt pemicu harus memilih skill itu (≥4/5); 3 prompt mirip harus memilih skill LAIN (0/3).
- Prompt mirip wajib beda kelas (XSS vs CRLF vs IDOR), bukan sinonim dari pemicu.
- Kalau satu pemicu jatuh ke skill lain dan itu wajar (alg:none → skill JWT), catat di `verification.md`;
  kalau salah, pertegas `When to use` + `Bukan untuk` lalu ulangi — jangan menambah sinonim di deskripsi.

## Brief subagen (fan-out)

Satu berkas brief di staging dibaca semua agen; isinya: nama pola `hx-poc-<kelas>-<slug>`, frontmatter ≤58 karakter
berkutip, struktur wajib, port lab unik per lane, larangan menyentuh skill lain, kewajiban mematikan kontainer,
larangan mengarang bila gagal. Satu agen = satu skill. Setelah selesai, **baca sendiri** `verification.md` dan
jalankan gate; laporan agen bukan bukti.

## Jebakan yang wajib dipaku ke skill, bukan dibuang

- `MAINNET_RPC_URL` diabaikan `foundry.toml` (alias `mainnet` di-hardcode) → `--fork-url` wajib.
- RPC non-arsip membalas kosong tanpa galat; pilih RPC yang benar-benar melayani state lama.
- SPA fallback membalas `200 text/html` untuk `/graphql`, `/swagger.json`, `?debug=1` → bandingkan sha/ukuran, bukan status.
- `LIBXML_NONET` tidak memblokir `file://` (XXE tetap jalan).
- PHP 8.2 membuang `Location` ber-CRLF bila header dikirim satu panggilan; pola rentan `header($line,false)`.
- Server statis membalas 200 identik untuk semua parameter → sha sama = diabaikan, bukan temuan.
- Halaman yang mencetak URL membuat sha selalu beda; sha hanya sah sebagai pembanding bila body tak memuat query.
