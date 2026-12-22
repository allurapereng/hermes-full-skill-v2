---
name: opentofu-migration
description: "Use when moving Terraform state to OpenTofu."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [opentofu, terraform, migration, iac, state-encryption]
triggers:
  - "migrate Terraform to OpenTofu"
  - "run tofu init on existing Terraform state"
  - "set up OpenTofu state encryption or CI"
dependencies: [tofu]
metadata:
  hermes:
    category: software-development
---

# Opentofu migration

## When to use

- Migrasi codebase Terraform (0.13+) ke OpenTofu karena lisensi atau ingin fitur OpenTofu.
- Menyiapkan proyek IaC baru dan mengevaluasi OpenTofu vs Terraform.
- Memperbarui pipeline CI/CD, state backend, atau provider registry ke OpenTofu.

**Bukan untuk:** migrasi antar-backend state, upgrade major Terraform yang belum kompatibel, atau mengelola infrastruktur tanpa akses state backend.

## Langkah kerja

1. Prasyarat: backup state dan pastikan akses backend (S3/GCS/Azure Blob dll). Catat versi sekarang (`terraform version`).
2. Pasang OpenTofu:
   `brew install opentofu` atau skrip resmi `install-opentofu.sh --install-method deb|rpm`, atau image `ghcr.io/opentofu/opentofu:latest`. Verifikasi `tofu --version`.
3. `tofu init` pada working copy — OpenTofu membaca state Terraform langsung; jangan mengubah provider saat migrasi.
4. `tofu plan` dan `tofu validate`; bandingkan dengan rencana Terraform. Harus tidak ada perubahan tak terduga.
5. `tofu apply` untuk satu perubahan kecil sebagai uji; atau uji di lingkungan non-produksi lebih dulu.
6. Perbarui CI: ganti perintah `terraform` → `tofu`, pakai `opentofu/setup-opentofu@v1` dengan `tofu_version`, dan pertahankan kredensial seperti semula.
7. (Opsional) aktifkan enkripsi state/plan OpenTofu, lalu uji rollback dengan menjalankan kembali Terraform bila perlu.

## Contoh

```bash
# Linux (Debian/Ubuntu)
curl --proto '=https' --tlsv1.2 -fsSL https://get.opentofu.org/install-opentofu.sh -o install-opentofu.sh
chmod +x install-opentofu.sh
./install-opentofu.sh --install-method deb
rm install-opentofu.sh

# verifikasi terhadap state yang ada
tofu --version
tofu init
tofu plan
tofu providers
```

```yaml
- uses: actions/checkout@v4
- uses: opentofu/setup-opentofu@v1
  with:
    tofu_version: "1.10.0"
- run: tofu init
- run: tofu plan
```

```hcl
terraform {
  encryption {
    key_provider "pbkdf2" "my_passphrase" {
      passphrase = var.passphrase
    }
    method "aes_gcm" "my_method" {
      keys = key_provider.pbkdf2.my_passphrase
    }
    state { method = method.aes_gcm.my_method }
    plan  { method = method.aes_gcm.my_method }
  }
}
```

## Edge case

- Beberapa konfigurasi yang memakai `terraform_remote_state` antar-konfigurasi butuh perhatian tambahan; migrasikan bersama atau ikuti panduan multi-configuration.
- Enkripsi hanya melindungi state/plan **at rest**; kunci dan passphrase tetap harus diamankan.
- Setelah data terenkripsi, jangan mengganti nama key provider/method di konfigurasi — metadata tersimpan memakai nama itu. Gunakan blok fallback atau `encrypted_metadata_alias`.
- Rollover kunci: jika metode baru gagal membaca, OpenTofu mencoba metode fallback.
- Jangan mengubah provider/lockfile bersamaan dengan migrasi; sulit membedakan penyebab drift.

## Guardrail

- Selalu backup state sebelum `apply` pertama dengan OpenTofu.
- Jangan menjalankan `apply` di produksi tanpa `plan` yang sudah ditinjau.
- Jangan mengubah nama provider/metode enkripsi setelah diterapkan.
- Jangan menghapus kemampuan rollback ke Terraform sampai uji perubahan kecil lolos.

## Kriteria selesai

- `tofu init` dan `tofu plan` sukses terhadap state yang ada tanpa perubahan tak terduga.
- Satu perubahan kecil berhasil diterapkan dan direncanakan ulang bersih.
- CI memakai `tofu` dan `setup-opentofu`; prosedur rollback terdokumentasi.

## Sumber

- https://opentofu.org/docs/intro/migration/migration-guide — langkah backup, install, init, verifikasi, apply, uji perubahan kecil, rollback.
- https://opentofu.org/docs/v1.10/language/state/encryption/ — enkripsi state/plan, peringatan nama key provider, fallback/rollover.
- https://github.com/opentofu/setup-opentofu — input `tofu_version` dan pemakaian action.
