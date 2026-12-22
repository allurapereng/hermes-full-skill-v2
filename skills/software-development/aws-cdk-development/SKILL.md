---
name: aws-cdk-development
description: "Use when building or reviewing AWS CDK v2 stacks."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# AWS CDK development

Panduan kerja AWS CDK v2: merancang construct, menulis stack TypeScript/Python, memvalidasi
dengan cdk-nag, dan membaca `cdk diff` sebelum menyentuh akun. Inti masalahnya bukan sintaks —
CDK menjalankan kode kamu saat synth, jadi kesalahan nama resource dan perubahan replacement
baru terlihat dari template, bukan dari editor.

## When to Use

- Use when membuat, merefaktor, atau me-review stack/construct CDK v2 (TypeScript, Python, Java,
  C#/Go), termasuk Lambda `NodejsFunction`/`PythonFunction`.
- Use when `cdk synth`/`cdk diff` menghasilkan replacement, drift, atau temuan `cdk-nag` yang
  harus dipilah mana yang sah dan mana yang harus diperbaiki.
- Use when mengubah CloudFormation manual ke CDK, atau memeriksa apakah sebuah construct
  mendukung fitur/region tertentu sebelum dipakai.
- Use when stack dipakai ulang di beberapa environment dan penamaan eksplisit mulai bentrok.
- Bukan untuk: Terraform/CDKTF, CloudFormation template tulisan tangan tanpa CDK, atau kode
  aplikasi yang berjalan di dalam Lambda di luar konteks infrastruktur. Untuk deploy aplikasi
  ke Kubernetes gunakan `gitops-workflow`; untuk query biaya/Advisor gunakan skill Azure/cost
  yang sesuai.

## Alur kerja

1. **Pin versi**: catat `node -v`, `npx aws-cdk --version`, dan versi `aws-cdk-lib` di
   `package.json`. Jangan mencampur contoh CDK v1 dengan proyek v2.
2. **Design**: daftar resource + hubungannya, lalu cek ketersediaan fitur/region di dokumentasi
   AWS (atau MCP dokumentasi bila ada) sebelum menulis konstruk.
3. **Implement**: pakai construct L2/L3; biarkan CDK memberi nama fisik (`functionName` tidak
   diisi) agar stack bisa dipasang paralel dan diulang tanpa bentrok.
4. **Validate**: `cdk synth`, lalu `cdk-nag` (`AwsSolutionsChecks`) dan suppression hanya dengan
   alasan yang bisa diaudit.
5. **Test**: unit test assertion (`hasResourceProperties`) + snapshot; kasus negatif harus
   gagal seperti yang diharapkan.
6. **Diff**: `cdk diff` — baca baris `replace`/`destroy` untuk resource stateful (RDS, S3, EFS,
   Cognito user pool). Diff kosong belum tentu aman bila context lookup berubah.
7. **Deploy**: hanya setelah review diff, akun/region, dan biaya; `--require-approval broadening`
   (default) di lokal, perubahan IAM/permission di-review terpisah.
8. **Verify**: cek stack `CREATE_COMPLETE`/`UPDATE_COMPLETE` dan resource nyata, bukan hanya
   exit code `cdk deploy`.

## Perintah nyata

```bash
# versi & inisialisasi proyek (TypeScript)
node -v
npx --yes aws-cdk@2 --version
npx cdk init app --language typescript

# sekali per akun/region: bootstrap (wajib untuk asset & Lambda bundling)
npx cdk bootstrap aws://<ACCOUNT_ID>/<REGION>

# siklus lokal: daftar stack, synth, diff, test
npx cdk ls
npx cdk synth --quiet
npx cdk diff --strict
npx jest --silent
```

```ts
// bin/app.ts — cdk-nag aspek global (v2)
import { App, Aspects } from 'aws-cdk-lib';
import { AwsSolutionsChecks } from 'cdk-nag';

const app = new App();
Aspects.of(app).add(new AwsSolutionsChecks({ verbose: true }));
```

```ts
// suppression: id aturan + alasan konkret, bukan "known issue"
import { NagSuppressions } from 'cdk-nag';

NagSuppressions.addResourceSuppressions(bucket, [
  { id: 'AwsSolutions-S1', reason: 'Bucket ini sendiri tujuan access log; logging ganda tidak dipakai.' },
]);
```

```ts
// Lambda bundling: jangan set functionName; serahkan nama ke CDK
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';

new NodejsFunction(this, 'MyFunction', {
  entry: 'lambda/handler.ts',
  handler: 'handler',
  // bundling + transpile ditangani; nama fisik dihasilkan CDK
});
```

```ts
// PythonFunction butuh @aws-cdk/aws-lambda-python-alpha (versi alpha, pin ke versi cdk-lib)
import { PythonFunction } from '@aws-cdk/aws-lambda-python-alpha';
new PythonFunction(this, 'PyFn', { entry: 'lambda', index: 'handler.py', handler: 'handler' });
```

## Jebakan

- **`functionName` eksplisit** memblokir replacement mulus dan bikin dua stack/region bentrok.
  Hapus; kalau nama harus stabil untuk integrasi eksternal, dokumentasikan sebagai pengecualian.
- **`cdk deploy` tanpa bootstrap** gagal di asset/SSM parameter; bootstrap per akun+region.
- **`cdk synth` mengeksekusi kode proyek** dan bisa memanggil context provider (lookup akun).
  Jangan synth proyek yang tidak dipercaya di mesin berisi kredensial; batasi `--no-lookups`
  bila context tidak diperlukan.
- **Exit code `cdk diff`**: tanpa `--strict`, diff tetap exit 0 meski ada perubahan; dengan
  `--strict` perbedaan menghasilkan exit 1. CI yang menganggap exit 1 sebagai error akan gagal
  pada diff yang normal — baca output, bukan hanya status.
- **cdk-nag suppression berlapis**: suppression di stack tidak menutup aturan resource anak;
  pakai `addResourceSuppressions`/`addStackSuppressions` di level yang tepat dan isi `reason`.
- **Asset hash / lockfile berubah** membuat diff membesar tanpa perubahan arsitektur; cek
  `package-lock.json`/`requirements.txt` sebelum menyimpulkan regresi.
- **Stateful resource**: tanpa `RemovalPolicy.RETAIN` (S3, log group, table) penghapusan stack
  ikut menghapus data. `cdk destroy` bukan undo.
- **Cross-stack reference** mengunci export; mengubah nama export memutus stack konsumen.
  Untuk coupling longgar pakai SSM parameter/`CfnOutput` diakui sebagai kontrak.
- **Context lookup menghasilkan nilai berbeda per environment** (VPC default, AZ, AMI). Simpan
  `cdk.context.json` di repo atau nilai jadi parameter; jangan biarkan synth "menebak".
- **`--require-approval never`** di CI hanya untuk lingkungan yang memang sudah di-gate review
  terpisah; jangan dipakai sebagai jalan pintas melewati review IAM.

## Verifikasi

Selesai bila semua benar:

- `npx cdk synth --quiet` exit 0 dan `cdk.out/` berisi template yang diharapkan.
- `npx cdk diff` menunjukkan hanya perubahan yang dimaksud; tidak ada `replace` tak terduga
  pada resource stateful.
- `npx jest` lulus, termasuk satu assertion negatif yang sengaja salah.
- Tidak ada `functionName`, `bucketName`, atau nama fisik lain yang di-hardcode kecuali terdokumentasi.
- Setiap suppression cdk-nag punya `reason` konkret; hitung ulang jumlah temuan sebelum/sesudah.
- `scripts/validate-stack.sh` hanya dijalankan pada proyek yang sudah di-review (script menjalankan
  `cdk synth` di direktori proyek, bisa menulis `cdk.out` dan memanggil lookup AWS).

## Rujukan

- `references/asli.md`
- `references/cdk-patterns.md`
- `scripts/validate-stack.sh`

## Sumber

- https://docs.aws.amazon.com/cdk/v2/guide/home.html — konsep construct/stack/app dan bahasa yang didukung.
- https://docs.aws.amazon.com/cdk/v2/guide/testing.html — pola unit test dan assertion template.
- https://github.com/cdklabs/cdk-nag — paket aturan `AwsSolutionsChecks` dan cara suppression.
- https://github.com/zxkane/aws-skills — sumber asli skill ini (commit terpin di UPSTREAM-NOTICE.md).
