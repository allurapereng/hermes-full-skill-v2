---
name: cloud-k8s
description: "Use when auditing cloud, container, or Kubernetes."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, cloud, kubernetes, imds, container-escape, rbac]
triggers:
  - "audit RBAC Kubernetes"
  - "cek IMDS / metadata SSRF di cloud"
  - "nilai container escape privileged"
dependencies: [kubectl, awscli, trivy, curl]
metadata:
  hermes:
    category: security
    tags: [cloud, kubernetes, container, iam]
    related_skills: [supply-chain-security, attack-chain, api-security]
---

# Cloud / Container / Kubernetes Security

Penilaian keamanan cloud yang berizin: mulai dari **identitas dan izin**, bukan dari port scan.
Tiga lapis yang diperiksa: control plane (IAM, metadata, storage), container runtime, dan Kubernetes
(RBAC, workload, admission).

## When to use

- Ada akun cloud, cluster Kubernetes, atau container image dalam scope.
- Perlu menilai IMDS/SSRF, IAM over-privilege, bucket publik, atau RBAC yang terlalu luas.
- Perlu menilai risiko container escape: privileged, hostPath, capabilities, host namespace.
- Bukan untuk: aplikasi web di dalam cluster (pakai `api-security`); audit gambar firmware
  (pakai `hardware-security`); pengujian tanpa izin akun secara tertulis.

## Pagar & batas

- Hanya akun/cluster/namespace yang diizinkan; jangan memindai tenant lain.
- **Tanpa operasi destruktif:** jangan hapus workload, jangan `kubectl drain`, jangan mengubah IAM.
- Untuk membuktikan akses, gunakan read-only (`get`, `describe`, `auth can-i`); eksploitasi ke
  node hanya dengan izin dan di lingkungan uji.
- Jangan mengekstrak atau mengirim data pelanggan; buktikan akses dengan nama/metadata saja.
- Kredensial (AK/SK, token) dimask di laporan; jangan pernah commit.

## Langkah kerja

1. **Identitas.** Tentukan siapa Anda: `aws sts get-caller-identity` (AWS), `az account show` (Azure),
   `gcloud config list` (GCP), `kubectl auth whoami` / `kubectl config current-context`.
2. **Batas lingkup.** Catat akun, region, cluster, namespace. `kubectl auth can-i --list` dan
   `kubectl auth can-i --list -n <ns>` menunjukkan izin efektif; bandingkan dengan ekspektasi.
3. **Cloud control plane.** IAM user/role/policy: cari `*:*`, `iam:PassRole`, `sts:AssumeRole`.
   Storage: `aws s3 ls`, cek ACL dan kebijakan bucket. Jangan list objek yang tidak perlu.
4. **IMDS.** IMDSv1 = GET ke `http://169.254.169.254/latest/meta-data/iam/security-credentials/`.
   IMDSv2 wajib `PUT /latest/api/token` dulu (header `X-aws-ec2-metadata-token-ttl-seconds`)
   lalu kirim token di header `X-aws-ec2-metadata-token`. PUT ke path berversi akan 403 — itu perilaku
   benar, bukan error.
5. **Container/runtime.** `kubectl get pod -o json` lalu periksa `privileged`, `hostPath`,
   `hostPID`, `hostNetwork`, `capabilities`, `runAsUser`. Cek mount `docker.sock` dan
   `allowPrivilegeEscalation`.
6. **Kubernetes RBAC.** `kubectl get roles,rolebindings,clusterroles,clusterrolebindings -A -o wide`.
   Cari wildcard `*`, akses ke `secrets`, `pods/exec`, `pods/create`, `nodes/proxy`, `impersonate`,
   `escalate`, `bind`, dan `cluster-admin` yang terlalu banyak. `system:masters` melewati semua cek.
7. **Workload & supply chain.** Image tag `:latest`, `imagePullPolicy: Always`, secret di env,
   service account default dengan automount. Jalankan `trivy image <ref>` untuk CVE.
8. **Buktikan dengan aman.** Tunjukkan izin dengan `kubectl auth can-i get secrets -n ns`; jangan
   mencetak isi secret. Untuk escape, dokumentasikan hipotesis dan uji hanya di cluster lab.

## Contoh

```bash
# Identitas & izin
aws sts get-caller-identity
kubectl auth can-i --list
kubectl auth can-i --list -n prod

# IMDSv2
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 60")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/iam/security-credentials/
# IMDSv1 (bila masih diizinkan)
curl -s http://169.254.169.254/latest/meta-data/iam/security-credentials/

# RBAC: binding berbahaya
kubectl get clusterrolebindings -o json \
  | jq -r '.items[] | select(.roleRef.name=="cluster-admin") | .metadata.name'
kubectl get clusterroles -o json \
  | jq -r '.items[] | select(.rules[]?.verbs[]?=="*") | .metadata.name' | sort -u

# Workload berisiko
kubectl get pods -A -o json | jq -r '
  .items[]
  | select(.spec.hostNetwork==true or .spec.hostPID==true
           or (.spec.containers[]?.securityContext.privileged==true)
           or (.spec.volumes[]?.hostPath != null))
  | "\(.metadata.namespace)/\(.metadata.name)"'
```

## Edge case

- **EKS Pod Identity / IRSA:** pod mungkin tidak melihat kredensial di IMDS; identitas datang dari
  webhook token. Periksa `AWS_ROLE_ARN` dan `AWS_WEB_IDENTITY_TOKEN_FILE`.
- **Hop limit:** EKS mengatur `HttpPutResponseHopLimit=1` untuk membatasi akses IMDS dari pod;
  kegagalan IMDS di pod bisa jadi hardening, bukan temuan.
- **Azure/GCP:** IMDS Azure butuh header `Metadata: true`; GCP butuh `Metadata-Flavor: Google`.
  Jangan pakai perintah AWS.
- **Buckets terenkripsi:** `aws s3 ls` gagal bukan berarti kosong; periksa kebijakan.
- **Audit log tidak lengkap:** CloudTrail data events untuk S3 tidak selalu aktif; klaim akses
  harus dari bukti langsung.
- **Snapshot/image publik:** image bisa berisi kredensial tertanam; perlakukan sebagai sampel.
- **Managed node group / Fargate:** tidak ada akses host; jalur escape berbeda.
- **Namespace yang "tidak penting":** tetap dalam scope jika boleh; tapi jangan menyimpulkan isolasi
  hanya dari namespace.

## Kriteria selesai

- [ ] Akun/cluster/namespace dan identitas penguji dicatat.
- [ ] Semua temuan punya bukti read-only yang bisa diulang.
- [ ] Tidak ada perubahan state IAM, RBAC, atau workload.
- [ ] Secret/kredensial tidak tercetak; bukti akses memakai nama/metadata.
- [ ] Rekomendasi spesifik: IMDSv2 wajib, RBAC namespace, hapus wildcard, disable automount.

## Sumber

- AWS — Access instance metadata for an EC2 instance:
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html
  (dibuka 2026-12-21) — IMDSv1 vs IMDSv2, `PUT /latest/api/token`, 403 pada path berversi.
- Kubernetes — RBAC Good Practices:
  https://kubernetes.io/docs/concepts/security/rbac-good-practices (dibuka 2026-12-21) —
  hindari wildcard, RoleBinding per namespace, `system:masters`, minimalkan token.
- Kubernetes — Pod Security Standards:
  https://kubernetes.io/docs/concepts/security/pod-security-standards (dicari) — profil
  privileged/baseline/restricted.
- Checklist internal: `references/k8s-cloud-checklist.md`.
