# Diagnosa "pelanggan tidak bisa konek" & bukti setelan tidak berubah

Dipakai saat operator melaporkan keluhan massal ("banyak PPPoE tidak mau konek padahal redaman bagus") atau
bertanya **"adakah setelan yang diubah?"**. Jangan menjawab dari opini: ukur dulu, buktikan perubahan dengan
DIFF terhadap snapshot, baru tentukan sisi yang bermasalah.

## 1. Ukur kondisi nyata sebelum berpendapat

Satu skrip, **koneksi baru per menu** (lihat pitfall socket di SKILL.md):

- **Rasio konek** = `/ppp/active/print` vs `/ppp/secret/print`. 334 aktif dari 343 secret = 97% → sehat;
  turun ratusan = insiden nyata. Kirim angkanya, bukan kesan.
- **Riwayat, bukan potret**: `data/bw-log-YYYY-MM-DD.csv` sudah memuat kolom `ppp_aktif` tiap 5 menit —
  bandingkan jam yang sama dengan hari sebelumnya. Ini pembanding paling adil dan tidak menambah beban router.
- **Sebaran umur sesi**: parse `uptime` tiap baris aktif. Banyak sesi <30 mnt = gelombang putus-nyambung;
  semua sesi tua mendekati uptime router = tidak ada masalah massal, keluhan datang dari sebagian pelanggan.
- **Pool**: `/ip/pool/used/print ?pool=<nama>` dibanding besar range — pool habis membuat pelanggan gagal
  dapat IP walau autentikasinya benar.
- **Antarmuka PPPoE** (`/interface/print`): `rx-error`/`tx-error`/`drop` harus 0 pada jalur uplink & vlan-pppoe;
  jangan menyimpulkan masalah link tanpa angka ini.

## 2. "Ada/tidak ada yang berubah" = DIFF, bukan ingatan

Simpan snapshot berkala (mis. `data/snap-ccr-lengkap.json`) berisi: `pppoe_server`, profil PPP, `ppp aaa`,
jumlah firewall filter / mangle / nat, pool, jumlah queue simple. Saat ditanya soal perubahan, **cetak nilai lama
berdampingan dengan nilai baru** untuk: 12 server PPPoE (service-name, interface, authentication,
keepalive-timeout, default-profile), profil yang benar-benar dipakai pelanggan beserta `rate-limit`-nya,
`use-radius`/`accounting`, jumlah rule, dan pemakaian pool. Menjawab "tidak ada yang berubah" tanpa diff adalah
klaim tanpa bukti — dan operator memang sedang mencari siapa yang mengubah.

## 3. Tentukan sisi yang bermasalah dari tanda tangan log

Ambil `/log/print` (buffer ±1000 baris), saring topik `pppoe,ppp`:

- `terminating... - peer is not responding` → router sehat, **perangkat pelanggan** yang tidak membalas
  (ONU/adaptor/power). `keepalive-timeout` 10–11 dtk memutus sesi yang diam begitu saja.
- Nama pelanggan **tidak muncul sama sekali** saat dia mengeluh → tidak ada usaha PPPoE yang sampai ke router
  (kabel/ONT mati, atau VLAN/OLT salah) — bukan penolakan autentikasi.
- `authentication failed` / pesan kredensial → nama secret/sandi salah, bukan masalah link.
- `could not add queue` atau pesan rate-limit → kegagalan penulisan queue, tidak memutus autentikasi.
- Lengkapi bukti per pelanggan dari `/ppp/secret/print`: `last-logged-out` + `last-caller-id` (**MAC**) sehingga
  operator bisa mengecek ONU di lapangan, bukan cuma nama.
- **Bukti terkuat "router melayani":** cari pasangan untuk nama yang SAMA — `<nama>: terminating…` lalu
  `<nama>: authenticated` — dan hitung selang waktunya. Pelanggan yang perangkatnya kembali konek dalam hitungan
  detik (terukur 1 dtk dan 19 dtk) membuktikan tidak ada setelan yang menahan; angka ini yang dipakai membantah
  tuduhan "setelan berubah", bukan argumen.
- **Cek sesi nyangkut (zombie):** bandingkan `/interface/print` (type `pppoe-in`) dengan `/ppp/active/print`.
  Jumlah sama (mis. 331 = 331) = router sudah bersih untuk semua pelanggan yang putus; kalau ada antarmuka PPPoE
  tanpa sesi, itulah yang menghalangi login baru dan bisa langsung dibereskan. Zombie 0 juga menjelaskan kenapa
  "sesi lama masih nyangkut" bukan penyebabnya.
- **Jenis putus menentukan pemulihan:** putus RAPI (`terminating…` tanpa `peer is not responding`, mis. perangkat
  di-restart sendiri) hampir selalu kembali dalam detik; putus MENDADAK (`peer is not responding`, power dicabut
  atau perangkat hang) sering tidak kembali sampai ONU-nya dibereskan. Kelompokkan keluhan ke dua jenis ini.

## 4. Bentuk laporan yang diterima operator

- Angka rasio konek + rentang jam, lalu satu baris per komponen yang dibandingkan dengan snapshot ("35 rule,
  sama dengan snapshot"; "pool 309/1.012"; "vlan100-pppoe 0 error/drop").
- Daftar pelanggan mati + jam terakhir + MAC, dengan pemisahan tegas: masalah **sisi perangkat pelanggan**
  vs **sisi router**.
- **Sebut apa yang agen sendiri pernah tambahkan** di router itu dan statusnya (dipakai berapa pelanggan),
  lalu tawarkan pembersihan bila menganggur — transparansi ini yang menutup pertanyaan "ada yang diubah?".

## 6. Pola area: per-ONU atau port PON/OLT yang padam?

Kelompokkan nama secret per **dusun/area** (prefix sebelum `-`) dan hitung rasio konek tiap kelompok. Kalau
mayoritas pelanggan di dusun yang sama tetap konek (terukur pakel 39/44, ngelengki 21/25) sementara beberapa
mati, masalahnya **per-ONU**; kalau satu kelompok habis-habisan, baru curigai jalur PON/OLT. Pola ini mencegah
kunjungan teknisi yang salah alamat — dan mudah dibaca operator karena nama user sudah memuat nama dusun.

## 7. Batas alat karena izin API read-only

User API panel biasanya hanya `read`+`api`: perintah menulis (`/tool/sniffer/*`, `/system/logging/*`, `set`)
balas `not enough permissions (9)` dan **koneksi menjadi kotor sesudahnya** (buka koneksi baru untuk perintah
berikutnya). Jangan mengubah izin user di router produksi, dan jangan melaporkan "alat rusak" — catat batasnya
apa adanya ("apakah paket PADI sampai ke router tidak bisa dipastikan dari sisi ini; perlu cek OLT") lalu pakai
bukti pengganti: log, counter antarmuka, rasio sesi, dan pasangan putus→konek.

## 8. DIFF snapshot: jangan tertipu field kosong

Snapshot lama sering diambil dengan `.proplist` terbatas sehingga field yang tidak ikut terambil tampil `None`,
dan DIFF memunculkan "perubahan" palsu (`{'one-session-per-host': (None, 'true')}`). Aturan: hanya simpulkan
perubahan dari field yang tercatat di KEDUA sisi; kalau satu sisi `None`, tulis "tidak tercatat di snapshot lama",
bukan "berubah". Snapshot baru wajib diambil tanpa argumen field supaya DIFF berikutnya bersih.

## 5. Petunjuk murah yang sering menyelamatkan

- `system,error,critical login failure for user X from <IP> via api` = ada yang mencoba API dengan kredensial
  salah. Kalau IP-nya internal (mis. `192.168.38.1`), itu bot/aplikasi lain milik operator sendiri.
- Isi buffer log hanya mencakup beberapa jam terakhir — jangan mengklaim "tidak ada error sejak minggu lalu"
  dari satu bacaan kali ini; sebut rentang waktu yang benar-benar tercakup.
- Uji dampak sebelum menyalahkan setelan: kalau rasio konek tinggi dan log hanya berisi `peer is not responding`,
  menambal profil/queue tidak akan menyelesaikan keluhan siapa pun.
