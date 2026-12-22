---
name: supply-chain-security
description: "Use when auditing SBOM, SCA and CI/CD supply chain."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, supply-chain, sbom, sca, slsa, cicd, cra]
triggers:
  - "audit rantai pasok perangkat lunak dan SBOM"
  - "jalankan OSV-Scanner/Trivy/Syft pada repo atau image"
  - "nilai kesiapan SLSA dan kewajiban pelaporan CRA"
dependencies: [osv-scanner, trivy, syft, cosign, gitleaks, cdxgen]
metadata:
  hermes:
    category: security
    tags: [supply-chain, sbom, slsa, cicd]
    related_skills: [code-audit, cicd-security, cloud-k8s]
---

# Supply Chain Security

Penilaian keamanan rantai pasok: SBOM, SCA, pipeline CI/CD, provenance dependensi. Didorong regulasi:
SBOM (AS), standar nasional, dan **EU Cyber Resilience Act**.

Versi alat (2026-12): `osv-scanner v2.7.0` (v2.0.0 Maret 2025), `SLSA v1.1`, CRA Artikel 14 aktif
**11 September 2026**; kewajiban penuh CRA berlaku 11 Desember 2027.

## When to use

- Evaluasi keamanan rantai pasok perangkat lunak: dependensi, build, artefak.
- Scan kerentanan open-source dan verifikasi apakah benar mencapai kode (reachability).
- Audit pipeline CI/CD: injeksi konfigurasi, runner, secret, pinning Action.
- Analisis image kontainer dan pencocokan SBOM.
- Menyusun bukti kepatuhan (SBOM, provenance SLSA, pelaporan CRA).

Bukan untuk: audit kode aplikasi (pakai `code-audit`); audit IAM/K8s runtime (pakai `cloud-k8s`);
uji API (pakai `api-security`).

## ACTION REQUIRED (kerjakan setelah membaca)

1. `NOW`: tentukan target (repo/image/artefak) dan cakupan izin; catat commit/image digest.
2. `NOW`: cek alat nyata: `command -v osv-scanner trivy syft cosign gitleaks`.
3. `NEXT`: hasilkan SBOM dulu (Syft), baru scan — bukti harus bisa diulang dari SBOM.
4. `NEXT`: catat versi alat; skema flag OSV v2 berbeda dari v1.
5. `ACT`: mulai dari langkah 1 di bawah, jalankan perintahnya, jangan berhenti di rencana.

## Langkah kerja

1. **SBOM**: buat CycloneDX/SPDX dari direktori atau image; simpan bersama digest.
2. **SCA**: scan OSV-Scanner v2 (source & image), Trivy, atau Dependency-Track.
3. **Reachability**: saring CVSS ≥ 7, cek apakah fungsi rentan benar dipanggil (call analysis).
4. **Pipeline**: audit CI/CD — pin Action ke SHA, izin token minimal, runner terisolasi, secret.
5. **Provenance**: nilai SLSA Build L1–L3; verifikasi signature `cosign`.
6. **Kepatuhan**: petakan ke CRA (pelaporan 24/72 jam) dan kewajiban SBOM.

## Perintah kunci

```bash
# 1. SBOM (Syft) — simpan bersama digest image
syft dir:. -o cyclonedx-json > sbom.cdx.json
syft image nginx@sha256:<digest> -o spdx-json > sbom.spdx.json

# 2. OSV-Scanner v2 (flag v1 `--experimental-*` sudah dihapus)
osv-scanner scan source -r .
osv-scanner scan source --sbom sbom.cdx.json --licenses="MIT,Apache-2.0"
osv-scanner scan image nginx@sha256:<digest>
osv-scanner scan source -r . --call-analysis=all --format json -o osv.json

# 3. Trivy: image + filesystem + konfigurasi
trivy image --severity HIGH,CRITICAL nginx@sha256:<digest>
trivy fs --scanners vuln,secret,misconfig .
trivy config .

# 4. Secret & signature
gitleaks detect --source . --no-git
cosign verify --key cosign.pub registry.example/app@sha256:<digest>
cosign verify-attestation --type slsaprovenance registry.example/app@sha256:<digest>

# 5. Dependency-Track (opsional, kontinu)
docker run -p 8080:8080 dependencytrack/apiserver
```

## Enam lapis tata kelola

```text
L1 Sumber          → tinjau repo upstream, maintainer, riwayat rilis
L2 Build           → gate CI/CD, verifikasi signature, SLSA level
L3 Distribusi      → signature, checksum, SBOM terlampir
L4 Runtime         → scan image, admission control
L5 Pemantauan      → CVE real-time, analisis reachability
L6 Insiden         → respons serangan rantai pasok, rollback
```

## SLSA v1.1 (track Build)

| Level | Syarat | Fokus |
|---|---|---|
| Build L0 | (tidak ada) | — |
| Build L1 | provenance menunjukkan cara paket dibangun | kesalahan, dokumentasi |
| Build L2 | provenance ditandatangani, dibuat platform build terkelola | modifikasi pasca-build |
| Build L3 | platform build diperketat | modifikasi saat build |

## Audit pipeline CI/CD

```text
□ Pipeline-as-code: GitHub Actions / GitLab CI — cek injeksi ekspresi di `run:`
□ Runner: apakah bisa diambil alih PR dari fork? (pull_request_target!)
□ Secret: tidak hardcode; pakai OIDC ke cloud, bukan long-lived key
□ Action pihak ketiga: pin ke commit SHA, bukan tag (`@v4`)
□ Izin token: `permissions:` minimal (contents: read)
□ Artefak: attestation/SBOM beserta digest
□ Cache: jangan cache direktori yang bisa ditulis PR tak tepercaya
```

Perintah cepat untuk memeriksa pinning:

```bash
grep -rnE "uses:\s+[^@]+@v[0-9]" .github/workflows/ | head -20   # tag mutable = risiko
grep -rn "pull_request_target" .github/workflows/
```

## EU CRA — Artikel 14 (aktif 11 Sep 2026)

- **Wajib lapor**: kerentanan yang dieksploitasi aktif di produk, dan insiden berat yang berdampak
  pada keamanan produk.
- **Tenggat**: peringatan awal **24 jam** sejak sadar; notifikasi **72 jam**; laporan akhir
  (kerentanan: ≤14 hari setelah perbaikan tersedia; insiden berat: ≤1 bulan setelah notifikasi 72 jam).
- **Kanal**: Single Reporting Platform ENISA (sekaligus ke CSIRT koordinator).
- **Cakupan**: produk dalam lingkup, termasuk yang dipasarkan sebelum 11 Des 2027; satu Primary +
  hingga 20 Secondary reporter.
- Kewajiban penuh CRA: **11 Desember 2027**.

## Jebakan

- OSV v1 memakai `--experimental-*`; di v2 flag itu dihapus dan container pindah ke
  `osv-scanner scan image` — skrip lama akan gagal.
- **SBOM tanpa digest** tidak membuktikan artefak apa yang dipindai.
- Skor CVSS tinggi ≠ risiko: mayoritas alarm SCA tidak reachable (perkiraan industri ~15%).
- `trivy config` dan `trivy fs` memakai scanner berbeda; jangan gabung hasil tanpa label.
- `pull_request_target` + checkout kode PR = eksekusi kode penyerang dengan secret.
- Pin Action ke SHA tetapi pakai `actions/checkout@v4` di dalam composite = kembali mutable.
- Trivy DB bisa basi; `trivy image --download-db-only` sebelum audit.
- Jangan buka Issues publik untuk kerentanan yang belum diperbaiki (kewajiban CRA + embargo).

## Kriteria selesai

- [ ] SBOM (CycloneDX/SPDX) dibuat dan disimpan dengan digest artefak.
- [ ] SCA dijalankan; setiap CVE HIGH/CRITICAL diberi status reachable/tidak + alasan.
- [ ] Pipeline CI/CD diperiksa terhadap daftar di atas; temuan punya baris file.
- [ ] Level SLSA dilaporkan dengan bukti (provenance/signature).
- [ ] Bila relevan: kewajiban pelaporan CRA dipetakan (24 jam/72 jam) dan kanal ENISA dicatat.
- [ ] Semua perintah + versi alat tercatat agar bisa diulang.

## Sumber

- OSV-Scanner v2 release: <https://github.com/google/osv-scanner/releases/tag/v2.0.0>
- OSV-Scanner migration guide v1→v2: <https://google.github.io/osv-scanner/migration-guide.html> (dibuka 2026-12-21)
- OSV-Scanner v2.7.0: <https://github.com/google/osv-scanner/releases/tag/v2.7.0> (dibuka 2026-12-21)
- SLSA v1.1 levels: <https://slsa.dev/spec/v1.1/levels> (dibuka 2026-12-21)
- CRA Article 14 praktik: <https://nobreachsecurity.com/guides/cyber-resilience-act/cra-article-14-reporting-in-practice> (dibuka 2026-12-21)
- `references/sbom-sca-methodology.md` — metodologi SBOM + SCA
- `references/cicd-pipeline-security.md` — audit pipeline CI/CD
