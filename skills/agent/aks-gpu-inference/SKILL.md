---
name: aks-gpu-inference
description: "Use when AKS GPU pods stall or KAITO stays not-ready."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, aks, gpu, kaito, inference, kubernetes]
triggers: ["Insufficient nvidia.com/gpu", "GPU pod Pending AKS", "KAITO Workspace not ready", "gpuProfile", "DCGM FB_USED", "GPU autoscaling AKS", "OOMKilled GPU model server"]
dependencies: ["kubectl", "az cli (read-only)", "akses namespace aks", "DCGM/managed GPU metrics"]
metadata:
  hermes:
    category: agent
    related_skills: ["aks-troubleshooting", "aks-network-capture", "aks-known-issues"]
---

# aks-gpu-inference

> Badan upstream utuh dipulihkan dari `microsoft/skills`; empat berkas `references/` (scheduling, observability, KAITO, cost/scaling) ikut disalin sehingga tautan tidak menggantung.

## When to use

- Pod GPU `Pending` dengan event `Insufficient nvidia.com/gpu`, atau model server mati karena OOM/VRAM.
- `KAITO Workspace` tidak `Ready`, atau node pool GPU tidak muncul saat autoscaling.
- Butuh membaca `gpuProfile`, metrik DCGM/managed GPU (port 19400, `FB_USED`/`FB_FREE`), atau gejala MIG/partitioning.
- **Bukan untuk:** setup cluster/GPU driver pertama kali (`airunway-aks-setup`), insiden non-GPU (`aks-troubleshooting`), kuota VM standalone (`azure-quotas`), atau analisis biaya umum (`hx-cost-suite`).

## Langkah kerja

1. Bind subscription, cluster, kube context, node pool, dan resource yang terdampak sebelum membaca apa pun.
2. Ambil event/status persis (`kubectl describe pod`, `kubectl get events -A --sort-by=.lastTimestamp`) dan `gpuProfile` node; catat perintah yang benar-benar dijalankan.
3. Rute sesuai gejala: [scheduling](references/gpu-scheduling.md), [observability](references/gpu-observability.md), [KAITO](references/kaito-workspaces.md), [scaling](references/gpu-cost-and-scaling.md).
4. Pisahkan OOM container/host dari kegagalan alokasi device: `OOMKilled` → cek limit/usage memori container + kondisi node; `FB_USED`/`FB_FREE` di jendela insiden → cek ukuran model vs VRAM, bukan tabel sizing.
5. Untuk KAITO not-ready: ingat Workspace dihapus tidak menghapus GPU pool; pembersihan butuh otorisasi terpisah.
6. Laporkan bukti, keyakinan, bukti yang hilang, dan serah terima ke pemilik resource. Minta izin eksplisit sebelum scale/cordon/drain/hapus/mengubah monitoring.

## Panduan lengkap (upstream, dipertahankan utuh)

### Quick Reference

| Property | Value |
|---|---|
| Best for | AKS GPU/KAITO failures |
| Evidence | Bound target, events/status, `gpuProfile`, DCGM |

### When to Use This Skill

Use for scheduling, VRAM/OOM, KAITO readiness, and workload scaling. Route
exclusions as described above.

### MCP Tools

Use a fitting host-advertised Azure read or the references' read-only queries.

### Host Capability Gate

Before executing any referenced pipeline, verify that the host authorizes
the required shell and `kubectl`/`az` commands against the bound target.
File-backed collection also requires approved artifact storage and access to
any bundled files it uses. A governed Azure CLI tool alone does not establish
these capabilities. Equivalent host reads may replace commands only where
their advertised schemas provide the required evidence.

If execution is unavailable or prohibited, say so and analyze supplied or
redacted events, status, logs, and metrics, or give the operator a scoped
collection plan. State which reads did not run and leave conclusions requiring
missing evidence unconfirmed. Never route `kubectl` through Azure MCP or
bypass host policy. The authorization requirements below still apply.

### Workflow

1. Bind subscription, cluster, kube context, pool, and affected resource.
2. Capture exact events/status and observed `gpuProfile`; state which reads ran.
3. Route to [scheduling](references/gpu-scheduling.md),
   [observability](references/gpu-observability.md),
   [KAITO](references/kaito-workspaces.md), or
   [scaling](references/gpu-cost-and-scaling.md).
4. Separate container/host OOM from device-allocation failures. For `OOMKilled`,
   correlate container memory limits/usage and node conditions. For
   Managed+Install device-memory evidence, use the exporter on port 19400 and
   incident-window `FB_USED`/`FB_FREE`; sizing tables do not establish a cause.
5. For KAITO not-ready, warn that Workspace deletion leaves its GPU pools;
   cleanup is separate and needs explicit authorization.
6. Report evidence, confidence, missing evidence, and owner handoff.

Require explicit authorization before scaling, cordon/drain, deletion,
add-on enablement, or monitoring mutation.

### Error Handling

| Condition | Response |
|---|---|
| Missing/contradictory evidence | Mark unconfirmed; request the owner/read |
| Unknown profile | Preserve evidence; do not prescribe stack repair |
| Mutation required | Propose separately and wait for authorization |

## Contoh

```bash
# baca status + event dulu (read-only)
kubectl -n <ns> get pods -o wide
kubectl -n <ns> describe pod <pod> | sed -n '/Events/,$p'
kubectl get nodes -L nvidia.com/gpu,gpu-profile -o wide
# metrik device memori di jendela insiden (managed GPU metrics)
kubectl top pod -n <ns>
# KAITO: cek Workspace dan pool yang ditinggalkan
kubectl get workspace -A
```

## Edge case

- Gejala `Pending` bisa murni taint/selector/node selector salah — cek `kubectl describe` sebelum menuduh VRAM.
- `gpuProfile` tak dikenal: jangan resepkan perbaikan stack; pertahankan bukti dan eskalasi ke pemilik node pool.
- `OOMKilled` container ≠ VRAM habis di device; keduanya butuh bukti berbeda (limit cgroup vs FB_USED).
- Menghapus KAITO Workspace tidak membersihkan node pool GPU — ini jebakan biaya yang sering terlewat.
- Metrik managed GPU butuh add-on aktif; bila tidak ada, katakan bukti tidak tersedia, jangan dikarang.

## Kriteria selesai

- Root cause disebut bersama bukti (event/status/metrik) dan perintah yang dijalankan.
- Bila mutasi diperlukan: usulan terpisah + status belum dijalankan sampai ada otorisasi.
- Bukti yang tidak tersedia dicatat eksplisit, bukan diisi dugaan.

## Sumber

- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/aks-skills/skills/aks-gpu-inference/SKILL.md (HTTP 200, badan penuh + references disalin)
- https://learn.microsoft.com/en-us/azure/aks/multi-instance-gpu-overview
- https://learn.microsoft.com/en-us/azure/aks/monitor-gpu-metrics
- https://kaito-project.github.io/kaito.sh/azure/
