# Bentuk panel Telegram model (jawaban "panel tele pribadi")

## Bentuk panel Telegram model (jawaban "panel tele pribadi")
- Panel = bot Telegram sendiri (bukan chat ini). Nama bot + token dibaca dari `data/token_bot.txt` (0600);
  cek dengan `getMe`, jangan menebak dari ingatan.
- Daftar provider hidup di `data/providers.json` (0600). Satu entri:
  `{nama, base_url, api_key, models[], aktif, utama, hanya_uncensored?, uji_timeout_ms?, catatan?}`.
- **Urutan tampil ditentukan larik `URUT` di kode panel**, bukan urutan di JSON: id yang tidak terdaftar di situ
  jatuh ke belakang. Provider baru yang harus menonjol → tambahkan id-nya ke `URUT` (paling depan bila itu permintaan).
- Tombol yang sudah tersedia di panel ini (pakai ulang, jangan bikin baru):
  `t:<id>` nyala/matikan API · `p:<id>` halaman model provider · `g:<id>:<i>` pilih model tertentu ·
  `x:<id>:<hal>` uji satu halaman · `xa:<id>` uji semua · `rinci` rincian token · `muat` kembali/muat ulang.
- Tombol nyala sudah aman: ia MENGUJI model dulu, baru menulis config + restart gateway — jadi provider yang masih
  gagal uji tidak akan mematikan otak yang sedang jalan.
- Mode "dua otak" (permintaan lazim: tampilkan HANYA 2 penyedia dan tombol ON/OFF langsung mengganti model otak)
  punya aturan sendiri di bagian bawah: `## Dua otak — ON/OFF mengganti model otomatis`.

### Prosedur menambah provider (mis. "tampilkan hanya uncensored")
1. Simpan kunci ke `/root/.secrets/<nama>.key` (write-file, bukan argv/heredoc) + `chmod 600`; sarankan rotasi bila
   nilainya datang lewat chat.
2. Panen daftar model: `GET <base>/models` dengan header yang benar, lalu **saring sesuai permintaan** — untuk
   "hanya uncensored", ambil id yang memuat `uncensored`/`heretic`/`dolphin` dan jangan masukkan sisanya.
3. Tulis entri ke `data/providers.json` (cadangkan dulu: `providers.json.bak-<nama>-<stempel>`), termasuk field
   `hanya_uncensored` dan `catatan` berisi status nyata (mis. masih kena spend limit).
4. Tambahkan id ke `URUT` bila perlu; restart proses panel via PID (lihat bawah).
5. Buktikan entri terbaca lewat pustaka panel itu sendiri:
   `node -e "const p=require('./lib/providers'); const v=p.daftar().<id>; console.log(v.nama, v.models.length)"`.
   Bukti dari tampilan Telegram bukan bukti yang bisa dikutip di laporan.

