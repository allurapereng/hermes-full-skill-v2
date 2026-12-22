---
name: aks-known-issues
description: "Use when an AKS error matches a catalog signature."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, aks, troubleshooting, kubernetes, error-codes]
triggers: ["VMCannotFitEphemeralOSDisk", "NodePoolMcVersionIncompatible", "NodeImageVersion is not accepted", "AKS SkuNotAvailable", "VMExtensionError_OutboundConnFail", "ZonalAllocationFailed", "OverconstrainedAllocationRequest", "CSE error AKS"]
dependencies: ["az cli / kubectl (read-only)", "akses log AKS"]
metadata:
  hermes:
    category: agent
    related_skills: ["aks-troubleshooting", "aks-network-capture"]
---

# aks-known-issues

> Katalog `references/error-code-map.md` belum ada di skill lokal — ambil dari upstream; badan ditambah daftar signature yang dikenal.

## When to use

- Pesan error AKS memuat signature katalog lengkap beserta semua kualifikasinya (lihat daftar di bawah).
- Butuh cause + fix + sitasi Learn untuk error yang sudah bernama, bukan diagnosis umum.
- Permintaan berbunyi "VMExtensionError_K8SAPIServerConnFail", "NodeImageVersion is not accepted", atau "AKS SkuNotAvailable" dengan size/location/zone.
- **Bukan untuk:** gejala AKS generik, error kuota, kode saja, wrapper kosong, atau kegagalan di luar AKS — pakai `aks-troubleshooting`, atau tidak ada skill AKS.

## Langkah kerja

1. Tangkap signature persis: kode error, pesan bertingkat (nested), operasi, dan resource AKS (cluster/node pool/versi).
2. Cocokkan ke katalog `references/error-code-map.md`; kode bukan substring — semua kualifikasi baris harus ada.
3. Keluarkan: penyebab, perbaikan, sitasi Learn, dan verifikasi read-only (`az aks show`, `kubectl get`).
4. Jika ada kualifikasi hilang → minta context CSE/lengkap; jika kuota → `aks-troubleshooting`.
5. Sebutkan perintah apa yang dijalankan; minta persetujuan eksplisit sebelum mutasi apa pun.

## AKS Known Issues

### Quick Reference

| Property | Value |
|---|---|
| Best for | Exact signature plus AKS operation |
| Output | Cause, fix, and Learn citation |

Use the [catalog](references/error-code-map.md).

### When to Use This Skill

Named catalog signatures only. Generic AKS → `aks-troubleshooting`; non-AKS →
no AKS skill.

If every qualifier for a catalog row is not present, do not use this skill.
This catalog has no quota-error rows; route AKS quota incidents to
`aks-troubleshooting`.

### MCP Tools

None required. Use advertised read-only Azure tools or CLI queries.

### Workflow

1. Capture exact code, nested message, operation, and AKS resource.
2. Require every qualifier; codes are not substrings.
3. Give cause, fix, citation, and read-only verification.
4. State what ran; require explicit approval before every mutation.

### Error Handling

| Input | Response |
|---|---|
| Bare wrapper/number | Request nested signature and CSE context |
| Generic AKS | `aks-troubleshooting` |
| Non-AKS | No AKS skill |

## Contoh

```text
Input : VMExtensionError_K8SAPIServerConnFail (CSE) pada node pool np1, cluster prod-east, AKS 1.30
Match : baris katalog + kualifikasi CSE + AKS API server
Output: cause -> koneksi node ke API server gagal; fix -> cek NSG/route/UDR, lihat CSE log;
        verifikasi read-only: kubectl get nodes / az aks show -n <rg> -n <cluster>
```

## Edge case

| Gejala | Penanganan |
|---|---|
| Wrapper/nomor kosong | Minta nested signature dan konteks CSE; jangan menebak dari angka. |
| Kode mirip tapi kualifikasi kurang | Tolak pemakaian baris katalog; rutenkan ke aks-troubleshooting. |
| Error kuota (vCPU, public IP) | Katalog ini tidak punya baris kuota → `aks-troubleshooting`. |
| Kegagalan di luar AKS | Tidak ada skill AKS; rutenkan ke azure-diagnostics. |
| Katalog lokal belum ada | Ambil `references/error-code-map.md` dari `microsoft/skills`; jangan mengarang cause/fix. |

## Guardrail

- Jangan mengubah resource tanpa persetujuan eksplisit; skill ini default read-only.
- Jangan mencocokkan kode sebagai substring.
- Sitasi Learn wajib untuk cause/fix.
- Sebutkan perintah yang dijalankan dan hasilnya.

## Kriteria selesai

- [ ] Signature + semua kualifikasi tercatat sebelum jawaban.
- [ ] Cause, fix, sitasi, dan verifikasi read-only diberikan.
- [ ] Jika tidak cocok, rute alternatif disebut (aks-troubleshooting / azure-diagnostics).

## Sumber

- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/aks-skills/skills/aks-known-issues/SKILL.md — SKILL.md upstream (katalog & alur)
- https://learn.microsoft.com/en-us/azure/aks/what-is-aks — Ikhtisar AKS
- https://learn.microsoft.com/en-us/azure/aks/outbound-rules-control-egress — Aturan egress/NSG (sering relevan untuk error CSE/API server)
- https://learn.microsoft.com/en-us/cli/azure/aks — Referensi `az aks` untuk verifikasi read-only
