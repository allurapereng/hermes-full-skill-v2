# Analisa Manual CA dari panel DM (info persis notif grup)

Permintaan: "ketika saya klik tombol panel di tele pribadi, masukan CA koin,
bot scan seperti koin filter bot — bot jahat, AMAN, anti-rug, domain, akun X
kapan dibuat, pernah dipakai CA lain belum — info sama persis seperti notif grup".

## Prinsip: JANGAN bikin jalur data baru — pakai ulang sumber notif

Kalau tool manual pakai sumber berbeda dari notif, hasilnya bakal beda dan
operartor langsung melihat ketidakcocokan. Yang dipakai ulang:

| Bagian laporan | Sumber yang dipakai ulang |
|---|---|
| Nama, CA, jaringan, baris nama, X/web, dev, skor, pemegang, DEV NGERI | `orchestrator._blok_koin(te, v)` |
| Putusan LAYAK/TIDAK + 3 syarat + skor | `layak_beli.LayakBeli.nilai(te, v)` |
| mcap & likuiditas | `LayakBeli._angka(te)` |
| pemegang/top10/terbesar | `LayakBeli._pemegang(te)` |
| anti-rug | `orchestrator._status_rug(v)` + `LayakBeli._rug_lolos(v)` |
| wallet jahat | `orchestrator._cekJahatSegera(te, v, aman=False, kembali=True)` + `_status_jahat(mint, label=…)` |
| KUAT | `LayakBeli._kuat(ang, pm, info, rug_ok, jahat_ok)` |

Gerbang dijalankan dengan `await bot.gates.vet(te)` — **sama persis** dengan
jalur koin baru. Nol pengaruh ke gerbang beli (tool cuma MEMBACA).

## Metadata untuk CA sembarang (kunci teknisnya)

`GateRunner.vet` memakai `te.raw["meta"]` kalau berupa dict (tidak fetch uri
sendiri). Jadi tool manual cukup MENYETEL meta itu. Masalahnya: dari CA saja
tidak ada `uri`. DexScreener sering tidak punya `info.socials` untuk koin lama
atau koin mati → X/domain kosong (padahal notif grup punya).

**Solusi: URI metadata ada DI DALAM akun mint (Token-2022 pump.fun).**

- `getAccountInfo(mint, encoding=base64)` → decode → regex `https?://…` atau
  CID IPFS (`baf…`/`Qm…`) di dalam blob = URI metadata.
- Koin lama (Metaplex terpisah): PDA `["metadata", META_PROGRAM, mint]`,
  struct Borsh: `key(1) + update_auth(32) + mint(32) + name(4+n) + symbol(4+n) + uri(4+n)`
  (offset 65). Buang `\x00` di tiap String.
- Lalu `intel.meta.fetch_metadata(uri, 6.0, 3.0, 4)` → `_x`, `_web`, `name`, `symbol`.

Urutan sumber: **on-chain dulu** (identik notif), DexScreener kedua (nama + sosmed
kalau ada). Bukti cocok: 3/3 CA uji menghasilkan X/domain PERSIS sama dengan
catatan `data/layak.jsonl` (crawlerdtech/crawlerd.fun, afterlivestech/afterlives.tech,
Pix_on_Sol/pixbot.fun).

## Jangan salah baca "PERNAH dipakai N CA lain"

`gates/reuse.py` sudah MENGECUALIKAN mint yang sedang dicek (`m != mint`). Jadi
`seen_before=1` berarti BENAR ada 1 mint lain memakai handle/domain itu — cek ke
`refs` di `data/index.db` (`select kind,value,count,mints from refs where value=?`)
kalau ragu. Untuk koin yang baru muncul, indeks bisa sudah memuat mint kembar
(dev yang meluncurkan beberapa koin dengan X/domain sama) — itu temuan NYATA.

## Pola tombol & mode di panel DM

- Simpan mode dengan stempel waktu: `self._analisa_sampai = time.time()` dan
  `_analisa_aktif()` = `time.time() - t < 600` (10 menit, bisa tempel banyak CA).
- Callback HARUS nama unik yang tidak bentrok prefix lain: `"analisaca"`
  (jangan `"scanca"` — bentrok `d.startswith("scan")`).
- Cabang mode taruh **DI DEPAN** jalur beli manual (`howbuy`), kalau tidak CA yang
ditempel malah KEBELI. Di depan jalur scan-CA lama juga, biar tidak rebutan mode.
- Filter admin tetap: `int(msg["from"]["id"]) == int(self.admin)`.
- Panel dibuat di `Orchestrator.run()` (`Panel(tok, adm, self, log=…)`), bukan di
  `__init__` → otomatis tidak ada masalah saat import.

## Uji offline jalur panel (tanpa Telegram)

Subclass Panel yang meng-override `jawab/kirim/ubah/_tulis` jadi penampung list,
lalu panggil `_tangani_cb({"id":"1","data":"analisaca","message":{"message_id":7,"chat":{"id":ADMIN}}})`
dan `_tangani_teks({"from":{"id":ADMIN},"text":CA,"chat":{…}})`.
Wajib ada cek **"CA analisa tidak ikut kebeli"** (tidak ada teks MEMBELI/ORDER).
Referensi: `tools/uji_panel_analisa.py` (13/13 lulus) dan `tools/uji_analisa_manual.py`.

## Lihat juga

- `references/analisa-website-coin-larp.md` — saudara dari tool ini untuk masukan
  berupa DOMAIN website (bukan CA): pipeline 6 langkah, skor klaim token yang
  dideklarasikan situs, jebakan LLM, dan harness bukti kirim ke DM. Pola mode
  berbatas waktu + pencegatan teks di depan jalur beli SAMA, jadi baca keduanya
  sebelum menambah perintah analisa baru ke panel.

## Jebakan kecil

- Instance Orchestrator buat uji harus `cfg["dry"]=True` (jangan pernah tanpa dry).
- Nama method uji bisa bentrok atribut Panel yang sudah ada (mis. `terakhir` itu
  float) → pakai nama khusus (`_terakhir_uji`).
- `_status_jahat` balik `[]` kalau hasil scan belum ada/lebih tua dari `umur`
  (900s) → sediakan baris fallback "scan belum selesai, coba lagi".
- Bungkus tiap baris laporan dengan try/except + `bot.log` — jangan `pass` buta,
  kalau tidak baris hilang tanpa jejak dan susah didiagnosa.
