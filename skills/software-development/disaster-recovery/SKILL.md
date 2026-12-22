---
name: disaster-recovery
description: 'Use when planning or running DR failover and failback.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [disaster-recovery, rto, rpo, failover, runbook, aws]
triggers:
  - menetapkan RTO/RPO dan strategi DR untuk workload
  - menyusun atau menjalankan runbook failover/failback
  - menguji drill DR dan melaporkan waktu pemulihan nyata
dependencies:
  - inventaris workload, RTO/RPO, dan data residency
  - akses backup/replikasi/IaC dan DNS
  - platform target (mis. AWS) atau setara
metadata:
  hermes:
    category: software-development
    tags: [disaster-recovery, rto, rpo, failover, aws]
---

# disaster-recovery — rencanakan, jalankan, dan uji pemulihan

DR adalah trade-off antara kecepatan pulih dan infrastruktur yang dibayar.
AWS mendefinisikan empat strategi dengan biaya naik dan RTO/RPO turun:
*backup and restore* (RPO jam, RTO hingga sehari), *pilot light* (RPO menit,
RTO puluhan menit), *warm standby*, dan *multi-site active/active*. Strategi
harus dipilih per workload, diimplementasikan, dan diuji — bukan diimprovisasi
saat insiden.

## When to use

- Menyusun rencana DR untuk layanan baru atau meninjau rencana yang ada.
- Akan melakukan failover region/AZ, atau drill berkala, dan butuh urutan aman.
- Setelah insiden: mengukur RTO/RPO aktual dan menutup celah.

**Bukan untuk:** backup rutin biasa tanpa tujuan pemulihan; high availability
multi-AZ dalam satu region yang tidak menuntut failover region; menggantikan
keputusan bisnis tentang risiko dan biaya. Jangan menjalankan failover produksi
tanpa otorisasi dan tanpa rencana failback.

## Langkah kerja

1. Inventaris workload dan tetapkan tier + RTO/RPO terukur, termasuk data
   residency yang membatasi region tujuan.
2. Pilih satu dari empat strategi dan catat biaya, dependency, serta asumsi.
   Workload dengan tujuan sama memakai pola dan tooling yang sama.
3. Implementasikan backup/replikasi + IaC; pastikan restore backup pernah diuji,
   bukan hanya dibuat.
4. Tulis runbook berisi:
   - waktu deklarasi insiden, region/akun tujuan, dan status verifikasi terakhir;
   - **fence writer lama** dan producer (job/webhook), lalu verifikasi fencing;
   - promosi replica dengan prasyarat layanan; catat migration/kompatibilitas;
   - perbarui endpoint/secret database aplikasi di site DR;
   - ubah record traffic/DNS hanya setelah readiness; periksa health check;
   - verifikasi end-to-end sebelum menyatakan pemulihan; notifikasi dengan izin;
   - failback hanya setelah resinkronisasi/konsistensi dan fencing tulis.
5. Jalankan drill di lingkungan terisolasi, ukur waktu tiap langkah, bandingkan
   dengan RTO/RPO, dan catat penyimpangan.
6. Tutup celah (replikasi tertinggal, TTL DNS, kontrol plane tidak tersedia,
   secret kedaluwarsa) dan perbarui runbook.

## Contoh

```text
T+0   deklarasikan insiden; catat waktu (UTC) dan region target
T+5   fence writer/producer lama; verifikasi tidak ada tulis baru
T+15  promosikan replica; perbarui secret/endpoint aplikasi
T+25  arahkan DNS/traffic setelah health check siap
T+40  verifikasi end-to-end; catat RTO aktual; umumkan
```

Strategi yang dipilih harus cocok dengan angka, bukan sebaliknya: jika RPO
menit dan RTO puluhan menit, *pilot light* atau lebih tinggi; jika hanya butuh
pulih dalam sehari, *backup and restore* bisa cukup.

## Edge case

- Replikasi async tertinggal: promosi bisa kehilangan transaksi terakhir.
- DNS TTL panjang memperlambat switch; siapkan record/TTL lebih awal.
- Control plane region mungkin tidak tersedia saat insiden; siapkan prosedur
  yang tidak bergantung padanya.
- Backup belum pernah direstore → anggap belum terbukti.
- Split-brain bila writer lama tidak di-fence; failback bisa menduplikasi tulis.
- Data residency/regulated data bisa melarang region DR tertentu.
- Kredensial/secret DR kedaluwarsa atau tidak dirotasi.

## Guardrail

- Jangan failover tanpa fencing writer lama dan verifikasi.
- Jangan menyatakan DR siap tanpa bukti drill dan restore yang berhasil.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menganggap health check lolos sama dengan pemulihan end-to-end.
- Jangan mengabaikan kepatuhan data dan least privilege saat memperluas akses DR.

## Kriteria selesai

- RTO/RPO per workload terdokumentasi dan diukur lewat drill.
- Runbook lengkap dengan owner, langkah, dan kriteria keputusan.
- Fencing, promosi, traffic switch, verifikasi, dan failback teruji.
- Celah dan action item tercatat dengan pemilik.

## Sumber

- https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp02.html — empat strategi DR, anti-pattern
- https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-workloads-on-aws.pdf — panduan DR AWS
- https://itdock.io/resources/it-disaster-recovery-runbook — struktur runbook dan pengujian
