---
name: temporal-python-testing
description: "Test Temporal Python workflows and activities."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [temporal, python, testing, pytest, workflows]
triggers:
  - menulis unit/integration test untuk workflow atau activity Temporal Python
  - memakai WorkflowEnvironment time-skipping, ActivityEnvironment, atau Replayer
  - memvalidasi determinisme sebelum deploy atau debug replay failure
dependencies:
  - Python 3.9+ dengan temporalio
  - pytest dan pytest-asyncio
  - temporal CLI/server dev hanya untuk lingkungan lokal penuh
metadata:
  hermes:
    category: software-development
    tags: [temporal, python, testing, pytest]
    related_skills: [e2e-testing]
---

# Temporal Python testing — time-skipping, mock, replay

Strategi: mayoritas **integration test** dengan `WorkflowEnvironment.start_time_skipping()`
dan activity di-mock; unit test activity dengan `ActivityEnvironment`; replay test
untuk membuktikan determinisme sebelum deploy.

## When to use

- Menulis test workflow yang punya timer panjang, retry, signal, atau child workflow.
- Menguji activity secara terisolasi (`ActivityEnvironment`) termasuk heartbeat/cancellation.
- Menyiapkan CI test suite Temporal (pytest + pytest-asyncio) atau memilih strategi coverage.
- Memvalidasi bahwa perubahan kode tidak merusak determinisme (replay terhadap history produksi).

**Bukan untuk:** test integrasi end-to-end dengan server produksi (gunakan hati-hati,
server nyata lambat); menguji logika bisnis non-Temporal (pakai pytest biasa); load test
throughput worker (pakai benchmark terpisah).

## Alur kerja

1. **Pisahkan jenis test**: activity = unit (ActivityEnvironment); workflow = integration
   (Worker + time-skipping env, activity di-mock); replay = determinisme; E2E = server
   penuh dengan activity nyata, dipakai seperlunya.
2. **Fixture env**: `WorkflowEnvironment.start_time_skipping()` di pytest async fixture,
   `await env.shutdown()` di `finally`.
3. **Jalankan Worker** di dalam `async with Worker(env.client, task_queue=..., workflows=[...], activities=[...])`.
4. **Eksekusi workflow** via `env.client.execute_workflow(...)` dan assert hasil.
5. **Mock activity**: ganti activity nyata dengan fungsi async stub; tetap daftarkan.
6. **Timer & sleep**: gunakan `workflow.sleep()`/`workflow.wait_condition()` (bukan `time.sleep`)
   agar time-skipping bisa melompat.
7. **Replay test**: ambil history (`temporal workflow show --workflow-id ID --output json`
   atau `handle.fetch_history()`), jalankan `Replayer` dengan daftar workflows/activities.
8. **CI**: jalankan `pytest -q`; batas coverage mengikuti proyek (80% hanyalah ilustrasi).

## Contoh

```python
import pytest
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

@pytest.fixture
async def workflow_env():
    env = await WorkflowEnvironment.start_time_skipping()
    try:
        yield env
    finally:
        await env.shutdown()

@pytest.mark.asyncio
async def test_workflow(workflow_env):
    async with Worker(
        workflow_env.client,
        task_queue="test-queue",
        workflows=[YourWorkflow],
        activities=[your_activity],
    ):
        result = await workflow_env.client.execute_workflow(
            YourWorkflow.run,
            "test-input",          # atau args=[arg1, arg2] untuk banyak argumen
            id="test-wf-id",
            task_queue="test-queue",
        )
        assert result == expected
```

```python
from temporalio.testing import ActivityEnvironment

@pytest.mark.asyncio
async def test_activity():
    env = ActivityEnvironment()
    result = await env.run(your_activity, "test-input")
    assert result == expected_output
    # ActivityEnvironment juga bisa set cancellation/heartbeat untuk uji khusus
```

```python
# Replay: buktikan determinisme terhadap history nyata
from temporalio.worker import Replayer

async def test_replay(history_json):
    replayer = Replayer(workflows=[YourWorkflow])
    await replayer.replay_workflow(history_json)   # raise bila non-deterministik
```

## Perintah nyata

```bash
# Jalankan test
pytest -q tests/test_workflows.py
pytest -q --asyncio-mode=auto
pytest -q -k replay --log-cli-level=INFO

# Server dev lokal (untuk E2E, bukan time-skipping)
temporal server start-dev --headless --port 7233

# Ambil history untuk fixture replay
temporal workflow show --workflow-id "$WF_ID" --namespace default --output json > history.json
temporal workflow list --namespace default | head

# Cek versi SDK
python -c "import temporalio; print(temporalio.__version__)"
```

```ini
# pytest.ini / pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
```

## Jebakan

- **Time-skipping tidak mempercepat I/O activity nyata**: melompati timer gratis, tetapi activity yang benar-benar menunggu jaringan tetap lambat. Mock activity untuk test workflow.
- **`time.sleep`/`datetime.now()` di workflow** = non-deterministik dan replay gagal; pakai `workflow.sleep`, `workflow.now()`, `workflow.random()`.
- **Worker harus berjalan** saat `execute_workflow`; tanpa `async with Worker` workflow menggantung sampai timeout.
- **Task queue sama antar test paralel** → hasil tercampur; buat queue unik per test (`f"test-{uuid4()}"`) atau jalankan serial.
- **Lupa `await env.shutdown()`** → proses pytest menggantung / resource bocor.
- **Activity tidak terdaftar di Worker** → workflow gagal `not registered`, bukan bug logika.
- **`pytest-asyncio` belum terpasang/mode salah** → test async di-skip dengan warning.
- **Sandbox import**: import module di dalam workflow bisa diblokir sandbox; uji dengan `WorkflowEnvironment` dan pertimbangkan `SandboxedWorkflowRunner`/`sandboxed=False` secara sadar.
- **Replay butuh kode persis versi saat history dibuat**; perubahan signature/urutan command memicu non-determinism — itu temuan, bukan noise.
- **Jangan menguji dengan history produksi berisi data sensitif** di repo publik.
- **Server penuh di CI lambat dan rapuh**; simpan untuk E2E sejati, bukan default.

## Verifikasi

- `pytest` lulus dua kali berturut-turut; catat durasi (test time-skipping harus cepat).
- Test replay terhadap minimal satu history nyata lulus, dan sengaja ubah workflow untuk memastikan replay **gagal** (membuktikan test-nya bermakna).
- Coverage dihitung dengan `pytest --cov`; laporkan angka aktual, bukan target.
- Pastikan activity test memeriksa hasil dan error path, bukan hanya happy path.

## Sumber

- https://docs.temporal.io/develop/python/testing-suite
- https://python.temporal.io/temporalio.testing.WorkflowEnvironment.html
- https://docs.temporal.io/develop/python/core-application

## Referensi lokal

- `references/asli.md` — filosofi testing dan pilihan strategi
- `resources/` — materi pendukung bawaan skill
