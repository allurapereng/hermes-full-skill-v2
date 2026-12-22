# Tool panel: SCAN CA → DAFTAR WALLET JAHAT (tombol DM, bukan grup)

Permintaan operator: "gue masukin CA koin, otomatis pembeli ke-1 dan ke-2 masukin ke daftar
wallet jahat — toolnya ada di PANEL TOMBOL di tele pribadi, bukan di grup".

## Rancangan yang dipakai (4 bagian, semuanya di `sniper/panel.py`)

1. **Tombol menu DM**
   ```python
   [{"text": "🔎 Scan CA → List Jahat (pembeli #1 & #2)",
     "callback_data": "jahatca"}],
   ```
   Menu/kendali memang selalu ke DM admin; grup cuma menerima notif — jadi tool ini otomatis
   DM-only tanpa penjagaan tambahan.

2. **Cabang tombol** `elif d == "jahatca":` → nyalakan mode berbatas waktu + kirim instruksi:
   ```python
   self._scanca_sampai = time.time()          # mode aktif 10 menit
   ```
   Mode berbatas waktu itu penting: kalau lupa batal, tombol "Scan CA" bisa membajak ketikan CA
   berikutnya yang niatnya buat BELI manual.

3. **Pencegatan teks** — di `_tangani_teks()`, SEBELUM jalur "tempel CA → beli":
   ```python
   if self._scan_ca_aktif():                  # 10 menit, cek waktu
       _ca0 = re.findall(r"[1-9A-HJ-NP-Za-km-z]{32,44}", txt)
       if _ca0 and int((msg.get("from") or {}).get("id") or 0) == int(self.admin):
           self._scanca_sampai = 0.0          # sekali pakai, langsung mati
           await self.scan_ca_jahat(_ca0[0])
           return
       await self.kirim("⚠️ Mode scan CA aktif — kirim CA-nya, atau « Menu buat batal.")
       return
   ```

4. **Metode `scan_ca_jahat(mint)`** — pakai fungsi yang SAMA dengan gerbang (`o._pembeli_awal`),
   jadi cache + kunci per-koin ikut kepakai (tidak memindai rantai dua kali untuk koin yang sama):
   ```python
   pb   = await o._pembeli_awal(mint)                      # item: {wallet, rank, sig, slot}
   _dua = sorted(pb, key=lambda h: int(h.get("rank") or 99))[:2]
   au[w] = {"sumber": "scan-ca", "koin": mint[:6], "rank": ..., "mint": mint,
            "alasan": f"pembeli #{rank} (scan manual CA)", "waktu": ...}
   json.dump(au, open("data/wallet-jahat-auto.json", "w"), indent=2, ensure_ascii=False)
   os.chmod("data/wallet-jahat-auto.json", 0o600)
   o.jahat.set_daftar(list(o.cfg.get("wallet_jahat") or []) + list(au.keys()))
   ```
   `set_daftar()` bikin gerbang LANGSUNG memakai daftar baru TANPA restart — beda dari penambahan
   manual lewat config yang butuh restart karena dibaca sekali saat boot.
   Balasan ke DM wajib memisahkan **BARU masuk list** vs **sudah ada di list**, plus total daftar.

## Jebakan 1 — id tombol ketelan cabang prefix yang sudah ada

`"scanca"` TIDAK PERNAH sampai ke cabangnya karena `elif d.startswith("scan"):` dicek lebih dulu:
`"scanca".startswith("scan") == True` → yang jalan malah menu "SCAN KOIN BARU".
Gejala di operator: tombol ditekan, bot balas menu lain, mode scan tidak pernah nyala.
Tindakan: pakai id yang tidak berawalan kata yang dipakai cabang lain (`jahatca`), ATAU pindahkan
cabang ke ATAS cabang prefix — jangan dua-duanya setengah. Verifikasi dengan MENDISPATCH id asli,
bukan membaca kode.

## Jebakan 2 — urutan pencegatan (ini bisa bikin CA-nya KEBELI)

Panel lazim mengartikan "teks berisi CA" sebagai perintah BELI MANUAL. Pencegatan scan harus
DUDUK DI DEPAN jalur itu. Buktikan dengan jebakan di tes, bukan dengan mata:
```python
p.beli_paksa = lambda ca: (_ for _ in ()).throw(AssertionError(f"BELI MANUAL KEPICU: {ca[:8]}"))
```
Kalau urutannya salah, tes meledak SEBELUM ada duit keluar.

## Harness uji (`tools/uji_scan_ca.py`)

Panel bisa diuji TANPA menyentuh Telegram dan tanpa orkestrator penuh — `Panel.__init__` tidak
melakukan jaringan/task apa pun (cuma membaca config). Pola:

```python
class O:                       # orkestrator palsu: cuma yang dipakai jalur ini
    def __init__(self):
        self.cfg = json.load(open("config/sniper.json"))
        self.cfg.setdefault("wallet_jahat", [])
        self.jahat = CekJahat(list(self.cfg.get("wallet_jahat") or []))
    async def _pembeli_awal(self, mint):       # beneran panggil rantai
        r = await DT.pembeli_awal(mint, jumlah=10)
        return (r.get("pembeli") or []) if r.get("ok") else None

p = Panel("7600000000:TEST", ADMIN, o, log=print)
p.kirim, p._tulis, p.jawab = spy_kirim, spy_tulis, spy_jawab   # tangkap, jangan kirim
```
Empat hal yang WAJIB dibuktikan:
1. **id tombol dibaca DARI SUMBER MENU**, bukan ditulis di tes — kalau tombol dan handler melenceng,
   tes gagal sendiri:
   ```python
   _src = open("sniper/panel.py").read()
   _i = _src.index("Scan CA → List Jahat")
   _j = _src.index('"callback_data": "', _i)
   cb = _src[_j + len('"callback_data": "'):].split('"', 1)[0]
   await p._tangani_cb({"id": "1", "from": {"id": ADMIN}, "data": cb, "message": {...}})
   ```
2. mode NYALA setelah tombol (`p._scan_ca_aktif() is True`);
3. teks CA → pembeli #1 & #2 muncul di laporan (`W1 in _akhir and W2 in _akhir`) + jumlah wallet
   naik + daftar gate (`o.jahat.daftar`) ikut memanjang + mode mati sendiri;
4. jebakan `beli_paksa` TIDAK meledak.

Hasil live nyata (koin uji `5ovpPWpt…`): pembeli #1 `5XA5e7Q4…` BARU masuk, pembeli #2 `7ZjDDdfM…`
ternyata sudah ada di list dari pantauan otomatis → balasan memisahkan dua status itu; gate 14 → 390.

## Disiplin kebersihan

Entri hasil uji WAJIB dihapus lagi (`sumber == "scan-ca"` → pop) supaya daftar produksi tidak
tercemar wallet koin uji — wallet yang salah masuk daftar = koin bersih diblokir di masa depan.
Snapshot sebelum uji (`cp data/wallet-jahat-auto.json /tmp/…`) plus hapus PER-KUNCI lebih aman
daripada menimpa file: proses hidup juga menulis file yang sama (jebakan dump/panen), jadi menimpa
seluruh file bisa menghapus temuan barunya.
