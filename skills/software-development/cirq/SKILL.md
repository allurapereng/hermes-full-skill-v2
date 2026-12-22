---
name: cirq
description: 'Use when building or simulating quantum circuits in Cirq.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [quantum, cirq, python, simulation, qasm, hardware]
triggers: ["cirq", "quantum circuit python", "simulate qubits", "google quantum engine", "density matrix cirq"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Cirq — sirkuit kuantum di Python

Cirq adalah framework Python Google Quantum AI: qubit (`LineQubit`, `GridQubit`, `NamedQubit`),
gerbang, `Moment`, parameter `sympy`, simulator state-vector/density-matrix, noise model, dan integrasi
hardware (`cirq-google`, `cirq-ionq`, `cirq-aqt`, `cirq-pasqal`, Azure Quantum).

## When to use

- Merancang, menyimulasikan, atau menjalankan sirkuit kuantum dengan ekosistem Cirq.
- Butuh primitif gaya Google Quantum AI, sirkuit berparameter, atau integrasi `cirq-google`/`cirq-ionq`.
- Prototipe/ajar alur kuantum di Python dengan contoh sirkuit konkret (Bell, GHZ, QFT).

- Bukan untuk: komputasi kuantum gate-set Qiskit-native tanpa migrasi (`qiskit`); TensorFlow Quantum
  atau simulasi fisika kuantum kontinu; menjalankan hardware nyata tanpa kredensial/processor id.

## Aturan inti

1. Satu `Circuit` = daftar `Moment`; operasi dalam moment yang sama harus disjoint qubit.
2. Ukur di akhir (`cirq.measure(q, key='m')`); tanpa key, histogram tidak bisa dipisah.
3. Sirkuit berparameter: `cirq.resolve_parameters(circuit, {...})` sebelum `run()`/`simulate()`.
4. Noise butuh simulator density matrix (`cirq.DensityMatrixSimulator`), bukan `cirq.Simulator`.
5. Untuk banyak shot: `Simulator.run(repetitions=N)`; untuk amplitudo: `.simulate()`.
6. Hardware: pilih processor/project dulu (`cirq_google.get_engine().get_processor(...)`), cek device
   qubit set sebelum `router`/`optimizer`.
7. Simpan/ekspor: OpenQASM atau JSON; jangan andalkan repr sebagai format tukar.

## Langkah kerja

1. Pasang `cirq` (+ paket hardware hanya bila dipanggil).
2. Tulis sirkuit: qubit → gerbang → moment → measure.
3. Simulasi cepat dengan `cirq.Simulator()`; periksa `print(circuit)` (moment & kedalaman).
4. Untuk parameter: ganti dengan `sympy.Symbol`, sweep `cirq.resolve_parameters`.
5. Untuk noise: `circuit.with_noise(cirq.depolarize(p))` + `DensityMatrixSimulator`.
6. Untuk hardware: buat engine, pilih processor, optimalkan (`cirq.optimize_for_target_gateset`),
   jalankan dengan `repetitions`; baca hasil per key.
7. Catat jumlah qubit, kedalaman, shots, dan simulator yang dipakai di laporan.

## Perintah nyata

```bash
uv pip install cirq
python3 -c "import cirq; print(cirq.__version__)"
# perangkat keras (opsional)
uv pip install cirq-google cirq-ionq
```

```python
import cirq, sympy

q0, q1 = cirq.LineQubit.range(2)
theta = sympy.Symbol('theta')

circuit = cirq.Circuit(
    cirq.H(q0),
    cirq.CX(q0, q1),
    cirq.rz(theta)(q0),
    cirq.measure(q0, q1, key='m'),
)
print(circuit)  # cek moment

sim = cirq.Simulator()
res = sim.run(cirq.resolve_parameters(circuit, {'theta': 0.5}), repetitions=1000)
print(res.histogram(key='m'))          # Counter({0: ~500, 3: ~500})

# amplitudo tanpa pengukuran
state = sim.simulate(circuit[:-1]).final_state_vector

# noise butuh density matrix
noisy = circuit.with_noise(cirq.depolarize(0.01))
print(cirq.DensityMatrixSimulator().run(noisy, repetitions=200).histogram(key='m'))
```

```python
# ekspor OpenQASM
print(cirq.qasm(cirq.Circuit(cirq.H(q0), cirq.CX(q0, q1))))
```

## Jebakan

- **`cirq.Simulator` + noise** mengabaikan atau menolak kanal; gunakan `DensityMatrixSimulator`.
- **Histogram bitstring** mengikuti urutan qubit; q0 adalah bit paling kiri di key `m` — jangan tertukar
  saat menafsirkan `0..3`.
- **Lupa `resolve_parameters`** → `ValueError: Circuit contains unresolved sympy expressions`.
- **Mengukur di tengah lalu menambah gerbang** → state kolaps; urutkan measure di akhir kecuali memang
  protokol.
- **Gate set hardware**: gerbang yang tak didukung perlu dekomposisi/optimizer; cek `processor.
  supported_gates()` sebelum submit.
- `repetitions` kecil (mis. 10) memberi histogram berisik; untuk distribusi pakai >=1000.
- **Kredensial** (`cirq-google` / IonQ) tidak boleh ditulis di notebook; pakai env/secret manager.

## Verifikasi

- `python3 -c "import cirq; print(cirq.__version__)"` exit 0.
- Jalankan skrip contoh 2×; histogram Bell state hanya berisi dua outcome (≈500/500) dan `print(circuit)`
  menunjukkan kedalaman yang diharapkan.
- Uji negatif: kirim sirkuit ber-`Symbol` tanpa `resolve_parameters` dan pastikan error yang diharapkan muncul.
- Klaim hasil hanya setelah output simulator/hardware nyata dibaca.

## Sumber

- https://quantumai.google/cirq
- https://github.com/quantumlib/Cirq
- https://quantumai.google/cirq/simulate/simulation
- https://quantumai.google/cirq/experiments
