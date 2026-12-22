# Mengubah aturan keluar (TP jual SEMUA, jendela 3 menit, SL −25%)

## Permintaan yang memicu ini

> "ubah setingan bot: untung 50 persen TP semua tanpa menyisakan koin, kalau 3 menit tidak naik ke
> 50 persen jual semua, dan entri loss minus 25 persen stop loss"

Artinya: `tp1_pct=+0.50`, `tp1_frac=1.00` (tanpa sisa), `window_tp1_sec=180`, `sl_pct=−0.25`.

## 1. Angka keluar tinggal di TIGA tempat

Perubahan angka yang cuma menyentuh salah satu tempat akan kelihatan "berhasil" di uji lalu
berperilaku beda di produksi.

| Tempat | Peran | Kalau dilewat |
|---|---|---|
| `config/<bot>.json` | yang dibaca proses HIDUP | setelan operator tidak berlaku |
| blok default di orkestrator | dipakai kalau kunci config hilang | bot balik ke angka lama diam-diam |
| `RULE` di modul posisi | jatuhan untuk skrip/uji | uji berbohong: lulus pakai angka lama |

## 2. Jebakan `tp1_frac = 1.0` (paling mudah terlewat)

Penangan aksi `TP1` lazimnya begini:

```python
if aksi == "TP1":
    p.tp1_done = True
    self.book.save()
    return          # posisi tetap TERBUKA
```

Benar saat `tp1_frac = 0.5` (masih ada sisa yang dikejar TP2/jendela). **Salah** saat `tp1_frac = 1.0`:
kontrak sudah habis dijual tapi posisi masih berstatus TERBUKA dengan `remaining_raw = 0`, lalu
memunculkan aksi jual-sisa di posisi kosong.

Perbaikan — tutup posisi saat fraksinya penuh:

```python
if aksi == "TP1":
    p.tp1_done = True
    if fraksi >= 1.0:
        self.book.save()
        await self._tutup(p, "TP1-SEMUA", p.pnl_sol(0.0))
        return
    self.book.save()
    return
```

## 3. Pastikan cuma ada SATU mesin keluar yang hidup

Template bot sering meninggalkan modul mesin lama (mis. `engine.py`) yang **sudah tidak diimpor**
orkestrator. Cek dulu:

```bash
grep -n "import engine\|from .engine\|from .core" sniper/orchestrator.py
```

Kalau impornya ke `core.positions`, maka jalur keluarnya `RULE` + penangan aksi di orkestrator, dan
modul lama itu cuma sisa — jangan buang waktu mengubahnya, tapi jangan pula menyimpulkan ada dua
mesin yang bentrok.

## 4. Uji deterministik — tanpa nunggu pasar

Suntik umur + PnL buatan ke fungsi keputusan, cetak putusannya:

| Kasus | Harap |
|---|---|
| −24,9% umur 30s | tahan |
| −25,0% umur 30s | SL jual 100% |
| +49,9% umur 40s | tahan |
| +50,0% umur 40s | TP1 jual 100% (tanpa sisa) |
| +200% umur 40s | tetap jual 100% (bukan "sisa dikejar") |
| +10% umur 179s | tahan |
| +10% umur 180s | JENDELA jual 100% |
| −30% umur 175s | SL (SL diprioritaskan di atas jendela) |

Baca nilai dari `config/<bot>.json` di dalam ujinya, jangan menulis ulang angkanya — supaya uji ikut
membuktikan file config-nya benar, bukan cuma logikanya.

**Batas float:** nilai PnL yang PAS di ambang (−25,000000%) bisa tidak memicu `pct <= sl_pct` karena
representasi biner (−24,9999999…). Di pasar nyata tidak relevan, tapi uji batas sebaiknya pakai
−25,01% supaya hasilnya tidak menipu.

## 5. Label harus ikut berubah sendiri

TP1-jual-100% membuat baris "TP2 +50% → jual sisa" jadi omong kosong. Bikin label turunan config:
kalau `tp1_frac >= 1.0` tampilkan bentuk ringkas (`take-profit : +50% → jual SEMUA (tanpa sisa koin)`),
kalau operator balik ke jual separuh label panjang otomatis muncul lagi. Perlakuan sama untuk baris
"rencana" di notif beli. Buktikan dengan **merender fungsi panel yang asli** (panggil `setelan()`),
bukan menyalin teksnya ke skrip uji.

## 6. Bukti live yang harus ada sebelum melapor

1. banner boot proses hidup memuat angka baru (`SL -25% | TP1 +50% jual 100% | jendela TP1: 3 menit`);
2. `grep -c` galat pasca-restart = 0;
3. status PM2 proses = `online`;
4. posisi terbuka tidak menyisakan "0 koin" (cek `data/positions.json`).
