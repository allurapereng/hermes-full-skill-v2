# provenance.md — asal-usul dan perubahan

Lisensi skill: **MIT** (tulisan sendiri; tidak menyalin kode vendor). Seluruh uji di lab lokal, tanpa
menghubungi aset pihak ketiga saat bukti diambil.

## Sumber, diunduh 2026-12-19 UTC

| URL | SHA-256 | Dipakai untuk |
|---|---|---|
| https://raw.githubusercontent.com/dolevf/Damn-Vulnerable-GraphQL-Application/master/README.md | `e5d816a4b2d8105cb5d4044185af131c953111da3a2c911b0e4b772e8c15cc23` | Kelas lab: aplikasi GraphQL sengaja rapuh; README menyatakan distribusi **MIT License**. Menjadi dasar pemilihan DVGA setelah juice-shop terbukti tanpa `/graphql`. |
| https://graphql.org/learn/introspection/ | `1caaf9523a92369d6a8f9e1f07205dbeaeaa7060c99014aedf208f6b88c21cd1` | Semantik `__schema` / `__type`: introspection adalah fitur spesifikasi yang aktif kecuali dimatikan, bukan kebocoran vendor. |
| https://spec.graphql.org/October2021/ | `4f556e7bc74ffcdf6ba3c6a4d1f541bd736492db47e97349200a8dfcb80e0ad1` | Rujukan operasi & seleksi field untuk menjelaskan kenapa kedalaman/alias menaikkan biaya eksekusi. |

## Sumber pendamping (dorklib internal)

`/root/.hermes/staging/skillforge/dorks/03-graphql.md` — 7 baris dork asli disalin ke `references/dorks.md`
lalu ditambah kolom verifikasi dan probe aktif (`__typename`, `/api/graphql`, `__schema`) agar false positive
HTML-SPA bisa dibedakan. Tidak ada baris dork yang dihapus.

## Yang diubah dari sumber

- Ditulis sebagai prosedur 10 langkah dengan perintah `curl` ber-flag penuh; sumber hanya berisi deskripsi
  konsep/skema.
- Ditambah lab sendiri (`references/lab-dvga.md`) + matriks batas terukur (kedalaman 2-30, alias 100-2 000,
  timeout klien). Semua angka berasal dari `verification.md`, bukan dari dokumentasi vendor.
- Ditambah temuan lapangan yang tidak ada di sumber: `bkimminich/juice-shop:latest` (v20.5.0) tidak punya
  rute GraphQL, dan `dolefv/dvga` gagal ditarik di host ini sehingga dipakai fork `nprashiyer/dvga`.
- Ditambah jalur fallback saat introspection dimatikan (`references/payload-graphql.md` §6) dan generator
  query berbasis Python agar kurung kurawal seimbang.

## Batasan yang diakui

- Uji hanya pada satu implementasi (Graphene/Flask, Python 3.7). Perilaku depth limit/query-cost pada
  Apollo Server, Yoga, Hasura, atau gateway persisten **belum** diuji; angka batas di sini tidak boleh
  digeneralisasi ke target lain.
- Efek DoS dibuktikan sebagai latensi per-request di server debug single-worker, bukan sebagai penghentian
  layanan multi-worker.
- Keluaran `verification.md` adalah tempelan asli; bagian yang diringkas ditandai `...` eksplisit.
