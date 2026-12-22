---
name: istio-traffic-management
description: "Use when Istio routes, splits or breaks service traffic."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Istio traffic management

Panduan praktis traffic management Istio di produksi: routing berbasis host/header, split
bobot canary, circuit breaker, retry/timeout, dan traffic mirroring. Semua aturan bekerja lewat
Envoy sidecar; tidak ada perubahan kode aplikasi, tetapi salah menempelkan `host`/`subset` atau
mengurutkan rule akan menghasilkan 503 atau rute yang tidak pernah cocok.

## When to Use

- Use when mengatur routing service-to-service (`VirtualService` + `DestinationRule`) di mesh.
- Use when canary/blue-green dengan split bobot, A/B by header, atau mirroring untuk uji beban.
- Use when perlu circuit breaker/outlier detection, retry, timeout, atau fault injection.
- Use when `istioctl analyze` menunjukkan peringatan dan perlu memilah mana yang benar-benar
  memutus traffic.
- Bukan untuk: instalasi/upgrade Istio itu sendiri, ingress TLS di luar mesh, atau routing
  non-Kubernetes. Untuk deploy manifest lewat Git gunakan `gitops-workflow`.

## Alur kerja

1. **Klarifikasi**: service, namespace, tujuan (routing/canary/resilience), versi Istio
   (`istioctl version`), dan siapa yang boleh menerima traffic.
2. **Label dulu**: pastikan Pod punya label versi (mis. `version: v1`/`v2`) karena subset
   `DestinationRule` memilih lewat label.
3. **DestinationRule**: definisikan `subsets` + `trafficPolicy` (connection pool, outlier
   detection, TLS). Tanpa subset yang cocok, route ke subset gagal 503.
4. **VirtualService**: urutan `http` penting — rule pertama yang cocok menang. Selalu sediakan
   route default di akhir.
5. **Terapkan** dan baca ulang resource; cek `istioctl analyze` untuk konflik.
6. **Buktikan**: kirim request nyata (curl berulang) dan lihat bobot/header; gunakan
   `istioctl proxy-config routes` untuk melihat tabel Envoy.
7. **Rilis bertahap**: mulai 5-10%, naikkan, dan siapkan rollback (ubah bobot ke 0 atau hapus
   rule) sebelum 100%.

## Perintah nyata

```bash
# konteks & versi
kubectl config current-context
istioctl version
istioctl analyze -n bookinfo

# terapkan aturan lalu periksa
kubectl apply -f virtual-service-reviews.yaml
kubectl apply -f destination-rule-reviews.yaml
kubectl get virtualservice,destinationrule -n bookinfo
istioctl analyze -n bookinfo

# lihat tabel route Envoy di sidecar (bukan sekadar YAML)
istioctl proxy-status
istioctl proxy-config routes deploy/productpage-v1 -n bookinfo
istioctl proxy-config clusters deploy/productpage-v1 -n bookinfo | grep reviews

# uji bobot: 20 request, hitung versi yang menjawab
for i in $(seq 1 20); do
  curl -s -o /dev/null -w '%{http_code}\n' "http://$GATEWAY_URL/productpage?x=$i"
done
```

```yaml
# Routing by header (contoh bookinfo)
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: reviews-route
  namespace: bookinfo
spec:
  hosts:
    - reviews
  http:
    - match:
        - headers:
            end-user:
              exact: jason
      route:
        - destination:
            host: reviews
            subset: v2
    - route:
        - destination:
            host: reviews
            subset: v1
---
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: reviews-destination
  namespace: bookinfo
spec:
  host: reviews
  subsets:
    - name: v1
      labels:
        version: v1
    - name: v2
      labels:
        version: v2
    - name: v3
      labels:
        version: v3
```

```yaml
# Canary 90/10
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: my-service-canary
spec:
  hosts:
    - my-service
  http:
    - route:
        - destination:
            host: my-service
            subset: stable
          weight: 90
        - destination:
            host: my-service
            subset: canary
          weight: 10
---
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: my-service-dr
spec:
  host: my-service
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: UPGRADE
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 60s
  subsets:
    - name: stable
      labels:
        version: stable
    - name: canary
      labels:
        version: canary
```

```yaml
# Retry + timeout: batasi retry, jangan menggandakan beban
http:
  - route:
      - destination:
          host: my-service
          subset: stable
    retries:
      attempts: 3
      perTryTimeout: 2s
      retryOn: connect-failure,refused-stream,503
    timeout: 8s
```

```yaml
# Mirroring: kirim salinan ke v2 tanpa menjawab klien
http:
  - route:
      - destination:
          host: my-service
          subset: stable
    mirror:
      host: my-service
      subset: canary
    mirrorPercentage:
      value: 100.0
```

## Jebakan

- **`host` harus cocok dengan nama service** (short name dalam namespace yang sama, atau FQDN
  `reviews.bookinfo.svc.cluster.local`). Salah host = aturan diabaikan, bukan error.
- **Subset harus ada di DestinationRule dengan label yang benar-benar ada di Pod**; kalau tidak,
  request 503 `no healthy upstream`. Cek `istioctl proxy-config clusters`.
- **Urutan `http` menentukan**: rule header harus sebelum rule default; kalau tidak, default
  menangkap semua.
- **Tanpa route default** di akhir, request yang tidak cocok bisa mendapat 404 dari Envoy.
- **Retry memperbanyak beban**: `attempts: 3` berarti sampai 3 percobaan ke upstream yang sedang
  sakit; selalu `perTryTimeout` + `timeout` total, dan batasi `retryOn`.
- **Outlier detection bukan circuit breaker HTTP biasa**: ia mengeluarkan host dari pool setelah
  error berurutan; butuh `interval`/`baseEjectionTime` yang masuk akal, dan `maxEjectionPercent`
  agar tidak mengeluarkan seluruh pool.
- **Mirror ke produksi** berbahaya: salinan 100% bisa menulis data ganda atau membebani DB;
  arahkan ke subset uji dan mulaikan persentase kecil.
- **Fault injection di produksi** bisa memutus pengguna; khususkan header/persentase dan hapus
  setelah uji.
- **`kubectl apply` sukses bukan bukti**: controller bisa menolak secara diam-diam saat konflik;
  `istioctl analyze` + tabel route Envoy adalah bukti.
- **Canary tanpa metrik** hanya menebak; siapkan error rate/latency sebelum menaikkan bobot.

## Verifikasi

- `istioctl analyze -n <ns>` tanpa error untuk resource yang diubah (warning dicatat).
- `istioctl proxy-config routes`/`clusters` menunjukkan subset dan bobot sesuai.
- Request nyata: header `end-user: jason` → v2; tanpa header → v1; hitung 20 request untuk
  canary mendekati bobot.
- `istioctl proxy-status` semua sidecar `SYNCED`.
- Uji negatif: ubah subset ke label yang tidak ada → 503; kembalikan → normal. Ini membuktikan
  aturan benar-benar aktif.
- Rollback teruji: bobot 100% ke stable dan request kembali normal.

## Rujukan

- `references/asli.md`

## Sumber

- https://istio.io/latest/docs/concepts/traffic-management/ — model routing, retry, timeout, circuit breaking.
- https://istio.io/latest/docs/tasks/traffic-management/request-routing/ — contoh VirtualService/DestinationRule dan urutan aturan.
- https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/ — connection pool dan outlier detection.
- https://istio.io/latest/docs/tasks/traffic-management/mirroring/ — traffic mirroring dan batasnya.
