# Provenance — merge 5 skill Makepad

Klaster: 5 skill `software-development/makepad-*` (dsl, platform, shaders, widgets, 2-0-widgets).
Diarsipkan ke `skills-arsip/merge-gws-makepad-odoo-20261220-001009/software-development__<nama>/`
(+ `MANIFEST.json` sha256/byte, `restore.sh`).

Tipe merge:
- **M3** (lapis saling melengkapi): DSL → widget → shader → platform adalah satu tumpukan; sumber
  memecahnya per topik dan saling merujuk tanpa pernah menyebut urutan pemakaian.
- **M4** (versi beda, tujuan sama): `makepad-widgets` dan `makepad-2-0-widgets` mendokumentasikan
  katalog yang sama untuk dua era API — digabung jadi satu katalog dengan catatan revisi.
- **M1**: aturan `height: Fit`, `new_batch`, `:=`, dan "label default putih" muncul di beberapa
  sumber dengan rumusan berbeda → satu `references/jebakan-layout.md`.

Peningkatan: satu langkah "pin revisi" (`cargo info`/`grep Cargo.toml`) sebelum menjawab; sumber
memakai rujukan ke berkas yang tidak dibundel (`dsl-syntax.md`, `widgets-core.md`, …) tanpa pernah
mengatakan berkas itu bisa tidak ada — router menyatakan batas itu dan hanya menjanjikan isi yang
benar-benar ada di sini.

Koreksi bukti: `cargo search`/`cargo info` mengembalikan `makepad-widgets 1.0.0`, sementara sumber
menyebut "dev branch" tanpa versi. Router menyuruh mencatat revisi proyek, bukan menyalin versi
registry. `~/.makepad` tidak ada di mesin ini → bukti visual dinyatakan terbatas pada build.

Lisensi MIT dipertahankan di arsip.
