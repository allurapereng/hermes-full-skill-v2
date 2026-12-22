---
name: qiskit
description: "Build, transpile and run Qiskit quantum circuits."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [qiskit, quantum, circuits, primitives, transpile, simulator]
triggers:
  - membangun sirkuit kuantum dengan Qiskit untuk simulator atau hardware IBM
  - perlu transpile, memilih Sampler/Estimator, atau membaca hasil counts
  - visualisasi sirkuit, statevector, atau histogram pengukuran
dependencies:
  - Python 3.9+ dan qiskit (v2.x)
  - qiskit-aer untuk simulasi lokal berperforma
  - IBM Quantum API token hanya untuk eksekusi hardware/cloud
metadata:
  hermes:
    category: software-development
    tags: [qiskit, quantum, circuits, primitives, transpile]
    related_skills: [cirq, sympy]
---

# Qiskit — sirkuit kuantum, primitives, dan eksekusi

Qiskit 2.x memakai abstraksi **primitives v2**: `SamplerV2` untuk distribusi
hasil pengukuran dan `EstimatorV2` untuk nilai ekspektasi observabel. Mulai
dari simulator, transpile sebelum eksekusi, dan pilih primitive sesuai output.

## When to use

- Membangun/mengoptimalkan sirkuit kuantum dengan Qiskit untuk simulator atau hardware IBM.
- Perlu transpile ke basis/backend target, atau menjalankan `Sampler`/`Estimator` dan membaca hasilnya.
- Ingin visualisasi sirkuit, histogram counts, statevector, atau diagram bloch.
- Mentransisikan prototipe sirkuit ke eksekusi yang sadar backend.

**Bukan untuk:** pemodelan kimia/optimasi tingkat lanjut tanpa dasar sirkuit
(pelajari `references/algorithms.md` dulu); hardware non-IBM (pakai Cirq/Qiskit
provider yang sesuai); menjalankan kode visualisasi pada input tidak tepercaya
(tool dapat memanggil program sistem).

## Langkah kerja

1. Pasang: `uv pip install qiskit` dan `uv pip install "qiskit[visualization]" matplotlib`; untuk simulasi lokal tambah `qiskit-aer` bila perlu.
2. Buat sirkuit: `QuantumCircuit(n)`, tambah gate (`h`, `x`, `cx`, rotasi), lalu `measure_all()` atau `measure(qubit, clbit)`.
3. Tambahkan `barrier()` bila ingin mencegah optimisasi melintasi batas; cek `qc.depth()`, `qc.count_ops()`.
4. Pilih primitive: `StatevectorSampler`/`AerSampler` untuk counts; `StatevectorEstimator`/`AerEstimator` untuk observabel. Jalankan `run([qc], shots=...)` dan baca `result[0].data.meas.get_counts()`.
5. Sebelum hardware/cloud: `transpile(qc, backend=..., optimization_level=...)`; pangkas kedalaman dan jumlah dua-qubit gate.
6. Visualisasi: `qc.draw('mpl')`, `plot_histogram(counts)`, `plot_bloch_multivector(statevector)`.
7. Untuk IBM Quantum: simpan token di env (`QISKIT_IBM_TOKEN`), pilih backend lewat `QiskitRuntimeService`, dan pakai `Sampler`/`Estimator` mode session/batch.

## Contoh

```python
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

sampler = StatevectorSampler()
result = sampler.run([qc], shots=1024).result()
counts = result[0].data.meas.get_counts()
print(counts)          # {'00': ~512, '11': ~512}
```

```python
from qiskit import transpile
from qiskit.visualization import plot_histogram

qc.draw('mpl')                 # diagram sirkuit
plot_histogram(counts)         # histogram hasil
tqc = transpile(qc, basis_gates=['rz', 'sx', 'cx'], optimization_level=3)
print(tqc.depth(), tqc.count_ops())
```

```python
# Estimator v2: nilai ekspektasi <Z0 Z1>
from qiskit.quantum_info import SparsePauliOp
from qiskit.primitives import StatevectorEstimator
estimator = StatevectorEstimator()
res = estimator.run([(qc, SparsePauliOp('ZZ'))]).result()
print(res[0].data.evs)
```

## Edge case

- **Gate tidak didukung backend**: transpile ke basis backend; `optimization_level=3` bila perlu, tapi verifikasi hasil.
- **Measurement sebelum barrier**: `measure_all` menambah barrier; urutan gate setelah ukur tidak dijalankan pada hardware.
- **shots kecil**: distribusi berisik; jangan menafsirkan selisih kecil tanpa lebih banyak shots.
- **Statevector butuh qubit bersih**: jangan ukur sebelum `Statevector` bila ingin amplitudo; gunakan `Statevector.from_instruction(qc)`.
- **Simulator vs hardware**: hasil ideal berbeda karena noise; laporkan backend dan shots.
- **API token**: jangan menulis token ke file notebook/kode; gunakan env.
- **Visualisasi**: `qc.draw('mpl')` butuh matplotlib; tanpa itu pakai `'text'`/`'latex'`.
- **Versi**: nama class v1 (`Sampler`, `Estimator` dari `qiskit.primitives`) berbeda dari v2; sesuaikan dengan versi terpasang.

## Guardrail

- Jangan mengklaim hasil hardware tanpa job ID/status dan backend yang tercatat.
- Jangan menjalankan visualisasi pada label/input tak tepercaya (risiko injeksi program).
- Jangan menganggap `transpile` menghemat waktu tanpa mengukur kedalaman/error rate.
- Jangan menaruh token IBM Quantum di repo.

## Kriteria selesai

- Skrip berjalan dengan versi Qiskit tercatat; counts/evs dicetak dan masuk akal.
- Transpilasi dilakukan untuk target yang disebut (basis/backend + optimization level).
- Visualisasi tersimpan/diperiksa; parameter shots dan backend dilaporkan.

## Sumber

- https://quantum.cloud.ibm.com/docs/api/qiskit/2.0/primitives
- https://quantum.cloud.ibm.com/docs/en/qiskit/measure-qubits
- https://quantum.cloud.ibm.com/docs/en/api/qiskit/visualization

## Referensi lokal

`references/setup.md`, `references/circuits.md`, `references/transpilation.md`,
`references/primitives.md`, `references/backends.md`, `references/algorithms.md`,
`references/patterns.md`, `references/visualization.md`.
