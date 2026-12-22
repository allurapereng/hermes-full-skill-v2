# Antrean notif beku: Telegram flood-ban + rate cap

Gejala: notif sniper baru nongol JAM-an kemudian, "bot telat kasih notif",
padahal pipeline scan-nya cepat.

## Diagnosis

Cari di log: `kena batas Telegram — tunggu Ns lalu ULANG`.
Nilai `retry_after` yang BESAR dan TURUN perlahan (mis. 21879s lalu 8042s
empat jam kemudian) = satu ban panjang yang sedang menghitung mundur,
BUKAN throttling biasa.

Hitung pemicunya - jumlah notif per MENIT dari log:

```python
per_min = collections.Counter()   # key = 'YYYY-MM-DD HH:MM'
... count baris '[LAYAK] notif', '[NAIK] notif', '[JOS] notif', JAHAT-* ...
print(per_min.most_common(10))
```

Kasus nyata: puncak **38 notif/menit** (batas wajar grup Telegram ~20/menit)
-> Telegram kasih `retry_after: 21879` (~6 jam). 407 kejadian flood di log.

## Dua kesalahan penanganan yang memperburuk

1. **Nembak ulang tiap 30 detik** sambil ban aktif. Tiap percobaan dibalas sisa
   bantasan, dan hammering bikin ban molor. Yang benar: baca `retry_after`,
   simpan batas waktu, lalu DIAM (satu sleep panjang) sampai lewat.
2. **Tidak ada cap laju.** Worker mengirim secepat antrean mengisi, jadi burst
trafik langsung menabrak batas.

## Perbaikan (pola yang dipakai, sudah terbukti)

```python
# __init__
_cfg = cfg or {}
_b0 = _cfg.get("notif_maks_per_menit")
if _b0 is None:
    _b0 = _cfg.get("notif_maks_per_minit")   # ejaan lain yang beredar
self._batas_notif_menit = 12 if _b0 is None else int(_b0)   # 0 = TANPA BATAS
self._notif_jejak = []      # stempel waktu 60 detik terakhir
self._flood_sampai = 0.0    # epoch: antrean diam sampai sini

async def _jaga_laju(self):          # token-bucket 60 detik
    if self._batas_notif_menit <= 0:
        return                       # pelonggaran operator: jangan tahan
    j = self._notif_jejak; now = time.time()
    while j and now - j[0] > 60: j.pop(0)
    if len(j) >= self._batas_notif_menit:
        await asyncio.sleep(min(60 - (now - j[0]) + 0.1, 30))
    j.append(time.time())

# kepala worker - CEK SEBELUM ambil pesan dari antrean
while not stop:
    sisa = self._flood_sampai - time.time()
    if sisa > 0:
        await asyncio.sleep(min(sisa, 300) + 0.5); continue
    await self._jaga_laju()
    it = await self._nq.get()

# cabang kena batas
self._flood_sampai = max(self._flood_sampai, time.time() + tunggu)
_coba -= 1                  # bukan gagal kirim, jangan dihitung
await asyncio.sleep(min(tunggu, 240) + 0.5); continue
```

Tambahan: antrean besar (ban panjang mengantre ratusan pesan), dan `put_nowait`
+ fallback kirim langsung supaya enqueue TIDAK pernah memblok scanner.
Enqueue lewat `put_nowait` wajib: kalau pakai `await put()` dan antrean penuh,
scanner ikut macet selama ban.

**JANGAN pernah pakai `or <default>` pada setelan angka/bool.** `0` adalah nilai
SAH yang berarti "tanpa batas"/"mati"; `0 or 12` = 12 -> pelonggaran tidak pernah
berlaku dan gejalanya menyesatkan (kode kelihatan tidak menghormati config).
Pola aman: `x if x is None else int(x)`.

## Diagnosa "grup sepi" — pisahkan 4 hal ini, jangan campur

Urutkan begini, satu langkah satu bukti:

1. **Telinga (pengumpan data) hidup?** Hitung baris per telinga dari log: pesan
   masuk, koin dibuat, jumlah error, jumlah kena-429. `0 error` di semua telinga =
   pengumpan sehat, sepi bukan dari sini.
2. **Notif DIBUAT vs TERKIRIM.** Hitung `[LAYAK] notif` (masuk antrean) dan baris
   bukti kirim dalam jendela yang sama. Kasus nyata: 12 notif dibuat dalam 20 menit,
   **0 sampai grup** -> masalahnya di tahap KIRIM, bukan di scan.
3. **Ada pembekuan/penghambat?** Cari `kena batas Telegram`, `laju penuh`,
   `BUANG notif basi`, `antrean penuh`. Ketiganya penghambat yang berbeda dan
   sering diperparah bug setelan sendiri (lihat `or` di atas).
4. **Chat-nya benar-benar hidup?** Kirim SATU pesan uji lewat jalur kirim yang
   sama, lihat `message_id` yang dibalas. Ini memisahkan "bot tidak bisa kirim"
   dari "tidak ada yang perlu dikirim".

## Bukti kirim wajib ada

Baris log saat notif DIBUAT hanya menandai **masuk antrean** — bukan terkirim.
Tambah satu baris di jalur SUKSES (setelah respons `ok`) plus penghitung:

```python
if j.get("ok"):
    self._nq_ok["kirim"] += 1
    self.log(f"[notif] TERKIRIM ke grup (total {self._nq_ok['kirim']}) — {teks[:70]}")
    break
```

Tanpa ini, "notif terkirim" tidak bisa dibuktikan dan klaim ke operator jadi kosong.

## Klien HTTP dipakai-ulang (keep-alive)

Membuat `httpx.AsyncClient` baru tiap kirim = bayar handshake TLS ulang. Terukur:
**~1,1 detik per notif**, dan koneksi PERTAMA bisa ~21 detik. Pakai satu klien
seumur proses:

```python
def _http_klien(self):
    if getattr(self, "_hc", None) is None:
        self._hc = httpx.AsyncClient(
            timeout=35,
            limits=httpx.Limits(max_keepalive_connections=8, max_connections=16))
    return self._hc
```

Hasil: 0,51 detik panggilan pertama, **0,16 detik** berikutnya (4 panggilan = 0,99 detik).

## Notif gambar = pemberat + pemicu hukuman flood

`sendPhoto` mengunggah file: antrean lebih berat dan hukuman flood Telegram jauh
lebih galak. Matikan sebagai SAKLAR di KEPALA fungsi kirim (satu choke point),
bukan di tiap pemanggil:

```python
if foto and not getattr(self, "_gambar_aktif", False):
    foto = None          # pemanggil tetap boleh kirim foto, yang keluar teks
```

## Kuota dihitung per CHAT — ganti bot ID tidak menambah jatah

Batas kirim Telegram berlaku per-bot DAN per-chat. Bot BARU yang mengirim ke grup
yang SAMA memakai jatah grup itu juga: efek nyatanya cuma mereset penalti flood
lama (bagus sebentar, kambuh kalau lajunya tetap tinggi). Kapasitas bertambah hanya
dengan **chat baru**:

- pindah notif ke CHANNEL (limit jauh lebih longgar, 1 bot cukup) — paling efektif;
- atau 2 bot + 2 grup (tiap chat punya jatah sendiri);
- atau mode ringkas (satu pesan berkala berisi beberapa koin).

Sampaikan ini SEBELUM operator menempuh jalur ganti-bot, jangan sesudah.

## Satu koin = SATU notif

Notif terpisah seperti "INDIKASI RUG" di samping notif "LAYAK BELI" untuk koin yang
sama = dobel dan bikin laju naik tanpa nilai. Matikan varian kedua di sumbernya
(`_catat_rug`: tetap CATAT, jangan KIRIM) dan tempelkan statusnya (tanda anti-rug,
hasil anti-rug per jalur) ke dalam notif tunggal itu.

## Harness verifikasi setelan notif

`scripts/uji_notif_nyala.py` — bangun objek panel ASLI dengan config asli +
orkestrator palsu yang cuma punya `.cfg`, lalu:

- cetak nilai EFEKTIF (`batas laju`, `gambar aktif`, TTL, batas antrean) — bukan isi filenya;
- simulasikan notif basi (umur > TTL) untuk membuktikan tidak dibuang;
- kirim SATU pesan lewat jalur kirim asli (antrean kosong = jalur langsung) supaya
  setelan + jalur ke grup terbukti hidup dalam satu kali jalan.

Ini yang menangkap bug kunci-config dan bug `or` yang tidak kelihatan dari membaca
file: `batas laju: 12 (MASIH DIBATASI!)` padahal config menulis 0.
