# Bukti kesiapan eksekusi SEBELUM wallet diisi dana

## Kapan dipakai

Operator minta "uji dulu pakai saldo uji" / "buktikan kamu bisa trade sekarang" sementara
wallet masih kosong. Jangan menjawab "harus ada duit dulu" — seluruh rantai eksekusi bisa
dibuktikan dengan data & transaksi asli TANPA mengirim satu transaksi pun.

## Urutan bukti (semua read-only, nol transaksi dikirim)

1. **Koin asli dari telinga produksi.** `wss://pumpportal.fun/api/data` + `subscribeNewToken`,
tunggu 20-25 detik → 5-6 koin baru. Ini membuktikan deteksi hidup, bukan fixture.
2. **Gerbang asli.** Bangun `TokenEvent` seperti telinga lalu panggil `GateRunner.vet(te)`.
Batasi 3-4 koin: tiap gerbang melakukan panggilan jaringan. Yang dicari di keluaran: skor +
alasan gugur yang CONCRETE (umur akun X ribuan hari, lonjakan 378x, likuiditas 0 SOL,
kembar metadata, dev sudah deploy 9 koin). Gerbang yang menggugurkan koin nyata = gerbang hidup.
3. **Quote beli asli** (`quote(mint, lamports, slippage_bps)`) untuk nominal asli (mis. $10 ÷ harga
   SOL). Cetak rute (`routePlan[].swapInfo.label`), `outAmount`, `priceImpactPct`. Quote jalan
   bahkan saat endpoint swap sedang kena limit.
4. **Transaksi beli dibangun pakai FUNGSI PRODUKSI**, bukan skrip tiruan — kalau uji memakai jalur
   lain, yang terbukti cuma skrip ujinya.
5. **Transaksi jual** dari `quote_sell(mint, outAmount//2, slippage_bps)` → buktikan arah keluar.
6. **Simulasi on-chain** tiap transaksi (resep di bawah) + **uji mesin keluar offline**.

Bukti pelengkap jalur tanda tangan (tanpa swap): bangun transfer SOL ke diri sendiri dengan
keypair bot, tanda tangani, lalu simulasikan. Membuktikan: load kunci → bangun tx → tanda tangan
→ jalur RPC.

## Resep simulasi (JSON-RPC langsung)

```python
r = post(RPC, json={"jsonrpc": "2.0", "id": 1, "method": "simulateTransaction",
    "params": [b64tx, {"encoding": "base64", "sigVerify": False,
                        "replaceRecentBlockhash": True,
                        "commitment": "processed"}]})
v = ((r.json().get("result") or {}).get("value")) or {}
# v["err"] is None  -> sah & siap kirim
# v["err"]          -> alasan penolakan (bahan bukti)
# v["unitsConsumed"], v["logs"]
```

**Membaca penolakan sebagai bukti, bukan kegagalan:**

- `"AccountNotFound"` = akun wallet belum pernah ada di chain (saldo 0 / belum pernah diisi)
  → transaksi SAH, cuma belum ada dana.
- saldo kurang (insufficient lamports / rent) → transaksi SAH, cuma nominalnya di atas saldo.
- error program lain (`InstructionError`, `Program failed to complete`, akun tak dikenal di rute)
  → baru itu indikasi masalah nyata (rute/param/authority), jangan diklaim "cuma kurang duit".

**Batas yang wajib disebut ke operator:** satu-satunya langkah yang tak bisa dibuktikan tanpa dana
adalah PENGISIAN NYATA (fill). Jangan pernah mengklaim fill / untung-rugi dari hasil simulasi.

## Jebakan host swap Jupiter (lupa ini = tembakan pertama gagal)

- Jalur GET `/quote` biasanya punya percobaan-ulang internal; jalur POST `/swap` sering TIDAK.
  Akibatnya quote sukses tapi pembangunan tx dibalas `429 Rate limit exceeded`.
- **Aturan kode:** jangan menembak satu host. Iterasi daftar host (`JUP_HOSTS`) dengan jeda
  ~0.4-0.7 detik, ulangi 1 ronde penuh, baru menyerah — supaya kuota satu host tidak mematikan
  trade yang sudah lolos gerbang.
- Host yang terbukti dari VPS: `https://lite-api.jup.ag/swap/v1` (tanpa key, PERTAMA kena 429 saat
digebrak berulang) dan `https://api.jup.ag/swap/v1` (tanpa key, menjawab `200` saat host pertama
masih 429). Host gaya `quote-api.jup.ag/v6` sudah tidak menyelesaikan DNS — jangan diandalkan.
- Gejala yang mudah salah disimpulkan: "rute rusak". Bedakan **429 (kuota)** dari **`routePlan`
  kosong / tidak ada `swapTransaction` (rute memang tidak ada)** — dua penyebab, dua penanganan.

## Berkas wallet: format kunci bisa berbeda

`private_key_array` bisa berupa list int, STRING JSON (`"[1,2,…]"`), atau base58. Normalisasi
sebelum membangun keypair, kalau tidak: `TypeError: string argument without an encoding`.

```python
_pk = W["private_key_array"]
if isinstance(_pk, str):
    try:
        _pk = json.loads(_pk)          # bentuk "[1,2,...]"
    except Exception:
        _pk = list(base58.b58decode(_pk))   # bentuk base58
KP = Keypair.from_bytes(bytes(_pk))
```

Jangan pernah mencetak kunci/mnemonic ke log atau laporan — cukup alamat publik.

## Uji mesin keluar offline (tanpa pasar)

Panggil fungsi keputusan posisi (`decide(pos, nilai, now, rules)`) dengan angka dari CONFIG HIDUP,
lalu cetak putusannya per kasus. Pemetaan persen → pengali adalah jebakan paling sering:

| Kasus | Nilai yang diumpankan | Putusan yang benar |
|---|---|---|
| TP1 +60% (belum `tp1_done`) | `entry × 1.60` | `('TP1', 0.5)` |
| TP2 +150% (sudah `tp1_done`) | `entry × 2.50` | `('TP2', 1.0)` |
| Puncak +80% lalu turun ~24% | `entry × 1.80` → `entry × 1.58` | `('TRAILING', 1.0)` |
| SL −25% | `entry × 0.75` | `('SL', …)` |
| Lewat jendela total | `now + window_total_sec + 30` | `('JENDELA', 1.0)` |

**TP2 +150% berarti `entry × 2.50`, bukan `× 1.50`.** Mengumpankan `× 1.50` = sebenarnya menguji
+50%, dan hasilnya `None` akan terbaca sebagai "TP2 tidak jalan" padahal mesinnya benar.
Cetak `rules` efektif di akhir uji supaya angka yang diuji terbaca (config bisa berbeda dari ingatan).

## Cara melaporkan hasilnya

- Sajikan **tabel bukti per langkah** dengan angka nyata (jumlah koin tertangkap, skor & alasan
  gugur, rute + impact, panjang tx base64, `err` simulasi, compute unit).
- Sebut batasnya jujur (fill butuh dana) dan JANGAN mengklaim lebih dari yang terukur.
- Perbaikan yang lahir dari uji (mis. host swap cadangan) dilaporkan sebagai temuan — itu nilai
  tambah, bukan catatan teknis.
