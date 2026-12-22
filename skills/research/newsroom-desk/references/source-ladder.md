# Tangga sumber: yang hidup dari VPS ini (diukur 2026-11-30)

## 1. Kesehatan feed (`feed_harvest.py --daftar feeds.txt --uji`)

| Feed | Item | Terbaru (UTC) | Catatan |
|---|---|---|---|
| `www.theguardian.com/world/rss` | 45 | 16:20 | hidup, ringkasan panjang |
| `feeds.bbci.co.uk/news/world/rss.xml` | 25 | 15:46 | hidup, ringkas pendek |
| `www.aljazeera.com/xml/rss/all.xml` | 25 | 16:23 | hidup |
| `rss.nytimes.com/services/xml/rss/nyt/World.xml` | 56 | 16:32 | hidup, tercepat |
| `seclists.org/rss/oss-sec.rss` | 15 | 15:14 | hidup (sumber keamanan) |
| `make.fun/feed.json` | 43 | 16:30 | JSON Feed, bukan berita umum |
| `www.cisa.gov/cybersecurity-advisories/all.xml` | 30 | 2026-11-27 | **200 dengan UA browser, 403 dengan curl default** |
| `feeds.reuters.com/reuters/worldNews` | 0 | — | **mati** (DNS: Name or service not known) |

Hasil: **7/8 sehat**. Kegagalan yang jujur dicatat lebih berguna daripada daftar
feed yang semuanya "seharusnya jalan".

Catatan teknis: `curl` tanpa `User-Agent` browser ke CISA membalas **403** —
kalau kesimpulan "feed mati" diambil dari curl, satu sumber resmi hilang tanpa
alasan. `feed_harvest.py` selalu mengirim UA Chrome dan ulang 2× pada 403/429.

## 2. Urutan kepercayaan (ringkas)

```
dokumen primer > kawat (AP/Reuters/AFP) > media bernama yang menyebut sumber
> agregator (hanya penunjuk) > media sosial resmi (hanya penunjuk)
```

Aturan praktis di meja ini:
- Media bernama boleh jadi sumber **angka** hanya bila ia menyebut sumbernya.
- Agregator tidak pernah jadi sumber akhir; ia hanya memberi arah.
- Media sosial resmi hanya untuk menemukan dokumen, kecuali akunnya institusi
  yang mempublikasikan dokumennya sendiri.

## 3. Kalimat bukti (bukan ringkasan sendiri)

Untuk tiap angka yang dipakai, simpan **kutipan apa adanya** + URL + waktu ambil:

```
2026-11-30T16:32Z | nytimes.com/world/europe/sarkozy... |
"Lawyers for Nicolas Sarkozy, who was found guilty of conspiring to seek
campaign funding from the Libyan government ..., said he would lodge a further appeal."
```

Ringkasan sendiri menghapus dua hal yang dibutuhkan saat koreksi: angka asli dan
konteks kalimatnya.

## 4. Atribusi (pola kalimat)

| Kondisi | Pola |
|---|---|
| 1 sumber | "Menurut <nama>, <angka> …" |
| 2 sumber | "<angka> … (A dan B)" |
| dokumen primer | "Dalam <dokumen> tanggal <tgl>, <angka> …" |
| sumber saling bertentangan | "A menyebut X; B menyebut Y. Selisih ini belum dijelaskan." |
| angka hanya dari media sosial | tidak dimuat sebagai fakta; sebut sebagai klaim |

## 5. Yang harus dicatat saat panen

- Waktu ambil (UTC) — bukan waktu terbit saja.
- URL final (setelah redirect), bukan URL feed.
- Judul asli **dan** judul terbit kita (kalau berbeda, itu editorial, bukan salah).
- Feed yang gagal pada hari itu (supaya edisi berikutnya tidak mengulang).
