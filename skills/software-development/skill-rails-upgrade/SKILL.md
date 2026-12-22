---
name: skill-rails-upgrade
description: 'Use when planning and testing a Rails version upgrade.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [rails, ruby, upgrade, bundler, migration]
triggers:
  - merencanakan upgrade Ruby on Rails ke versi minor/major
  - memperbaiki error setelah `bundle update rails`
  - meninjau diff konfigurasi antar versi Rails sebelum deploy
dependencies:
  - repo Rails dengan Gemfile dan test suite
  - Ruby versi yang dibutuhkan target Rails
  - git, bundler, akses baca release notes
metadata:
  hermes:
    category: software-development
    tags: [rails, ruby, upgrade, bundler]
---

# skill-rails-upgrade — upgrade Rails bertahap dengan bukti

Panduan resmi menyarankan: upgrade Ruby dan Rails **terpisah** (Ruby dulu),
naik satu minor version sekaligus agar deprecation warning berguna, dan pastikan
test coverage bagus sebelum mulai. Rails 8.0/8.1 butuh Ruby ≥ 3.2.0; 7.2 butuh
≥ 3.1.0; 7.0/7.1 butuh ≥ 2.7.0; 6 butuh ≥ 2.5.0. Patch hanya bug fix; minor dan
major boleh mengubah public API.

## When to use

- Repo Rails perlu naik versi (patch, minor, atau major) dan harus lolos tes.
- Setelah `bundle update rails`, muncul error/deprecation yang perlu ditangani.
- Perlu membandingkan perubahan konfigurasi default antara dua versi Rails.

**Bukan untuk:** upgrade Ruby saja tanpa Rails; migrasi framework lain; deploy
tanpa staging/test. Jangan mengupgrade beberapa gem besar sekaligus bila tidak
diperlukan — isolasi perubahan Rails.

## Langkah kerja

1. Catat baseline: versi saat ini dan status tes.

```bash
grep -n "rails (" Gemfile.lock
bundle exec rails test
```

2. Tentukan target dan baca release notes/deprecations. Cek tag rilis terbaru
   bila perlu: `gh api repos/rails/rails/releases/latest --jq '.tag_name'`.
3. Upgrade Ruby lebih dulu ke versi yang memenuhi syarat target, lalu pastikan
   app dan tes masih jalan.
4. Increment satu minor: ubah constraint di `Gemfile`, lalu:

```bash
bundle update rails
bin/rails app:update
```

   `app:update` interaktif dan bisa menimpa konfigurasi; review setiap diff
   dengan `git diff` dan pertahankan kustomisasi.
5. Aktifkan default baru secara bertahap: tinjau `new_framework_defaults_*`
   dan `config.load_defaults`; jangan lompati semuanya sekaligus.
6. Periksa dependency JavaScript: `package.json` (npm/yarn) atau
   `config/importmap.rb` (Rails 7+); update bila perlu.
7. Jalankan migrasi, seluruh tes, dan perbaiki deprecation warning. Ulangi
   langkah 4–7 untuk minor berikutnya sampai target tercapai.

## Contoh

Bandingkan konfigurasi target di RailsDiff (berapa `config.*` default berubah)
sebelum menjalankan `app:update`, lalu putuskan mana yang diadopsi. Untuk
patch (mis. 7.1.3 → 7.1.5), risiko kecil: cukup bump + tes.

## Edge case

- `bin/rails app:update` menimpa `config/database.yml`, initializer, atau
  `bin/*`; periksa konflik dengan git, jangan `--force` buta.
- Rails major bisa menghapus API/deprecated behavior; butuh perubahan kode,
  bukan hanya Gemfile.
- Ruby terlalu lama → Bundler/gem gagal build; upgrade Ruby dulu.
- Native extension gagal kompilasi setelah upgrade; cek versi compiler/gem.
- `bundle update rails` ikut menarik dependency; tinjau `Gemfile.lock`.
- RailsDiff hanya konfigurasi, bukan perubahan internal/kode aplikasi.
- Jangan menganggap deprecation warning aman diabaikan; banyak yang menjadi
  error di versi berikutnya.

## Guardrail

- Commit/backup sebelum upgrade; jangan upgrade langsung di produksi.
- Jangan melewati tes; jangan menghapus tes agar suite hijau.
- Jangan menyembunyikan deprecation dengan memory/config tanpa memperbaiki akar.
- Uji di staging dengan data mirip produksi sebelum rilis.
- Jangan mencampur upgrade Rails dengan refactor besar dalam satu perubahan.

## Kriteria selesai

- `Gemfile.lock` menunjukkan versi target; Ruby memenuhi syarat.
- Diff `app:update` dan `config.load_defaults` direview dan di-commit.
- Tes lulus; deprecation yang tersisa tercatat dengan rencana.
- Dependensi JS/migrasi beres; staging terverifikasi; rollback tersedia.

## Sumber

- https://guides.rubyonrails.org/v8.1/upgrading_ruby_on_rails.html — urutan upgrade, syarat Ruby
- https://railsdiff.org/ — diff konfigurasi antar versi Rails
