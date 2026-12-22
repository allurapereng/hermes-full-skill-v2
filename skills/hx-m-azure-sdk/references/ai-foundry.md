# Azure AI Foundry — project, agent berversi, evaluasi batch (py)

Cakupan: `azure-ai-projects` 2.0.0b4 (snapshot 2025). Generasi SDK beda: resep klasik
thread/run **tidak** berlaku di klien project v2; agen klasik ada di `azure-ai-agents`.

## Batas versi & env

Pakai venv terisolasi dengan versi `azure-ai-projects`, `azure-identity`, `openai` yang dipatok
aplikasi. `AZURE_AI_PROJECT_ENDPOINT` = URL project HTTPS yang diotorisasi, bukan tebakan;
`AZURE_AI_MODEL_DEPLOYMENT_NAME` = nama deployment nyata, bukan alias model.

## Buat satu agen berversi (minta eksplisit)

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

with DefaultAzureCredential() as credential:
    with AIProjectClient(endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"], credential=credential) as project:
        agent = project.agents.create_version(
            agent_name="requested-agent",
            definition=PromptAgentDefinition(
                model=os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"],
                instructions="Answer using authorized information.",
            ),
        )
        with project.get_openai_client(timeout=60, max_retries=0) as openai:
            openai.responses.create(input="Hello", extra_body={"agent_reference": {
                "type": "agent_reference", "name": agent.name, "version": agent.version}})
```

## Alur aman

1. Tetapkan tenant/project, versi terpasang, resource yang diminta, klasifikasi data.
2. Baca metadata deployment/koneksi sebelum memilih model — jangan auto-pilih deployment yang mirip.
3. Aktifkan hanya tool yang perlu. Panggilan tool model = **usulan**: validasi argumen, otorisasi,
   tujuan, dan efeknya sebelum eksekusi. Endpoint MCP remote harus terjangkau dari cloud (localhost
   bukan mesin user).
4. Unggah hanya berkas yang disetujui. Filter ekstensi folder tidak menyaring secret; memory
   persisten butuh isolasi tenant/user, retensi, dan aturan hapus.
5. Batasi timeout, polling, konkurensi, jumlah baris, dan biaya. Timeout pembuatan resource →
   rekonsiliasi hasilnya sebelum retry. Hapus hanya resource yang memang dibuat untuk dibersihkan.

## Evaluasi batch

`scripts/run_batch_evaluation.py` mengunggah seluruh JSONL terpilih, membuat evaluation + run, dan
bisa menagih biaya cloud. `--allow-paid` = opt-in eksekusi setelah file/endpoint/evaluator/
deployment/anggaran disetujui — bukan penaksir biaya.

```bash
python scripts/run_batch_evaluation.py --data approved.jsonl --evaluators coherence \
  --deployment approved-deployment --max-rows 100 --max-bytes 1048576 \
  --timeout-seconds 600 --allow-paid --output new-private-results.json
```

- Skema baris harus konsisten; evaluator tak dikenal / field mapping hilang gagal **sebelum** unggah.
- Timeout polling tidak membatalkan eksekusi remote: catat evaluation/run ID, batalkan lewat API.
- Output lokal hanya-baru, mode 0600. Nama/skema evaluator bergantung versi layanan.

## Batasan

Tidak ada cek lokal yang membuktikan ketersediaan Azure, kualitas model, kepatuhan hukum, atau
keamanan tool otonom. Skor evaluasi = penilaian sampling per versi: laporkan kegagalan, skor hilang,
jumlah sampel, dan konfigurasi judge.

## Referensi upstream (dari sumber asli)

`agents.md` · `tools.md` · `evaluation.md` · `built-in-evaluators.md` · `custom-evaluators.md` ·
`connections.md` · `deployments.md` · `datasets-indexes.md` · `async-patterns.md` · `api-reference.md`.
Semua ada di snapshot arsip (`skills-arsip/merge-azure-*/…/azure-ai-projects-py/references/`).
