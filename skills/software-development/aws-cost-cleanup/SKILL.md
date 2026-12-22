---
name: aws-cost-cleanup
description: "Find and remove unused AWS resources safely."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [aws, finops, cost, cleanup, ebs, s3, cli]
triggers:
  - mencari resource AWS yang tidak terpakai untuk menurunkan tagihan
  - membersihkan EBS volume, snapshot, EIP, atau multipart upload yang menggantung
  - membuat laporan dampak biaya sebelum penghapusan
dependencies:
  - aws cli v2 dengan kredensial yang boleh describe
  - izin hapus (ec2:DeleteVolume, ec2:ReleaseAddress, s3:PutLifecycleConfiguration) hanya saat eksekusi
  - AWS Cost Explorer API untuk kalkulasi dampak (opsional)
metadata:
  hermes:
    category: software-development
    tags: [aws, finops, cost, cleanup, ebs, s3]
    related_skills: [aws-advisor-cost-optimization, aws-cdk-development, vps-housekeeping-and-resource-audit]
---

# AWS cost cleanup — identifikasi dan hapus resource yatim

Alur empat fase: discovery read-only, validasi, eksekusi dengan dry-run lebih
dulu, verifikasi. Target umum: EBS `available`, snapshot lama, multipart upload
S3 tak selesai, versi lama di bucket berversi, EC2 stopped lama, AMI/snapshot
tak terpakai, EIP tak terasosiasi, ELB/NAT/ENI yatim.

## When to use

- Tagihan AWS naik dan curiga ada EBS volume, snapshot, atau EIP yang tidak terpakai.
- Perlu laporan dampak biaya dan daftar kandidat hapus sebelum mulai menghapus.
- Multipart upload S3 atau versi lama menumpuk dan butuh aturan lifecycle.
- Ingin memasang pembersihan berkala (lambda/cron) setelah prosedur manual terbukti.

**Bukan untuk:** rightsizing instance/keluarga instance yang sedang dipakai
(pakai Compute Optimizer/rekomendasi); mengubah desain arsitektur; menghapus
resource di akun yang tidak punya izin atau tanpa persetujuan pemilik.

## Langkah kerja

1. **Discovery (read-only).** Kumpulkan kandidat dengan `describe-*`; gunakan paginasi (`--max-items`/`--starting-token` atau `--no-paginate` sadar risiko throttle). Simpan keluaran ke file.
2. **Validasi.** Cocokkan dengan pemilik tag, CloudTrail/Config, dependency (AMI→snapshot, volume→instance, EIP→ENI), dan umur. Pastikan benar-benar yatim.
3. **Laporan dampak biaya.** Hitung dari Pricing/Cost Explorer; tandai estimasi vs aktual.
4. **Dry-run.** Cetak daftar "would delete"; minta persetujuan pemilik resource.
5. **Eksekusi.** Mulai dari satu resource, lalu perluas; snapshot volume sebelum hapus bila ragu.
6. **Verifikasi.** Ulangi `describe-*` untuk memastikan hilang; cek tagihan beberapa hari kemudian.
7. **Otomatisasi (opsional).** Lifecycle S3 untuk multipart upload; Lambda/cron hanya setelah alur manual stabil.

## Contoh

```bash
# EBS yatim
aws ec2 describe-volumes \
  --filters Name=status,Values=available \
  --query 'Volumes[*].[VolumeId,Size,CreateTime,AvailabilityZone]' \
  --output table

# Snapshot lebih dari 90 hari (filter tanggal di sisi klien)
aws ec2 describe-snapshots --owner-ids self \
  --query 'Snapshots[?StartTime<=`2026-09-01`].[SnapshotId,StartTime,VolumeSize]' \
  --output table

# EIP tak terasosiasi
aws ec2 describe-addresses \
  --query 'Addresses[?AssociationId==null].[AllocationId,PublicIp]' \
  --output table

# Hapus satu volume setelah dry-run dan persetujuan
aws ec2 delete-volume --volume-id vol-0123456789abcdef0

# Abort multipart upload > 7 hari lewat lifecycle
aws s3api put-bucket-lifecycle-configuration --bucket BUCKET --lifecycle-configuration '{
  "Rules":[{"ID":"abort-mpu","Status":"Enabled",
    "AbortIncompleteMultipartUpload":{"DaysAfterInitiation":7}}]}'
```

## Edge case

- **Paginasi**: `describe-volumes`/`describe-snapshots` bisa ter-throttle; selalu paginasi, jangan `--no-paginate` pada daftar besar.
- **Snapshot dipakai AMI**: menghapus snapshot dapat merusak AMI; cek `describe-images`/`ImageId` sebelum hapus.
- **Bucket berversi**: objek lama tetap dikenai biaya; aturan lifecycle `NoncurrentVersionExpiration` diperlukan, bukan hanya abort MPU.
- **EBS masih terpasang/terkunci**: `delete-volume` gagal bila status bukan `available`; detach dulu.
- **Multi-akun/region**: ulangi per region dan per profil; jangan berasumsi default region.
- **Opt-in region**: resource tidak terlihat bila region belum diaktifkan; cek `ec2:DescribeRegions`.
- **Cost Explorer belum aktif**: laporan dampak memakai Pricing Calculator/estimasi, sebut keterbatasannya.
- **Resource bertag penting**: jangan hapus yang punya tag `DoNotDelete`/owner aktif tanpa konfirmasi.

## Guardrail

- Fase discovery wajib read-only; tidak ada perintah `delete-*` sebelum dry-run disetujui.
- Jangan menghapus massal tanpa daftar eksplisit, pemilik, dan bukti tidak terpakai.
- Jangan mengubah lifecycle bucket produksi tanpa tahu versi/prefix yang terdampak.
- Jangan menempelkan ID akun/kredensial ke laporan.

## Kriteria selesai

- Daftar kandidat + bukti yatim + estimasi biaya tersimpan dan disetujui.
- Penghapusan terverifikasi oleh `describe-*` ulang; kegagalan dilaporkan apa adanya.
- Aturan lifecycle terpasang dan tervalidasi dengan `get-bucket-lifecycle-configuration`.

## Sumber

- https://docs.aws.amazon.com/prescriptive-guidance/latest/optimize-costs-microsoft-workloads/ebs-delete-ebs-volumes.html
- https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html
