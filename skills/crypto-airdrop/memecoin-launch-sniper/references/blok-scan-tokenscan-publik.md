# Blok SCAN gaya @TokenScanHub dari sumber PUBLIK

**Kapan dipakai:** operator minta notif koin "sudah ter-scan" dengan tampilan seperti
bot Telegram @TokenScan / @TokenScanHub (Socials · Audit · DEX PAID), TAPI bot itu
tidak bisa diakses.

## Kenapa tidak scraping @tokenscan
- @tokenscan adalah **BOT Telegram** — datanya hanya keluar di DM percakapan bot.
  Bot tidak bisa mengirim pesan ke bot lain (aturan platform Telegram).
- Butuh akun Telegram USER (userbot/Telethon). **Login akun user dari VPS sering
diblokir Telegram** (lihat `references/telegram-user-login-from-vps-blocked.md`).
- `tokenscan.app` = Framer marketing (nol API), `tokenscan.io` = situs, `/api/` di
  bundle tidak ada yang hidup.

## Ganti dengan sumber publik setara
| Bagian | Sumber |
|---|---|
| Socials (TG/Web/X) | metadata token (uri) + DexScreener `info.socials` / `info.websites` + data ears sendiri (X handle dari gerbang, domain) |
| Audit `🟩🟩` | gerbang bot sendiri: g5 mint/freeze + g6 anti-rug → 1 blok = 1 centang |
| DEX `[PAID]` | DexScreener `GET /orders/v1/<chain>/<mint>` → `orders[].type == "tokenProfile"` + `status == "approved"` |
| About / info | deep-link `https://t.me/tokenscan?start=narrative-<CA>` dan `...?start=dexpaid-<CA>` (link tetap valid, cuma jadi rujukan) |
| Umur `[17s]` | umur koin dari ears (`te.umur()` / created) diformat `45s` → `12m` → `3j` → `2h` |

## Bentuk modul yang terbukti
`sniper/intel/scan.py`:
- `kumpul_ca(mint, chain, sosial=, audit=, umur_detik=)` → dict data (rawan jaringan).
- `kumpul_te(te, v)` → **pakai cache** kalau masih segar (`_CACHE_SEC=180`), jadi aman
dipanggil dari jalur notif.
- `siapkan(te, v)` → panaskan cache di latar (`asyncio.create_task`) saat koin **lolos gerbang**.
- `cache_get(mint)` → dict/None — **nol jaringan**, ini yang dipakai render.
- `blok(d, chain)` → list baris HTML siap tempel ke pesan Telegram (HTML: `<b>`, `<i>`, `<a href>`).

## Cara memasang ke notif (3 titik)
1. **Penghasil pesan bersama** (`Orchestrator._blok_koin`): setelah baris jaringan+nama,
tambahkan `_SCAN.cache_get(mint)` → `b += _SCAN.blok(...)`. Karena `_blok_koin` dipakai
notif grup & DM, satu sisipan cukup untuk semua.
2. **Pemanas cache**: di `_on_token` pada blok `if v.passed:` →
`asyncio.create_task(scan.siapkan(te, v))` (jangan ditunggu; ini cuma tampilan).
3. **Jalur notif yang tidak lewat `_blok_koin`** (mis. notif layak-beli & notif RH):
`await asyncio.wait_for(scan.kumpul_te(te, v), timeout=6.5)` lalu `b += scan.blok(...)`;
untuk chain RH pakai `kumpul_ca(addr, "robinhood", sosial={...}, audit=...)`.
4. **Analisa manual `/analisa`** (CA bukan dari telinga → cache kosong): panaskan dulu
sebelum menyusun pesan.

## Aturan: ANGKA audit tidak boleh kosong
Blok audit wajib membawa **angka**, bukan cuma kotak/emoji. Tiga yang harus ada:
1. `nilai n/m` — berapa gerbang audit yang lulus (biasanya `2/2` = mint/freeze + anti-rug).
2. `top10 X%` — konsentrasi pemegang; sumber paling jujur: on-chain → Jupiter → indeks.
3. `N pemegang` — kalau terbaca.

**Jebakan nyata:** `reason` dari gerbang audit ditulis lebih dulu (sebelum pemegang
kebaca), jadi templatenya bisa jadi `top holders -%` — tanda minus ngambang yang
kelihatan seperti fitur rusak. Di lapisan tampilan, ganti placeholder itu dengan
angka asli:
- ambil `info["pm"]["top10"]` (hasil pembacaan pemegang), kalau kosong pakai
  `v.gates["g6_antirug"]["r"]["jup"]["top10"]`;
- kalau masih kosong → tulis `n/a`, **jangan** biarkan `-`;
- kalau Jupiter memang tidak menyimpan persentase (sering untuk koin baru / mati),
  baca ulang on-chain (`chains/holder.info_pemegang`) khusus untuk mengisi angka ini;
  ini cuma tampilan, jadi jangan dikaitkan ke gerbang beli.

Ekspresi pengganti yang aman: `re.sub(r"top holders\s*[-–—?]*\s*%", f"top holders {v:.1f}%", teks)`.

## Pitfall
- Rakit baris **selalu** aman dari `None`/kunci hilang; jangan biarkan satu field kosong
mematikan seluruh blok (fungsi `blok()` mengembalikan `[]` hanya kalau data benar-benar kosong).
- **Label "DEX PAID" bukan audit pihak ketiga** dan bukan jaminan aman — tulis apa adanya
(bayar profil DexScreener). Audit di blok ini = gerbang sendiri, sebut di catatan.
- Jangan menyentuh gerbang beli: fitur ini murni TAMPILAN.
- Kasih saklar config (`scan_blok: true/false`) supaya bisa dimatikan tanpa ubah kode.
- DexScreener ternyata juga mengindeks chain **robinhood** (pairAddress = poolId V4),
jadi token RH pun dapat harga/pair dari sumber yang sama.

## Uji
- `tools/uji_scan_blok.py` — offline (data karangan) + live (CA nyata).
- `tools/uji_scan_masuk_blok.py` — bukti blok benar-benar masuk `_blok_koin`
  (orkestrator dibikin lewat `__new__`, nol bot, nol jaringan selain scan).
- `tools/uji_scan_kirim.py` — kirim hasil ke DM admin via API bot, bukti `message_id`.
