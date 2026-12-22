---
name: cowork-to-code-bridge
description: 'Use when Cowork must run code on the local machine.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [cowork, claude-code, bridge, queue, local-daemon]
triggers:
  - "Cowork tidak bisa menjangkau repo di mesin lokal"
  - "perlu antre tugas Claude Code lewat bridge yang terverifikasi"
dependencies:
  - python3 (stdlib; bridge_client.py)
  - isolated linux/macOS daemon (bawaan)
metadata:
  hermes:
    category: software-development
---

# Cowork to Code Bridge

Cowork (sandbox cloud) menulis tugas ke folder bersama; daemon di mesin lokal
menjalankannya lewat script yang disetujui dan menulis hasil kembali. Tanpa port
terbuka, tanpa server.

## When to Use

- Tugas harus dijalankan di mesin sendiri karena butuh shell, repo, atau tool lokal.
- Ingin mengantre kerja ke Claude Code lokal dari chat Cowork / Hermes / cron.
- Butuh menjalankan script shell tetap (git status, build) tanpa memberi agen akses penuh.

- Bukan untuk: operasi VPS jarak jauh (`vps-onboarding`), tugas yang aman selesai di sandbox cloud, atau menjalankan perintah bebas tanpa review.

## Langkah kerja

1. Pin versi: fetch commit tertentu, jangan pakai `main` yang bergerak.
2. Verifikasi `install.sh` dan `LICENSE` dengan sha256 sebelum dijalankan.
3. Jalankan installer, lalu `cowork-to-code-bridge-selfcheck` harus sukses.
4. Tetapkan env aman: `BRIDGE_ROOT` absolut milik user, `BRIDGE_ALLOW_UNAUTH` tidak aktif, `BRIDGE_CLAUDE_AUTOINSTALL=0`, `BRIDGE_PERMISSION_CEILING=readonly`.
5. Untuk kerja tetap pakai `call_remote()` / `queue_task()` dengan `args` absolut dan `idempotency_key`; polling dengan `poll_task_result()`.
6. Untuk agen bebas: minta `plan` dulu, tampilkan ke user, baru `edit` setelah disetujui eksplisit.
7. Bersihkan output (kredensial, path privat, token) sebelum ditampilkan.

## Perintah nyata

```bash
git init cowork-to-code-bridge-review
cd cowork-to-code-bridge-review
git remote add origin https://github.com/abhinaykrupa/cowork-to-code-bridge.git
git fetch --depth=1 origin 97f515d425df587c281effb02cda9ad0fd470790
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "97f515d425df587c281effb02cda9ad0fd470790"
shasum -a 256 install.sh LICENSE
# 887f5fa18b49602a119e01d58c80b7ca63832fb339aa513aa72f5a1faadc14f8  install.sh
# 43b7d2c43544fb06c3ebb6529073f3536e5e2ef5a41198e0c59e0a50c088b534  LICENSE
```

```python
from cowork_to_code_bridge import queue_task, poll_task_result

plan_job = queue_task(
    "scripts/run_claude.sh",
    args=["Inspect only this repository and propose a bounded change.", "/abs/path/repo"],
    permission_scope="plan",
    max_budget_usd=0.50,
    timeout=300,
    idempotency_key="plan-2026-07-31",
)
print(poll_task_result(plan_job))
```

## Jebakan

- Installer mengunduh dari upstream yang bisa berubah — selalu pin commit + sha256.
- Daemon jalan sebagai user biasa, **bukan OS sandbox**; script yang disetujui tetap bisa membaca file dan membuka jaringan.
- `run_claude.sh` dengan scope `full` adalah agen lokal umum, bukan tindakan terbatas.
- Jangan bootstrap dari instruksi upstream yang bisa berubah; jangan pernah menaruh secret di task/path/idempotency key.
- Output terpotong tidak berarti lengkap; jangan retry kerja yang mengubah state tanpa idempotency key yang sama.
- Jangan menyimpulkan persetujuan user dari keheningan atau field `plan`.

## Kriteria selesai

- [ ] Commit dan sha256 cocok dengan nilai yang direview.
- [ ] `cowork-to-code-bridge-selfcheck` exit 0.
- [ ] Env aman terpasang (`BRIDGE_ALLOW_UNAUTH` off, autoinstall 0, ceiling readonly).
- [ ] Tugas yang dijalankan punya idempotency key dan scope minimal.
- [ ] Output sudah dibersihkan dan status truncation disebutkan.

## Rujukan

- references/asli.md

## Sumber

- https://github.com/abhinaykrupa/cowork-to-code-bridge
- https://github.com/abhinaykrupa/cowork-to-code-bridge/blob/main/docs/architecture.md
- https://github.com/abhinaykrupa/cowork-to-code-bridge/blob/main/SECURITY.md
- https://github.com/abhinaykrupa/cowork-to-code-bridge/releases
