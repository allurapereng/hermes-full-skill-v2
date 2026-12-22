---
name: jupyter-notebook
description: "Use when iterasi Python lewat kernel Jupyter hidup."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [data-science, jupyter, kernel, notebook, python, repl]
triggers: ["jalankan notebook sel demi sel", "simpan state variabel antar eksekusi", "inspeksi DataFrame interaktif", "restart-run-all notebook", "debug kernel python hidup"]
dependencies: []
metadata:
  hermes:
    category: data-science
---

# Jupyter Notebook (hamelnb live kernel)

Memberi **REPL Python stateful** lewat kernel Jupyter hidup. Variabel bertahan antar
eksekusi. Pakai ini alih-alih `execute_code` bila state perlu dibangun bertahap,
mengeksplorasi API, memeriksa DataFrame, atau iterasi kode rumit.

## When to use

- "Jalankan notebook sel demi sel" / "simpan state variabel antar eksekusi".
- Eksplorasi bertahap: muat data sekali, lalu banyak percobaan kecil di atasnya.
- "Restart-run-all notebook" untuk memastikan notebook jalan dari atas ke bawah.
- Debug kernel hidup (lihat variabel, `execution_count`, traceback `ename`/`evalue`).

**Bukan untuk:** skrip sekali jalan yang butuh tool Hermes (web_search, file ops) →
`execute_code`; perintah shell/build/git → `terminal`; analisis statistik resmi
(→ `research-analysis-verifier`); membuat laporan/plot final yang harus deterministik
dari nol → tulis skrip `.py` dan jalankan di `terminal`.

| Tool | Use When |
|------|----------|
| **This skill** | Iterative exploration, state across steps, data science, ML, "let me try this and check" |
| `execute_code` | One-shot scripts needing hermes tool access (web_search, file ops). Stateless. |
| `terminal` | Shell commands, builds, installs, git, process management |

**Rule of thumb:** If you'd want a Jupyter notebook for the task, use this skill.

## Prerequisites

1. **uv** terpasang (cek: `which uv`)
2. **JupyterLab**: `uv tool install jupyterlab`
3. Server Jupyter hidup (lihat Setup)

## Setup

Lokasi skrip hamelnb:
```
SCRIPT="$HOME/.agent-skills/hamelnb/skills/jupyter-live-kernel/scripts/jupyter_live_kernel.py"
```
Bila belum ada:
```
git clone https://github.com/hamelsmu/hamelnb.git ~/.agent-skills/hamelnb
```
Skrip ini eksternal (tidak dibundel di direktori skill); bila tidak ada, pakai REST API
`/api/sessions` + `jupyter_client` langsung, atau jalankan notebook via `nbclient`.

### Starting JupyterLab

```
uv run "$SCRIPT" servers
```
Bila tidak ada server:
```
jupyter-lab --no-browser --port=8888 --notebook-dir=$HOME/notebooks \
  --IdentityProvider.token='' --ServerApp.password='' \
  --ServerApp.disable_check_xsrf=True > /tmp/jupyter.log 2>&1 &
sleep 3
```
Token/password dimatikan hanya untuk akses lokal agen. `disable_check_xsrf=True` mencegah
POST `/api/sessions` gagal dengan `'_xsrf' argument missing from POST`.

### Creating a Notebook for REPL Use

```
mkdir -p ~/notebooks
```
Tulis file `.ipynb` minimal dengan satu sel kode kosong, lalu buat sesi kernel:
```
curl -s -X POST http://127.0.0.1:8888/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"path":"scratch.ipynb","type":"notebook","name":"scratch.ipynb","kernel":{"name":"python"}}'
```

## Core Workflow

Semua perintah mengembalikan JSON terstruktur. Selalu pakai `--compact` untuk hemat token.

### 1. Discover servers and notebooks
```
uv run "$SCRIPT" servers --compact
uv run "$SCRIPT" notebooks --compact
```

### 2. Execute code (primary operation)
```
uv run "$SCRIPT" execute --path <notebook.ipynb> --code '<python code>' --compact
```
State bertahan antar `execute`: variabel, import, objek.

Multi-baris dengan kutip `$'...'`:
```
uv run "$SCRIPT" execute --path scratch.ipynb --code $'import os\nfiles = os.listdir(".")\nprint(f"Found {len(files)} files")' --compact
```

### 3. Inspect live variables
```
uv run "$SCRIPT" variables --path <notebook.ipynb> list --compact
uv run "$SCRIPT" variables --path <notebook.ipynb> preview --name <varname> --compact
```

### 4. Edit notebook cells
```
uv run "$SCRIPT" contents --path <notebook.ipynb> --compact
uv run "$SCRIPT" edit --path <notebook.ipynb> insert \
  --at-index <N> --cell-type code --source '<code>' --compact
uv run "$SCRIPT" edit --path <notebook.ipynb> replace-source \
  --cell-id <id> --source '<new code>' --compact
uv run "$SCRIPT" edit --path <notebook.ipynb> delete --cell-id <id> --compact
```

### 5. Verification (restart + run all)
```
uv run "$SCRIPT" restart-run-all --path <notebook.ipynb> --save-outputs --compact
```

## Protokol kernel (untuk debugging tingkat rendah)

- Protokol pesan Jupyter **v5** (5.5 mengganti IOPub PUB → XPUB untuk `iopub_welcome`);
  header berisi `msg_id`, `session`, `username`, `date`, `msg_type`, `version`.
- `execute_request` berisi: `code` (satu string, boleh multi-baris), `silent`,
  `store_history`, `user_expressions`, `allow_stdin`, `stop_on_error`.
- Channel: `shell` (request/reply), `iopub` (stream/execute_result/error/status),
  `stdin`, `control`, `hb`.
- Balasan sukses membawa `execution_count`; status kernel `busy` → `idle` menandai selesai.
  Galat datang sebagai `error` di IOPub dengan `ename`/`evalue`/`traceback`.
- Pakai ini saat membaca JSON `--compact` atau mendiagnosis kenapa eksekusi menggantung
  (menunggu `error`/`status: idle` yang tidak datang).

## Practical Tips from Experience

1. **Eksekusi pertama setelah server start bisa timeout** — kernel butuh waktu init; ulangi.
2. **Kernel memakai Python milik JupyterLab** — install paket di environment itu.
3. **`--compact` menghemat token** — selalu pakai.
4. **Untuk REPL murni**, buat `scratch.ipynb` dan pakai `execute` berulang.
5. **Urutan argumen** — flag subcommand seperti `--path` SEBELUM sub-subcommand:
   `variables --path nb.ipynb list`, bukan `variables list --path nb.ipynb`.
6. **Sesi belum ada** → buat lewat REST API dulu; tool tidak bisa eksekusi tanpa sesi hidup.
7. **Galat datang sebagai JSON** dengan traceback — baca `ename` dan `evalue`.
8. **Websocket timeout sesekali** — ulangi sekali sebelum eskalasi.
9. **Websocket terus timeout** → paksa transport zmq:
   `uv run "$SCRIPT" execute --transport zmq ...`. Gejalanya: "Websocket execution may already
   have reached the kernel..." padahal REST menunjukkan `execution_state=idle` dan
   `execution_count` naik. zmq memakai `jupyter_client` langsung.
10. **Server baru untuk REST-only** → tambahkan `--ServerApp.disable_check_xsrf=True`.

## Edge case

- **Kernel mati / sesi hilang** → `servers` cek, buat sesi baru, lalu ulangi; state hilang,
  sebutkan ke user.
- **Notebook besar (>20 MB / outputs banyak)** → jangan `restart-run-all --save-outputs`
  tanpa backup; simpan salinan dulu.
- **Paket tidak ada di kernel** → `%pip install <pkg>` di dalam sel atau install ke
  environment JupyterLab; jangan install ke venv lain.
- **Eksekusi panjang** → `--timeout 120` (default 30 detik).
- **Output raksasa (DataFrame 1 juta baris)** → batasi (`df.head()`, `.value_counts().head()`);
  `--compact` tidak menyelamatkan output yang memang besar.
- **Kode destruktif (`rm`, `shutil.rmtree`, drop tabel)** → minta konfirmasi; jangan
  andalkan kernel untuk rollback.

## Guardrail

- Jangan menyimpan secret/token di sel notebook atau output tersimpan; bersihkan output
  sebelum dibagikan.
- Jangan menganggap state masih ada setelah restart; verifikasi variabel sebelum dipakai.
- Laporkan `exit_code`/traceback apa adanya; jangan mengklaim "sel berhasil" tanpa balasan.
- Jangan menjalankan `restart-run-all --save-outputs` pada notebook yang belum dibaca.

## Kriteria selesai

- Balasan `execute` terakhir sukses (tanpa `error`) atau galatnya dilaporkan.
- Path absolut notebook disebut; perubahan sel dapat dibaca ulang dari `contents`.
- Bila diminta verifikasi: `restart-run-all` dijalankan dan hasilnya dilaporkan.

## Sumber

- https://jupyter-client.readthedocs.io/en/stable/messaging.html — protokol v5, `execute_request`, channel/status
- https://jupyter-client.readthedocs.io/en/stable/api/jupyter_client.html — API klien (zmq transport)
- https://github.com/hamelsmu/hamelnb — skrip `jupyter_live_kernel.py`
- https://jupyterlab.readthedocs.io/en/stable/user/urls.html — server/token & konfigurasi headless
