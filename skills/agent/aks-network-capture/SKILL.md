---
name: aks-network-capture
description: "Use when proving AKS packet loss with a bounded pcap."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, aks, network, pcap, tcpdump, kubernetes]
triggers: ["capture packets AKS node", "take a pcap AKS", "run tcpdump on AKS", "prove where packets drop", "aks-network-capture", "ksniff AKS"]
dependencies: ["kubectl", "az cli", "bash/powershell", "scripts/ bundled (sudah ada lokal)", "artifact storage approved"]
metadata:
  hermes:
    category: agent
    related_skills: ["aks-troubleshooting", "aks-gpu-inference", "aks-known-issues"]
---

# aks-network-capture

> Badan upstream utuh dipulihkan dari `microsoft/skills`; `references/capture-authorization.md` dan 11 skrip Bash/PowerShell ikut disalin sehingga seluruh tautan lokal berfungsi.

## When to use

- Permintaan eksplisit menangkap paket untuk membuktikan di titik mana paket hilang (pod/node/AKS).
- Setelah diagnosis read-only menunjukkan gejala jaringan yang butuh bukti wire-level (DNS, TCP handshake, RST, retransmit).
- **Bukan untuk:** gangguan konektivitas umum yang belum didiagnosis (`aks-troubleshooting`), atau tracing aplikasi terdistribusi (pakai OpenTelemetry/App Insights).

## Langkah kerja

1. Cek kapabilitas host: izin shell, `kubectl` ke cluster yang di-bind, `az` untuk bukti Azure, akses skrip bawaan, dan tujuan artefak yang disetujui.
2. Lengkapi otorisasi + target binding di [references/capture-authorization.md](references/capture-authorization.md). Niat menangkap ≠ izin mutasi; fallback debug-container butuh persetujuan terpisah.
3. Pasang ConfigMap: `scripts/setup-capture-configmap.sh` (atau `.ps1`).
4. Tangkap node/pod: `scripts/create-capture.sh` (atau `.ps1`).
5. Bila disetujui, bangkitkan trafik uji: `scripts/generate-test-traffic.sh`.
6. Ambil hasil run yang sama persis: `scripts/retrieve-captures.sh`.
7. Kumpulkan bukti Azure: `scripts/collect-azure-network-info.sh`.
8. Baca pcap di lokal (Wireshark/tshark) dan kaitkan dengan timestamp event; catat batas ukuran/durasi dan siapa yang menyetujui.

## Panduan lengkap (upstream, dipertahankan utuh)

### Quick Reference

| Use | Requires | Safety |
| --- | --- | --- |
| AKS pcap evidence | `kubectl`; `az` for Azure evidence | Bounded, pinned, least privilege |

### When to Use This Skill

Use for explicit packet capture after read-only checks, not generic connectivity failures.

### MCP Tools

Azure MCP's AKS area provides cluster and node-pool metadata, not Kubernetes
command execution or packet capture.

### Host Capability Gate

Before executing the workflow, confirm that the host permits the required
Bash or PowerShell execution, `kubectl` access to the bound cluster, `az` for
Azure evidence, access to the bundled scripts, and an approved artifact
destination. A governed Azure CLI tool alone does not establish that shell,
Kubernetes commands, or artifact operations are supported.

If a required capability is unavailable or prohibited, state that capture
execution is unavailable in this host. Analyze supplied, appropriately
redacted evidence or give the operator a target-bound collection/capture plan;
do not claim to have run it. Never route `kubectl` through Azure MCP, add an
unapproved execution path, or bypass host policy. Host support does not replace
the mutation and sensitive-data approvals below.

Run bundled scripts from the skill root only after this gate is satisfied.

### Workflow/Steps

0. Check host capabilities, then complete [authorization and target binding](references/capture-authorization.md).
   Capture intent is not mutation consent. Stop for separate approval before
   any debug-container fallback.
1. Install [Bash](scripts/setup-capture-configmap.sh) / [PowerShell](scripts/setup-capture-configmap.ps1).
2. Capture nodes or pods with [Bash](scripts/create-capture.sh) / [PowerShell](scripts/create-capture.ps1).
3. Generate traffic if approved with [Bash](scripts/generate-test-traffic.sh) / [PowerShell](scripts/generate-test-traffic.ps1).
4. Retrieve the exact run with [Bash](scripts/retrieve-captures.sh) / [PowerShell](scripts/retrieve-captures.ps1).
5. Gather Azure evidence with [Bash](scripts/collect-azure-network-info.sh) / [PowerShell](scripts/collect-azure-network-info.ps1).

The ConfigMap runs [run-capture.sh](scripts/run-capture.sh) inside its pinned Linux image.

### Error Handling

| Error | Action |
| --- | --- |
| Invalid input | Correct it before retrying. |
| Missing/stale ConfigMap | Run setup again. |
| Capture/retrieval failure | Inspect Job logs; missing evidence is not success. |

## Contoh

```bash
# jalankan dari root skill, setelah gate kapabilitas + otorisasi
bash scripts/setup-capture-configmap.sh -g <rg> -c <cluster>
bash scripts/create-capture.sh -g <rg> -c <cluster> -n <node> -d 60 -f "host 10.0.0.5 and tcp port 443"
bash scripts/retrieve-captures.sh -g <rg> -c <cluster>
tshark -r capture.pcap -Y "tcp.analysis.retransmission" | head
```

## Edge case

- ConfigMap hilang/basi → jalankan setup ulang sebelum menangkap; pcap kosong bukan bukti tidak ada masalah.
- Job capture gagal: periksa log Job; bukti yang tidak terambil jangan dilaporkan sebagai sukses.
- `kubectl` tidak boleh dirutekan lewat Azure MCP; Azure MCP area AKS hanya metadata cluster/node pool.
- Image capture dipin; jangan menambah jalur eksekusi tidak disetujui saat host menolak.
- Data pcap bisa memuat PII/rahasia → perlakukan sebagai artefak sensitif, redaksi sebelum dibagikan.

## Kriteria selesai

- pcap (atau kutipan tshark) ada, terikat ke timestamp dan resource yang sama.
- Perintah yang dijalankan dan yang tidak dijalankan dicatat; otorisasi tercatat.
- Kesimpulan menunjuk paket/hop spesifik, bukan dugaan.

## Sumber

- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/aks-skills/skills/aks-network-capture/SKILL.md (HTTP 200, badan penuh + scripts/references disalin)
- https://learn.microsoft.com/en-us/troubleshoot/azure/azure-kubernetes/logs/packet-capture-pod-level
- https://learn.microsoft.com/en-us/troubleshoot/azure/azure-kubernetes/logs/capture-tcp-dump-linux-node-aks
- https://github.com/eldadru/ksniff
