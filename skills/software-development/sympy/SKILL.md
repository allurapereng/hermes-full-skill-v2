---
name: sympy
description: 'Use when doing symbolic math in Python with SymPy.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [python, sympy, symbolic-math, algebra, calculus]
triggers:
  - menyelesaikan persamaan atau sistem secara simbolik di Python
  - menghitung turunan, integral, limit, atau deret dengan hasil eksak
  - mengubah ekspresi SymPy menjadi fungsi numerik cepat (lambdify)
dependencies:
  - python3 >= 3.10
  - sympy (pip install sympy)
  - numpy untuk lambdify array (opsional)
metadata:
  hermes:
    category: software-development
    tags: [python, sympy, symbolic-math, algebra, calculus]
---

# sympy — matematika simbolik eksak di Python

`solve()` adalah solver umum lama yang matang; untuk persamaan univariat,
`solveset()` mengembalikan himpunan dan lebih tepat soal domain. Sistem linear
memakai `linsolve`, sistem nonlinear `nonlinsolve`. `diff`/`integrate` untuk
kalkulus. `lambdify` mengubah ekspresi menjadi fungsi Python/numpy untuk
evaluasi numerik cepat. Hasil simbolik bersifat eksak (mis. `sqrt(2)`), bukan
float.

## When to use

- Perlu solusi eksak persamaan aljabar/diferensial atau sistem persamaan.
- Perlu turunan, integral, limit, deret, atau manipulasi aljabar simbolik.
- Ingin mengekspor ekspresi ke fungsi numerik (numpy/scipy) atau kode (C/Fortran).

**Bukan untuk:** komputasi numerik skala besar (pakai numpy/scipy); optimasi
simbolik berat yang bisa menggantung tanpa batas; memparsing input pengguna
tanpa sanitasi (`sympify` tidak aman untuk input tak tepercaya). Jangan memakai
hasil simbolik tanpa memeriksa domain dan asumsi.

## Langkah kerja

1. Pasang dan impor:

```python
from sympy import symbols, solve, Eq, diff, integrate, Rational, oo, lambdify
```

2. Definisikan simbol dengan asumsi yang benar (`real=True`, `positive=True`)
   agar penyederhanaan dan solusi tidak salah cabang.
3. Selesaikan persamaan. `solve` menganggap ekspresi = 0; output bisa list,
   dict, tuple, atau relasional:

```python
x = symbols('x', real=True)
print(solve(x**2 - 5*x + 6, x))   # [2, 3]
print(solve(Eq(x**2, 4), x))      # [-2, 2]
```

   Untuk himpunan solusi dan domain eksplisit:

```python
from sympy import solveset, S
print(solveset(x**2 - 4, x, domain=S.Reals))
```

4. Kalkulus:

```python
from sympy import sin, exp
print(diff(sin(x**2), x))                 # 2*x*cos(x**2)
print(integrate(x * exp(-x**2), (x, 0, oo)))  # 1/2
```

5. Ubah ke numerik cepat dengan `lambdify` (modul numpy untuk array):

```python
f = lambdify(x, sin(x**2), modules="numpy")
print(f(2.0))
```

6. Verifikasi: substitusikan solusi ke persamaan (`expr.subs(...)`), cek
   turunan/integral secara numerik dengan `evalf`/`N`, dan pastikan domain
   serta asumsi terdokumentasi.

## Contoh

Koefisien floating seperti `0.1` menghasilkan artefak; gunakan `Rational(1,10)`
atau `nsimplify`. Untuk matriks simbolik, `Matrix(...).eigenvals()` memberi
nilai eigen eksak.

## Edge case

- `solve` dapat melewatkan solusi atau mengembalikan `ConditionSet` untuk
  persamaan transendental; gunakan `solveset` dengan domain dan periksa hasil.
- `solveset` default bekerja di bilangan kompleks; sebut `domain=S.Reals` bila
  hanya ingin real.
- `simplify` bisa sangat lambat pada ekspresi besar; pilih `factor`, `cancel`,
  atau `trigsimp` yang lebih spesifik.
- `lambdify` dengan numpy dan ekspresi yang mengandung `oo`/relasional bisa
  gagal; sederhanakan dulu.
- Asumsi simbol mengubah hasil (`sqrt(x**2)` tidak sama dengan `x` tanpa
  `x` real positif).
- Jangan `eval`/`sympify` input tak tepercaya.

## Guardrail

- Jangan menganggap float exact; jangan membandingkan hasil simbolik dengan `==`
  float tanpa toleransi.
- Selalu verifikasi solusi dengan substitusi; jangan percaya `solve` buta.
- Catat versi SymPy dan asumsi simbol agar hasil bisa direproduksi.
- Jangan memakai `sympify` pada string dari pengguna tanpa validasi.
- Batasi kompleksitas; jika tidak selesai, beralih ke numerik.

## Kriteria selesai

- Ekspresi/persamaan terselesaikan dan diverifikasi (substitusi/numerik).
- Domain dan asumsi simbol eksplisit; hasil eksak atau alasan numerik jelas.
- Kode berjalan ulang dan `lambdify` menghasilkan nilai yang sama dengan
  `evalf` dalam toleransi.

## Sumber

- https://docs.sympy.org/latest/modules/solvers/solvers.html — solve, solveset, linsolve, nonlinsolve
- https://docs.sympy.org/latest/modules/utilities/lambdify.html — lambdify dan modul numerik
- https://docs.sympy.org/latest/tutorials/intro-tutorial/calculus.html — diff, integrate, limit, series
