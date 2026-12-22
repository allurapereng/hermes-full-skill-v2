# Corong pipeline & audit ≥7 (4 Nov 2026 — aturan bos ku, WAJIB)

> Catatan: berkas ini menambah/mengoreksi SKILL.md yang sudah penuh (100k limit).
> Khususnya bagian **Panel DEXPAID**: syarat lama "audit >= 6 dari 14" sudah DIGANTI
> menjadi **audit ≥7 + hanya koin NAIK dari analisa** (lihat di bawah).

## Urutan corong (satu pintu, satu telinga — tanpa double-scan)
1. **Mesin sc** (`app/mesin.py`): koin audit <7 → DIBUANG DI SUMBER (tidak disimpan,
   tidak dinotifikasi, tidak dihitung). Gerbang G1 X/domain tetap lebih dulu.
2. **Analisa 8112** (`/root/analisa/server.py`): hanya koin **NAIK + audit ≥7**;
   jumlah yang dibuang ada di `ringkas.dibuang_audit`.
3. **Dexpaid 8111** (`/root/dexpaid/server.py`): TIDAK menyapu DB umum lagi —
   kandidat diambil persis dari daftar NAIK∩audit≥7 analisa via HTTP
   (`http://127.0.0.1:8112/api/data`). Analisa mati → sapuan paid DITAHAN
   (fail-closed, jangan buka jalur liar).
4. **Belijual 8113**: konsumsi analisa + dexpaid; stempel waktu per tahap
   `t_analisa` / `t_dexpaid` / `t_belijual` (kolom baru di `solscan.db`) +
   `waktu_teks` ditampilkan sebagai baris ⏱ di tiap kartu.

## JEBAKAN UTAMA: chip audit dihitung LIVE, bukan dari kolom DB
Angka audit yang TAMPIL di panel 8080 dihitung ulang setiap render oleh
`audit_ringkas(b)` di **loop chip dalam `data()`** (`web/panel.py`) — kolom
`audit_lulus_n` hanya snapshot waktu masuk. Data berubah (holder/LP/likuiditas)
→ chip bisa turun ke 6/14 padahal kolom masih 8. Kasus nyata: koin
`CEGwns…pump` lolos filter kolom tapi tampil 6/14.

**Aturan**: filter/gerbang berbasis angka tampil WAJIB dipasang di loop chip
memakai `ar["lulus"]` (dengan guard "≥5 cek terjawab" supaya koin pending tidak
dibuang keliru), bukan di query DB.

## Sapu audit panel (`audit_sapu` di panel.py)
- Koin berangka audit <7 atau `sebab_gugur='audit_kurang'` → TIDAK disapu ulang
  (kuota RPC tidak dibakar untuk koin yang pasti dibuang).
- Hasil sapu <7 (dengan ≥5 cek terjawab) → `store.hapus_koin(mint)` (hapus baris
  koin + hidup), BUKAN disimpan. Hasil bolong (RugCheck belum indeks) tetap
  dicoba ulang seperti biasa.
- Ambang dibaca dari `kendali.gerbang_aktif()['audit_min_lolos']` (=7), fallback
  `AUDIT_LULUS_MIN`.

## Peta proses (sering tertukar)
- Panel 8080 = PM2 **anazmedia** (`/root/solscan/web/panel.py`).
- Scanner mesin = PM2 **solscan** (`jalan.py`).
- PM2 **sc** = Flask `/root/sc` — BEDA, bukan scanner solscan.

## Verifikasi cepat
```bash
curl -s "http://127.0.0.1:8080/api/data?menit=180" | python3 -c "
import json,sys; d=json.load(sys.stdin)
print(d['stats'].get('dibuang_audit'), 'dibuang;',
      [(b['simbol'], b.get('audit_lulus')) for b in (d['lolos']+d['gagal'])
       if (b.get('audit_lulus') if b.get('audit_lulus') is not None else 99)<7] or 'NOL <7')"
```
