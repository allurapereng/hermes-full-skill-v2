# Pesan HTML Telegram: satu `<` mentah membunuh SELURUH pesan

Berlaku untuk SEMUA bot Telegram di VPS ini (sniper, THOR, Rialo, UORM, dashboard notif) — bukan
kasus satu proyek.

## Gejala

- Notifikasi tidak pernah sampai ke chat. Operator melihat "notif hilang"; kode jalan tanpa crash.
- Di log: `Bad Request: can't parse entities: Unsupported start tag "" at byte offset N`
  (bisa juga `Unsupported start tag "x"`).
- Pesan yang DITOLAK lenyap tanpa jejak — tidak ada pesan separuh, tidak ada pesan pengganti.

## Penyebab

Di `parse_mode="HTML"`, setiap `<` dibaca sebagai awal tag. Tanda "kurang dari" di dalam kalimat
membuat tag bernama kosong: `<b>73</b> < 80` → parser melihat `< 80` → **seluruh pesan ditolak**,
bukan cuma potongan itu.

Pelaku yang sering muncul di bot trading/airdrop: `skor 73 < 80`, `<=50 detik`, `< 0.001 SOL`,
`saldo < min`, dan simbol/nama token dari rantai yang kebetulan memuat `<`.

## Aturan

1. **Jangan menulis `<` mentah sebagai "kurang dari"** di pesan ber-`parse_mode` HTML. Tulis `&lt;`
atau ubah kalimatnya ("skor 73 dari minimum 80", "maks 50 detik").
2. **Sanitasi di BATAS KIRIM**, bukan di tempat menyusun teks. Satu fungsi di jalur kirim menutup
seluruh kelas bug ini sekaligus, termasuk data dari luar. Fungsi siap pakai + ujinya:
`scripts/uji_aman_html.py` (jalankan langsung — exit 0 = semua kasus lulus).

```python
_TAG_SAH = {"b", "i", "u", "s", "code", "pre", "a", "em", "strong", "del",
            "tg-spoiler", "blockquote", "span"}

def aman_html(teks: str) -> str:
    keluar, i = [], 0
    while True:
        j = teks.find("<", i)
        if j < 0:
            keluar.append(teks[i:]); break
        keluar.append(teks[i:j])
        m = re.match(r"<\/?([A-Za-z][A-Za-z0-9-]*)((?:\s[^<>]*)?)>", teks[j:])
        if m and (m.group(1) or "").lower() in _TAG_SAH:
            keluar.append(m.group(0)); i = j + m.end()
        else:
            keluar.append("&lt;"); i = j + 1
    return "".join(keluar)
```

   Mencocokkan **"tag yang sah"** lebih aman daripada mencocokkan "pola kurang-dari": `<=`,
   `<0.001`, `< 80`, `<x` semuanya harus ke-escape, dan daftar bentuk kurang-dari tidak ada habisnya.
3. **Lapis kedua — kirim ULANG sebagai teks polos** kalau Telegram tetap menolak:
   `re.sub(r"<[^>]{0,80}>", "", teks)` lalu kirim tanpa `parse_mode`. Satu pesan tanpa tebal-miring
   jauh lebih murah daripada notifikasi yang hilang. Catat di log mana jalur yang dipakai.
4. Simpan penghitung `kirim / gagal` dan tampilkan ringkasannya (panel atau log berkala) — kegagalan
   yang tidak dihitung tidak akan kelihatan sampai operator mengeluh.

## Jebakan yang cuma muncul saat runtime

- **`re` belum diimpor.** `py_compile` lolos karena fungsinya belum dipanggil; galat baru muncul saat
  pesan pertama dikirim. Impor dan uji fungsinya SEBELUM restart.
- **Grup non-capturing `(?:...)` yang dipanggil `m.group(1)`** → `IndexError`. Pakai grup capturing
  dan `(m.group(1) or "")` supaya grup yang tidak ikut cocok tidak meledak.
- **Escaper setengah jalan.** Regex satu tembakan biasanya hanya menangkap `<` + spasi dan melewatkan
  `<=`; pakai pemindai karakter `<` satu per satu (kode di atas).
- **Escape ganda.** Kalau teks yang masuk sudah memuat entitas (`&amp;`, `&lt;`) lalu disanitasi dua
  kali, `&` jadi `&amp;amp;`. Sanitasi tepat sekali, di batas kirim.

## Uji & bukti

Uji minimum 5 kalimat: `< 80` · `<=50` · `<0.001` · tag sah (`<b>x</b>`, `<a href="...">x</a>`) ·
tag tak dikenal (`<foo>x</foo>`). Tag sah harus utuh, sisanya jadi `&lt;`. Setelah itu kirim SUNGGUHAN
ke chat uji dan cek `ok: true` + `message_id` di respons — jangan berhenti di "fungsinya
mengembalikan string yang benar".

Bukti sesudah perbaikan BUKAN "kodenya sudah diedit", tapi: baris pengiriman berikutnya di log TIDAK
diikuti baris gagal (sebelumnya tiap baris scan selalu berpasangan dengan galat), dan pesan yang
dimaksud benar-benar muncul di chat.
