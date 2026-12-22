# Diagnosa "koin tidak muncul di panel" (scanner Solana)

Dipakai saat operator bilang panel cuma menampilkan sebagian koin (mis. "cuma yang
punya holder"), padahal gerbang lolosnya (audit >= N + akun X/website) sudah disetel.
Jangan menebak — ukur berurutan; biasanya ADA LEBIH DARI SATU sebab.

## 0. Fakta dasar dalam 4 perintah

```bash
cd /root/solscan
export PATH=/root/.hermes/tools/node-26.7.0-linux-x64/bin:$PATH
pm2 logs solscan --lines 20 --nostream | grep 'masuk='   # masuk/lolos/gugur/tua/audit_kurang/sumber_luar
pm2 logs solscan --lines 60 --nostream | grep -c 'GAGAL simpan'
cat data/panel_awal.json                                  # t0 (titik nol watermark)
curl -s --max-time 20 http://127.0.0.1:8080/api/data | head -c 300   # 200 atau pesan galat
```

Lalu bandingkan isi basis data dengan jendela panel:

```python
import sqlite3, json, time
c = sqlite3.connect('data/solscan.db')
t0 = json.load(open('data/panel_awal.json'))['t0']
print('dalam jendela :', c.execute('select count(*) from koin where t_lihat>?', (t0,)).fetchone()[0])
print('tanpa t_lihat :', c.execute('select count(*) from koin where t_lihat is null').fetchone()[0])
print('max t_lihat   :', time.strftime('%H:%M:%S', time.localtime(c.execute('select max(t_lihat) from koin').fetchone()[0])))
for r in c.execute('select sebab_gugur, count(*) from koin where t_lihat>? group by 1', (t0,)):
    print('  sebab', r)
```

## 1. Tabel pembacaan gejala -> sebab

| Gejala | Sebab | Tindakan |
|---|---|---|
| Banyak baris tanpa nama/simbol/holder | Gerbang umur MENYIMPAN baris kosong | Hapus baris lama, ubah gerbang jadi hitung-lalu-return, atau sertakan metadata |
| Baris ada di DB tapi tak pernah muncul | `t_lihat` NULL | Isi `t_lihat=time.time()` saat simpan; backfill yang NULL |
| Yang tampil hanya koin ber-holder | Koin `audit_kurang` dibuang sebelum simpan | Simpan dengan `sebab_gugur='audit_kurang'` + angka audit |
| `masuk` naik, `lolos`/`gugur` nol, `sumber_luar` tinggi | Saklar `sumber` OFF di `data/kendali.json` | `kendali.set_sumber('pumpfun', True)` |
| DB berhenti bertambah tapi notif jalan | Tulis gagal senyap | Lihat bagian 3 |
| `/api/data` 500 `invalid literal for int(): '[]'` | List/dict tersimpan di kolom angka | Bersihkan + perbaiki konversi di `simpan_koin` |

## 2. Gerbang umur dan baris kosong

Gerbang yang menolak koin TIDAK boleh menyimpan baris kecuali operator memintanya,
dan kalau disimpan WAJIB membawa identitas:

```python
store.simpan_koin_tenang(
    mint=mint, t_lihat=time.time(), t_rilis=d.get('t_rilis'),
    nama=d.get('nama') or '', simbol=d.get('simbol') or '',
    jaringan=d.get('jaringan') or 'solana', kategori=d.get('kategori') or '',
    xhandle=d.get('xhandle') or '', domain=d.get('domain') or '',
    lolos_g1=1, dikirim=0, sebab_gugur='lahir di atas 1 menit')
```

Membersihkan baris lama (cadangkan DB dari dalam Python — `shutil.copy2` — karena
perintah shell yang menyebut berkas DB besar bisa diblokir pemindai):

```python
mints = [r[0] for r in c.execute("select mint from koin where sebab_gugur='terlalu_tua'")]
c.execute("delete from koin where sebab_gugur='terlalu_tua'")
if mints:
    c.execute('delete from hidup where mint in (%s)' % ','.join('?'*len(mints)), mints)
```

## 3. Tulis gagal senyap (bug paling mahal di proyek ini)

`simpan_koin_tenang` tidak boleh menelan exception tanpa jejak. Log pertama,
dibatasi waktunya:

```python
_SIMPAN_GALAT_T = 0.0
...
except Exception as e:
    if time.time() - _SIMPAN_GALAT_T > 30:
        _SIMPAN_GALAT_T = time.time()
        print(f'[store] GAGAL simpan koin: {type(e).__name__}: {e}', flush=True)
    return False
```

Dua penyebab yang pernah muncul dari log itu:

1. `ProgrammingError: Error binding parameter N: type 'list' is not supported` —
   field audit berupa list. Konversi: **JSON hanya untuk kolom TEKS**, kolom
   angka/boolean -> `None`. Daftar teks: `mint,nama,simbol,jaringan,kategori,
   sumber,creator,domain,xhandle,xid,tg,uri,label,sebab_gugur,evm_catatan,
   evm_phase,lp_info,bundler_info,sol_curve,lp_jenis,x_bio,sol_market`.
   Sisanya angka — pakai daftar-TEKS (bukan daftar-angka) supaya kolom baru tidak
   lolos diam-diam.
2. `OperationalError: database is locked` yang menetap padahal proses lain tidak
   memegang kunci -> transaksi tertinggal di koneksi sendiri. Retry 6x (0,4 s x2),
   dan mulai retry ke-3 tutup koneksi bersama:

```python
def _reset_koneksi():
    global _conn
    try:
        if _conn is not None: _conn.close()
    except Exception: pass
    _conn = None
```

Uji dari luar: 20x `BEGIN IMMEDIATE` + `ROLLBACK` dari proses terpisah. Kalau semua
berhasil sementara scanner tetap gagal, kuncinya milik koneksi scanner sendiri.

## 4. Panel 500 karena nilai JSON di kolom angka

Gejala: `/api/data` balas `{"error": "ValueError: invalid literal for int() with
base 10: '[]'"}` dan halaman kosong. Bersihkan semua kolom non-teks:

```python
for k in kolom_non_teks:
    c.execute("update koin set " + k + "=null where typeof(" + k + ")='text' and "
              "(substr(" + k + ",1,1)='[' or substr(" + k + ",1,1)='{')")
```

Lalu perbaiki jalur tulisnya (bagian 3.1) supaya tidak terulang.

## 5. Label alasan & angka yang konsisten

- Label `audit_kurang` dipasang di `data()` **setelah** `_AMBANG` dihitung; kalau
  ditaruh di loop chip (lebih awal) -> `UnboundLocalError` -> seluruh API 500.
- Hapus label usang saat audit naik melewati ambang, supaya satu baris tidak
  menampilkan "audit 8/14" sekaligus chip `audit_kurang`.
- Angka yang dilaporkan: `stats.audit_lulus_n` (benar-benar >= ambang) vs jumlah
  baris di daftar KOIN BARU (semua koin). Dua angka ini memang berbeda — jelaskan
  ke operator, jangan menyaring daftar tanpa diminta.

## 6. Kalau operator menekan RESET ANALISA

`POST /api/reset` mengosongkan tabel `hidup` dan menulis `t0` baru, jadi panel
memang kosong sampai koin baru datang. Cek `data/panel_awal.json` (mtime + nilai)
sebelum menyimpulkan ada bug, dan beri tahu bahwa reset = riwayat harga hilang.
