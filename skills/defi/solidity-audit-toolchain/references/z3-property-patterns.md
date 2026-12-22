# Z3 Property Patterns for DeFi

## General Rules
- Use `Int` for values > 128 bits (BitVec times out on multiplication)
- Model `require()` statements as `s.add()` assumptions
- SAT = violation possible without contract guards (check for explicit require)
- UNSAT = mathematically impossible to violate

## Common Property Templates

### Fee/Ratio Bounded
```python
# Property: fee interpolation always between bounds
s = Solver()
lo, hi, t, start, end = Ints('lo hi t start end')
s.add(end > start, t >= start, t <= end, lo >= 0, hi >= 0)
num = lo * (end - t) + hi * (t - start)
mn = If(lo <= hi, lo, hi)
mx = If(lo <= hi, hi, lo)
# Check violation
s.add(Or(num < mn * (end - start), num > mx * (end - start)))
assert s.check() == unsat  # VERIFIED
```

### Monotonic Accumulator (loss factor, index)
```python
# Property: value only increases
s = Solver()
old, total, delta = Ints('old total delta')
MAX = 2**128 - 1
s.add(old >= 0, old < MAX, total > 0, delta >= 0, delta <= total)
new = MAX - (MAX - old) * (total - delta) / total
s.add(new < old)  # violation?
assert s.check() == unsat  # VERIFIED: monotonic
```

### Denominator Positive
```python
# Property: WAD - cursor*(WAD-lltv)/WAD > 0 when cursor < WAD
s = Solver()
WAD = 10**18
lltv, cursor = Ints('lltv cursor')
s.add(lltv >= 0, lltv <= WAD, cursor >= 0, cursor < WAD)
denom = WAD - cursor * (WAD - lltv) / WAD
s.add(denom <= 0)
assert s.check() == unsat  # VERIFIED
```

### Rounding Ordering (mulDivUp >= mulDivDown)
```python
s = Solver()
x, y, d = Ints('x y d')
s.add(d > 0, x >= 0, y >= 0)
down = x * y / d
up = (x * y + d - 1) / d
s.add(up < down)
assert s.check() == unsat  # VERIFIED
```

### Cap Enforcement
```python
# Property: allocation never exceeds cap
s = Solver()
alloc, change, cap = Ints('alloc change cap')
s.add(alloc >= 0, cap > 0, change >= 0)
s.add(alloc + change > cap)  # violation?
# If contract has require(alloc + change <= cap), this is guarded
# Report: SAT without guard, UNSAT with guard
```

## SAT Triage Checklist
When Z3 returns SAT:
1. Does the contract have an explicit `require()` that prevents this?
2. Is there a `min()`/`max()` cap in the code?
3. Is the SAT model using unrealistic values (e.g., lltv=0)?
4. Does the constructor enforce bounds that Z3 doesn't know about?

If yes to any → FALSE ALARM, document the guard.
