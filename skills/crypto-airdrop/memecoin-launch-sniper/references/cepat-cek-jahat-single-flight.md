# Percepatan jalur cek wallet jahat (notif SEGERA + notif AMAN)

Keluhan operator: notif `✅ AMAN — TIDAK ADA JEJAK WALLET JAHAT` sudah bagus,
tapi harus **lebih cepat** dan kena **semua** koin (layak beli DAN naik-tidak-layak).

## Akar lambat (terukur sebelum fix)
- `chains/detektif.pembeli_awal` ambil 10 transaksi tertua **satu-satu** +
  `await asyncio.sleep(0.35)` sebelum tiap ambil -> 5-8 detik per panggilan.
- `_pembeli_awal` dipanggil **3 jalur barengan** (pemegang / pembeli / fresh)
  tapi belum ada kunci -> cache kosong di ketiganya -> **3x pindai rantai**
  untuk koin yang sama.
- `chains/fresh.profil` 3 panggilan RPC berurutan + jeda 0,25s dua kali -> ~1,5s/wallet,
  dan `_cekJahatFresh` memprofil pembeli #1/#2 **berurutan** + jeda 0,6s.
- `_notif_aman` memprofil ulang pembeli #2 (padahal jalur fresh baru saja menghitungnya).

## 4 patch (semua TAMPILAN/PERCEPATAN — keputusan beli tidak disentuh)
1. `chains/detektif.pembeli_awal`: 10 transaksi diambil **BARENGAN**
   (`asyncio.Semaphore(4)`), pemrosesan tetap urut tua->baru sehingga
   pembeli #1/#2 yang dihasilkan identik.
2. `orchestrator._pembeli_awal`: **kunci per-koin** (`self._jp_kunci[mint] = asyncio.Lock()`)
   + cek-ulang cache di dalam kunci. Angka acuan utama: koin yang sama
   dilaporkan `pembeli awal` oleh pemegang/pembeli/fresh -> cukup 1x pindai.
3. `chains/fresh.profil`: 3 RPC jalan barengan (`asyncio.gather`) DAN hapus jeda;
   kalau RPC menolak (`sig is None` atau dua token-account gagal) -> tidur 0,5s
   lalu ulangi satu-satu (perilaku lama) sebelum menyatakan `ok=False`.
4. `_cekJahatFresh`: profil kandidat lewat `asyncio.gather` + simpan hasil ke
   `self._js_profil[wallet] = (ts, profil)`; `_notif_aman` memakai cache itu
   (TTL 600s) sebelum memanggil `FR.profil` lagi.

## Bukti (RPC asli, koin asli)
- `tools/uji_kunci_pembeli.py` (penghitung panggilan rantai): 3 panggilan
  barengan -> **rantai dipindai 1x** (dulu 3x), total 0,9s, hasil identik.
- `tools/uji_cepat_aman.py`: `_pembeli_awal` dingin 4,7s -> 1,0-3,2s;
  `profil()` ~1,5s -> 0,1s.
- Log hidup: `[JAHAT-SEGERA] ... kelar 4.8s` (dulu 13,7-22,9s) di koin QL/MOVA/SBASE/TOAD;
  `[FRESH-CEK] ... (0,1-2,2s)`; notif `[AMAN]` terkirim di konteks `layak beli`
  DAN `naik (tidak layak beli)`.

## Pitfall yang ketemu saat kerja
- `read_file`/patch bisa melaporkan `GAGAL` padahal perubahan SUDAH masuk —
  selalu verifikasi dengan `grep`/`sed` sebelum mengulang patch.
- Menaikkan konkurensi RPC memicu penolakan (profil jadi `ok=False`) -> WAJIB
  ada percobaan ulang berurutan sebelum menyimpulkan gagal baca.
- `_pembeli_awal` bernama `_jp_semua`; kunci baru `_jp_kunci`; cache profil `_js_profil`.
