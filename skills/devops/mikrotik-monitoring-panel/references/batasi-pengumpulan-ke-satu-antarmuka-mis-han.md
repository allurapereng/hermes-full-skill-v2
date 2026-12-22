# Batasi pengumpulan ke SATU antarmuka (mis. hanya OLT)

## Batasi pengumpulan ke SATU antarmuka (mis. hanya OLT)

Permintaan "panel berat, tampilkan hanya interface X saja, yang lain hilangkan dan jangan di-scan"
diselesaikan di **pengumpul**, bukan di CSS: yang tidak diambil tidak dihitung, tidak dikirim, dan tidak
dirender. Pola di `app/kumpul.py`:

```python
ifs = []
for kueri in ("?name=OLT", "?type=bridge"):          # 0,3 dtk per kueri, ~1 baris
    try: ifs += api.jalankan("/interface/print", "=stats=", kueri)
    except Exception: pass
_peta = {}                                             # dedup: pilih baris yang PUNYA stats
for i in ifs:
    if (i.get("name") or "").strip() != "OLT":       # cocok PERSIS, bukan 'contains'
        continue
    lama = _peta.get("OLT")
    if lama is None or (i.get("rx-byte") is not None and lama.get("rx-byte") is None):
        _peta["OLT"] = i
ifs = list(_peta.values())
```

Empat jebakan yang membuat versi pertama tampak gagal padahal cuma salah sasaran:

- **Pencocokan `contains` meloloskan nama lain.** `"olt" in name.lower()` ikut mengambil
  `! OLT 8 PORT UTAMA ether7`; sisa satu baris salah tetap membuat panel terlihat "belum berubah". Pakai
  `== nama` (setelah `.strip()`, karena nama RouterOS sering berakhiran spasi).
- **Dua kueri menghasilkan dua baris kembar.** `?name=X` dan `?type=bridge` bisa sama-sama memuat antarmuka
  yang sama; tanpa dedup panel menampilkan dua entri identik. Simpan di dict per nama.
- **Baris dari kueri `?type=...` bisa tanpa statistik.** Kalau dedup mengambil yang terakhir, `rx-byte` jadi
  `None` dan angka trafik kosong. Utamakan baris yang `rx-byte is not None`.
- **Nama kunci keluaran panel bukan `rx`/`tx`.** Entri `/api/data` memakai `rx_bps`, `tx_bps`, `rx_total`,
  `tx_total`, `sumber`. Mencetak `rx`/`tx` menghasilkan `None` dan mudah disalahartikan sebagai pengumpulan rusak.

Filter harus dipasang **sebelum** loop yang memetakan `ifs` ke `ether[]`, dan bukti sehatnya dari API,
bukan dari tampilan: `curl -s 127.0.0.1:8101/api/data | python3 -c "…"` harus melaporkan jumlah interface = 1
dengan `rx_bps` > 0. Panel menyajikan snapshot siklus terakhir — tunggu satu putaran (±15 dtk) sesudah
`pm2 restart`, jangan menyimpulkan tambalan gagal dari respons pertama.

