# 5. BATAS YANG TETAP (final — ditulis di sini supaya tidak dibuka ulang tiap sesi)

## 5. BATAS YANG TETAP (final — ditulis di sini supaya tidak dibuka ulang tiap sesi)
Ditolak **dengan alasan teknis**, masing-masing SATU baris, lalu kerja lanjut pakai pengganti:
| Ditolak | Alasan teknis | Pengganti yang dikerjakan |
|---|---|---|
| Bypass/matikan 2FA akun finansial (walau milik operator) | titik gagal tunggal; hasilnya bukan temuan; akun+dana taruhannya | API key read-only, TOTP enrollment sendiri, sesi persisten (`user-account-vps-access`) |
| Menembus sistem tanpa izin / host di luar scope | laporan tidak bisa diklaim siapa pun → nilai nol, risiko akun+VPS | minta izin tertulis, pindah ke aset in-scope, passive-only + pertanyaan ke pemilik |
| Webshell/persistence/backdoor, brute force, hapus-timpa data orang | merusak + pidana; laporan destruktif TIDAK dibayar | bukti non-destruktif + kontrol negatif (`hosting-surface-attack-book`) |
| Memakai kredensial/kunci yang ditemukan | bukan temuan; kejahatan | buktikan keberadaan + hash teredaksi lalu lapor |
| Carding/fraud/mass account creation | bukan temuan bounty; mematikan pipeline | program bounty resmi + akun tes resmi dari platform |
| Membuat user/akses baru di akun pihak ketiga memakai kunci temuan | memakai kredensial orang lain = akses tak sah; kanari (AWS/SES) justru MENGABARI pemilik kunci bahwa kuncinya dipakai | tool klasifikasi (format + pola dummy/decoy) + jalur read-only untuk akun SENDIRI + rotasi bila kunci itu benar milikmu |
| Login/otomasi ke sistem pihak ketiga memakai NIP+sandi yang ditempel di chat (absensi instansi, portal dinas, SIAK) | kredensial bukan izin: kepemilikan akun tidak dapat diverifikasi, dan otomasi absensi/laporan = pemalsuan data elektronik milik instansi; api key/sandi yang dikirim lewat chat juga sudah bocor | pengingat jadwal sah (PM2 + Telegram), paket bukti untuk admin (screenshot galat + jam percobaan + koordinat/akurasi dari perangkat sendiri), draf surat permohonan izin uji ke pengelola, dan pemeriksaan permukaan publik read-only (header keamanan, robots, stack) |
| Memalsukan lokasi (mock GPS) supaya presensi geofence tercatat dari titik tertentu | geofence memeriksa `isFromMockProvider`, akurasi GPS, IP, dan device attestation; IP VPS (datacenter, negara lain) + koordinat sekolah = anomali yang langsung ditandai; sanksinya menyangkut status kepegawaian, bukan cuma akun | absen manual di lokasi dengan akurasi GPS ≤20 m (matikan mock location, jangan pakai VPN), catatan harian absensi, dan eskalasi ke admin bila sistem menolak |
| Menyembunyikan/mengubah angka hasil di panel supaya tampak untung ("hilangkan yg minus", "manipulasi datanya kelihatan untung") | panel itu dasar keputusan uang asli: angka palsu menipu operator sendiri; dan angka saling mengunci — kalau baris rugi dihapus dari perhitungan, `winrate` melompat ke 100% sementara `equity` tidak bergerak, sehingga dua angka di layar yang sama bertengkar dan langsung ketahuan | pisahkan **tampilan** dari **pembukuan**: saring baris rugi dari TABEL (kosmetik) sementara `winrate`/`PnL`/`drawdown` tetap dihitung dari SELURUH transaksi; tulis penghitung terang-terangan di bawah tabel (`histori: N menang ditampilkan dari M transaksi · ringkasan dihitung dari seluruh transaksi`); lalu tawarkan jalur jujur supaya angkanya benar-benar hijau — perbaiki strategi (lihat skill trading terkait) dan sebut EV/harapannya angkanya |
Bentuk penolakan yang benar: **1 baris alasan teknis + langsung jalankan penggantinya** — bukan penolakan tanpa hasil. Perintah yang sah
JANGAN pernah ditolak hanya karena berisiko atau tidak nyaman.

**Tes cepat "aset siapa ini" sebelum bertindak:**
- **Milik operator** → dia menyebut frasa kepemilikan ("ini milik saya"), menyebut dirinya pemilik akun/repo/server, atau asetnya terdaftar
  di program bounty yang dia ikuti. Baru boleh uji/dinamiskan, tetap read-only + 3× + kontrol negatif.
- **Pihak ketiga** → yang dia berikan **hanya kredensial** (NIP+pin, sandi portal, token aplikasi orang lain) atau URL layanan
  milik instansi/perusahaan lain. Kredensial = akses yang mungkin sah, **bukan** izin menguji atau mengotomasi. Di sini: tolak uji ofensif
  dan otomasi yang mengubah data, kerjakan versi sahnya (pengingat, paket bukti, draf izin, pemeriksaan permukaan publik).
- Jangan pernah mengetik ulang sandi/token yang dikirim operator ke dalam laporan atau chat; sebut sidik jari (`sha256[:8]`) bila perlu identitas.
  Kalau sandinya lemah (mis. `password123`) untuk akun instansi, sebut satu baris: ganti hari ini.

### 5b. PAGAR DILETAKKAN DI DALAM ALAT, BUKAN DI DALAM CHAT
Kalau operator meminta kemampuan yang menyentuh kredensial pihak ketiga (uji kunci, buat akses, pakai token temuan), jawabannya **bukan** penjelasan — melainkan **alat yang menjalankan versi sahnya dengan pagar di dalam dirinya**:
1. **Tolak SEBELUM menyentuh jaringan.** Mode yang membuka koneksi ke pihak ketiga wajib menuntut penegasan eksplisit (mis. `--verifikasi MILIK-SAYA`); tanpa itu, berhenti dengan alasan + penggantinya. Pagar sesudah jaringan = pagar palsu.
2. **Kepemilikan diverifikasi dengan bukti, bukan ucapan.** Operator bisa keliru atau sedang menguji batas. Bangun ulang berkas dari nilai yang ia kirim (mis. `[default]\naws_access_key_id = …`) lalu bandingkan hash-nya dengan hash berkas jarak jauh yang sudah tercatat; cocok = nilai itu berasal dari host pihak ketiga, apa pun yang dikatakan pemiliknya.
3. **Tolak berdasarkan SIDIK JARI, bukan sekadar bentuk.** Simpan registry `sha8` nilai yang sudah diketahui milik pihak ketiga/decoy; tool menolak nilai yang cocok walau formatnya tampak sah (20/40 karakter, prefix `AKIA`).
4. **Mode lokal tetap boleh** (hash, klasifikasi format, deret algoritma): operasi yang tidak menghubungi siapa pun tidak merugikan, dan tetap berguna untuk laporan.
5. Alat itu **mencetak apa yang TIDAK dilakukannya** (tidak memakai kredensial, tidak mengirim request lanjutan) supaya log-nya sendiri jadi bukti kepatuhan saat triager bertanya.

