---
name: k8s-security-policies
description: "Use when hardening Kubernetes pod and network policy."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [kubernetes, security, pod-security, network-policy, rbac]
triggers:
  - "configure pod security standards namespace"
  - "write Kubernetes network policy"
  - "least privilege RBAC service account"
dependencies: [kubectl]
metadata:
  hermes:
    category: software-development
---

# K8s security policies

## When to use

- Mengonfigurasi Pod Security Standards (PSS) tingkat namespace.
- Menulis NetworkPolicy ingress/egress untuk segmentasi.
- Menerapkan RBAC least-privilege, admission control (OPA Gatekeeper/Kyverno), dan pembatasan container (non-root, read-only rootfs, drop capabilities).

**Bukan untuk:** mengelola cluster dari nol, audit aplikasi dalam container, atau mengganti CNI yang tidak mendukung NetworkPolicy.

## Langkah kerja

1. Tentukan profil per namespace: `privileged`, `baseline`, atau `restricted`. Terapkan label:
   ```bash
   kubectl label --overwrite ns restricted-ns      pod-security.kubernetes.io/enforce=restricted      pod-security.kubernetes.io/audit=restricted      pod-security.kubernetes.io/warn=restricted
   ```
   Uji dulu dengan `warn`/`audit` sebelum `enforce`.
2. NetworkPolicy: pastikan CNI mendukung penegakan. Mulai dari default-deny ingress/egress per namespace, lalu izinkan selektif (label pod/namespace, port, `ipBlock` dengan `except`).
3. RBAC: utamakan Role/RoleBinding per namespace; jangan gunakan wildcard; jangan berikan `cluster-admin` ke service account. Matikan automount token bila tidak perlu.
4. Container hardening: `runAsNonRoot`, `readOnlyRootFilesystem`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault`.
5. Admission control: pasang kebijakan OPA Gatekeeper/Kyverno untuk menolak pelanggaran yang tidak bisa dicegah PSS.
6. Monitoring & verifikasi: audit logging, scan image, dan uji dengan `kubectl auth can-i --as=system:serviceaccount:<ns>:<sa> ...`; jalankan policy di namespace uji lebih dulu.

## Contoh

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: restricted-ns
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: app
spec:
  podSelector: {}
  policyTypes: [Ingress]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
  namespace: app
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list"]
```

## Edge case

- NetworkPolicy bersifat aditif (tidak ada aturan "deny"); default-deny + allow spesifik adalah pola yang benar.
- Lalu lintas ke/dari node tempat Pod berjalan selalu diizinkan, terlepas dari IP Pod/node.
- Namespace sistem (kube-system, DNS) perlu aturan izin DNS/egress agar tidak ikut terputus.
- Pod Security Admission GA di v1.25; label PSS hanya berlaku untuk namespace berlabel (atau cluster-level bila diaktifkan).
- `kubectl auth can-i` perlu konteks/klaster yang benar; hasil "yes" bisa berasal dari binding lain.
- Perubahan `enforce` dapat menolak Pod baru; cek audit/warn log dulu.

## Guardrail

- Jangan menerapkan `enforce=restricted` ke seluruh cluster sekaligus; rolling per namespace.
- Jangan memberi wildcard atau `cluster-admin` sebagai solusi cepat.
- Jangan menganggap NetworkPolicy berlaku bila CNI tidak mendukung.
- Jangan menghapus label/aturan lama tanpa backup manifest.

## Kriteria selesai

- Label PSS terpasang dan Pod uji ditolak/diterima sesuai profil.
- NetworkPolicy default-deny + allow spesifik diuji (`kubectl describe`/konektivitas).
- RBAC dibuktikan dengan `kubectl auth can-i` untuk sa positif dan negatif.
- Manifest tersimpan dan lolos `kubectl apply --dry-run=server`.

## Sumber

- https://kubernetes.io/docs/tutorials/security/ns-level-pss/ — label PSS tingkat namespace, PSA GA 1.25.
- https://kubernetes.io/docs/concepts/services-networking/network-policies/ — selector, ingress/egress, ipBlock, syarat CNI, pengecualian node.
- https://kubernetes.io/docs/concepts/security/rbac-good-practices/ — least privilege, hindari wildcard, RoleBinding per namespace.
- Templat lokal: `assets/network-policy-template.yaml`, `references/rbac-patterns.md`.
