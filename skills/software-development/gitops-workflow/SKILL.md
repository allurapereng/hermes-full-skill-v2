---
name: gitops-workflow
description: "Use when Argo CD or Flux syncs Kubernetes from Git."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# GitOps workflow

GitOps untuk Kubernetes: seluruh state keinginan ada di Git, controller menarik dan
merekonstruksinya. Skill ini menyiapkan repo, memasang Argo CD atau Flux dengan versi terpin,
mengatur promosi environment, dan membuktikan sinkronisasi/rollback lewat status controller —
bukan lewat `kubectl apply` manual.

## When to Use

- Use when memasang Argo CD atau Flux di cluster, atau memilih salah satunya untuk satu repo.
- Use when mendesain layout repo multi-environment (staging/prod) dan aturan promosi.
- Use when `Application`/`Kustomization` terus `OutOfSync`, `Degraded`, atau gagal sync.
- Use when perlu rollback, canary/progressive delivery, atau narasi insiden "apa yang berubah".
- Use when menyimpan secret di repo dan butuh Sealed Secrets/External Secrets.
- Bukan untuk: deploy sekali jalan dengan `kubectl apply`/Helm manual, aplikasi non-Kubernetes,
  atau sekadar membangun image di CI (itu pipeline build). Untuk rilis bertahap di dalam pod
  gunakan Argo Rollouts/Flagger di skill terkait; untuk cluster Azure Local pakai `azure-local`.

## Alur kerja

1. **Pilih controller**: Argo CD untuk UI/Application CRD dan multi-cluster app-of-apps; Flux
   untuk controller Git-native dan ringan (kustomize/helm-controller). Jangan pasang keduanya
   untuk mengelola set resource yang sama.
2. **Layout repo**: `apps/<env>/<app>/`, `infrastructure/`, dan `clusters/<env>/` untuk Flux.
   Satu environment satu branch/folder; jangan copy-paste manifest ke tiap env.
3. **Install terpin**: ambil manifest rilis versi tertentu (bukan `latest`), review lokal,
   `kubectl apply` ke namespace `argocd`/`flux-system`. Catat versi di commit.
4. **Batas akses**: buat `AppProject` (Argo) atau `Kustomization` + service account (Flux) dengan
   `sourceRepos` dan `destinations` minimum; RBAC repo Git.
5. **Sinkronisasi**: automated sync (`prune`, `selfHeal`) hanya untuk non-prod; prod lewat PR +
   manual sync atau SyncWindow. Ini mencegah hotfix manual dihapus.
6. **Secret**: Sealed Secrets (commit terenkripsi) atau External Secrets Operator; jangan
   plaintext `Secret` di Git. Kunci enkripsi tidak pernah masuk repo.
7. **Promosi & rilis bertahap**: image tag immutable (digest), lalu Argo Rollouts/Flagger canary
   dengan langkah `setWeight`/`pause`.
8. **Verifikasi & rollback**: `argocd app get`/`flux get kustomizations` harus `Synced`+`Healthy`;
   rollback dengan `git revert` commit yang salah, biarkan controller merekonsiliasi.

## Perintah nyata

```bash
# Argo CD: pasang manifest terpin yang sudah di-review (contoh nama berkas)
kubectl create namespace argocd
kubectl apply -n argocd -f ./argocd-v2.13.0-manifest.yaml
kubectl -n argocd wait --for=condition=Available deploy/argocd-server --timeout=300s
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath='{.data.password}' | base64 -d; echo

# CLI: login lalu periksa dan sinkronkan aplikasi
argocd login <argocd-host> --username admin
argocd app list
argocd app get my-app -o json | jq '{sync:.status.sync.status, health:.status.health.status}'
argocd app diff my-app
argocd app sync my-app --timeout 300
argocd app wait my-app --health --timeout 600
argocd app history my-app
```

```yaml
# argocd/applications/my-app.yaml — automated hanya untuk staging
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-app
  namespace: argocd
spec:
  project: team-a
  source:
    repoURL: https://github.com/org/gitops-repo
    targetRevision: 9f2c1ab          # pin commit/tag, bukan main
    path: apps/staging/my-app
  destination:
    server: https://kubernetes.default.svc
    namespace: staging
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```yaml
# AppProject: batasi repo dan cluster tujuan
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: team-a
  namespace: argocd
spec:
  sourceRepos:
    - https://github.com/org/gitops-repo
  destinations:
    - namespace: staging
      server: https://kubernetes.default.svc
  clusterResourceWhitelist:
    - group: ''
      kind: Namespace
```

```yaml
# Rollout canary (Argo Rollouts) — langkah eksplisit, bukan 100% langsung
spec:
  strategy:
    canary:
      steps:
        - setWeight: 20
        - pause: {duration: 1m}
        - setWeight: 50
        - pause: {duration: 2m}
        - setWeight: 100
```

```bash
# Flux: cek prasyarat, pasang versi terpin, lihat status
flux check --pre
flux install --version=v2.5.0 --export > ./flux-v2.5.0.yaml   # review dulu sebelum apply
flux get kustomizations --all-namespaces
flux get helmreleases --all-namespaces
flux reconcile kustomization apps --with-source
flux logs --level=error --all-namespaces
```

## Jebakan

- **Auto-sync + `prune: true` di prod** menghapus hotfix manual dan resource yang tidak ada di
  Git. Batasi automated sync ke staging; prod pakai PR + manual sync/SyncWindow.
- **Rollback Argo CD tidak bisa saat automated sync aktif** (dokumentasi resmi). Rollback yang
  benar adalah `git revert` lalu biarkan sync; `argocd app rollback` untuk aplikasi manual-sync.
- **`selfHeal`** mengembalikan perubahan `kubectl edit`/scale manual dalam ±3 menit; perubahan
  darurat harus lewat Git atau sync dimatikan sementara secara sadar.
- **Application `Degraded` palsu** karena field default dari admission webhook membuat diff
  terus ada; pakai `ignoreDifferences` yang sempit (jangan `ignoreDifferences: all`).
- **CRD harus ada sebelum CR**: pasang CRD via sync-wave negatif atau aplikasi terpisah; kalau
  tidak, sync gagal dengan `no matches for kind`.
- **Finalizer Application** menahan penghapusan namespace; hapus finalizer hanya setelah yakin
  controller sudah tidak mengelola resource.
- **Reconciliation default ±120 detik + jitter 60 detik** (maks 3 menit), jadi "sudah push tapi
  belum berubah" bukan bukti gagal — cek `argocd app get` atau `flux get`.
- **Secret plaintext** di Git permanen di riwayat; rotasi dan bersihkan, jangan hanya hapus di
  commit berikutnya.
- **`targetRevision: main`** membuat rilis tidak reproducible; pin tag/commit dan promosikan
  dengan perubahan satu baris.
- **Dua controller pada resource sama** (Argo + Flux) saling menimpa; pilih satu pemilik.

## Verifikasi

Selesai bila semua benar:

- `kubectl get applications -n argocd` atau `flux get kustomizations -A` menunjukkan `Synced`
  dan `Healthy` untuk aplikasi yang diubah.
- `argocd app get <app>` (atau `flux get`) dicek dua kali berurutan; status tetap stabil.
- Uji negatif: ubah satu field di cluster dengan `kubectl edit` → status jadi `OutOfSync`
  (atau kembali sendiri bila `selfHeal`), lalu pulihkan.
- `argocd app history`/`git log` menunjukkan commit yang benar-benar terpasang.
- Tidak ada `Secret` plaintext dan tidak ada `targetRevision: main` di path prod.
- Rollback teruji: `git revert` satu commit → sync → status kembali sehat.

## Rujukan

- `references/asli.md`
- `references/argocd-setup.md`
- `references/sync-policies.md`

## Sumber

- https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/ — sync otomatis, batasan rollback, interval rekonsiliasi.
- https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/ — ApplicationSet untuk banyak cluster/environment.
- https://fluxcd.io/flux/concepts/ — konsep GitOps, source controller, rekonsiliasi, Flagger.
- https://opengitops.dev/ — lima prinsip GitOps yang dirujuk Flux.
