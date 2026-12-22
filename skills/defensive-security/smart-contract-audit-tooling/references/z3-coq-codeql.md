# Z3 + Coq + CodeQL — Formal Verification & Taint Analysis

Verified workflows from hands-on sessions. All three tools installed and tested.

## Z3 Theorem Prover (v4.12.6)

**Install:** `pip3 install z3-solver`

**Best for:** Quick proofs (seconds), overflow detection, counterexample generation. Use FIRST before heavier formal tools.

### Core workflow: negate-to-prove

```python
from z3 import *

# To PROVE a property: negate it, show unsat
s = Solver()
s.add(preconditions)
s.add(NOT(property))  # negate
if s.check() == unsat:
    print("PROVEN")  # no counterexample exists
elif s.check() == sat:
    print(f"BUG: {s.model()}")  # counterexample = instant bug report
```

### Verified proofs (7 executed, 6 proven + 1 overflow found):

```python
# P1: k-invariant holds after AMM swap (Int = mathematical integers)
s.add(k == reserveUsdc * reserveAsset)
s.add(amountOut == (reserveAsset * amountIn) / (reserveUsdc + amountIn))
newRU = reserveUsdc + amountIn
newRA = reserveAsset - amountOut
s.add(newRU * newRA < k)  # negate
# Result: unsat → PROVEN

# P2: Same with integer division (EVM behavior) — also PROVEN

# P3: Fee never exceeds amount
s.add(fee == (amount * feeBps) / 10000)
s.add(fee > amount)  # negate → unsat → PROVEN

# P4: ERC4626 share price monotonic on deposit — PROVEN

# P5: OVERFLOW DETECTION (BitVec for uint256-exact)
amt = BitVec('amt', 256)
bps = BitVec('bps', 256)
product = BitVec('product', 256)
s.add(product == amt * bps)
s.add(ULT(product, amt))  # overflow: product < amt
s.add(UGT(bps, 1))
# Result: sat → OVERFLOW FOUND with exact values

# P6: CBR coef=0 → zero redemption (confirms real finding) — PROVEN
# P7: Double floor round trip never gains — PROVEN
```

### Key Z3 lessons:
- **Int** = mathematical integers (no overflow). **BitVec('x', 256)** = EVM-exact uint256 with overflow.
- Use **UGT/ULT/UGE/ULE** for unsigned BitVec comparison (not `>`/`<`).
- Counterexamples give exact values → paste directly into bug report.
- Z3 confirms/denies findings from manual review in seconds.
- For Solidity 0.8+ (checked math): overflow reverts, so BitVec overflow = "this would revert" not "this is exploitable". For Solidity <0.8: overflow = silent wrap = CRITICAL.

## Coq Proof Assistant (v8.18.0)

**Install:** `apt-get install -y coq`

**Best for:** Mathematical certainty, library-grade proofs. Slowest but most rigorous.

### Verified proofs (5 compiled):

```coq
Require Import Lia.
Require Import Arith.
Open Scope nat_scope.

(* Zero coefficient returns zero *)
Theorem cbr_zero_returns_zero :
  forall (tokenAmount divisor : nat),
    divisor > 0 ->
    Nat.div (tokenAmount * 0) divisor = 0.
Proof.
  intros tokenAmount divisor HD.
  rewrite Nat.mul_0_r.
  apply Nat.div_small. lia.
Qed.

(* Fee bounded: div(amount*feeBps, base) <= amount *)
Theorem fee_bounded :
  forall (amount feeBps base : nat),
    base > 0 -> feeBps <= base ->
    Nat.div (amount * feeBps) base <= amount.
Proof.
  intros amount feeBps base HB H.
  assert (amount * feeBps <= amount * base) as Hmul by nia.
  assert (base <> 0) as HNZ by lia.
  pose proof (Nat.div_le_mono (amount * feeBps) (amount * base) base HNZ Hmul) as Hdiv.
  rewrite Nat.div_mul in Hdiv. 2: lia.
  exact Hdiv.
Qed.

(* Double floor never increases *)
Theorem double_floor_never_increases :
  forall (a b c : nat),
    b > 0 -> c > 0 ->
    Nat.div (Nat.div (a * b) c * c) b <= a.
Proof.
  intros a b c HB HC.
  assert (b <> 0) as HBNZ by lia.
  assert (c <> 0) as HCNZ by lia.
  pose proof (Nat.div_mul_le (a * b) c) as H1.
  specialize (H1 c HCNZ).
  rewrite Nat.mul_comm in H1.
  rewrite (Nat.mul_comm c (a * b)) in H1.
  rewrite Nat.div_mul in H1. 2: lia.
  pose proof (Nat.div_le_mono (Nat.div (a * b) c * c) (a * b) b HBNZ H1) as H2.
  rewrite Nat.div_mul in H2. 2: lia.
  exact H2.
Qed.
```

### Coq pitfalls (learned through 10+ failed attempts):

1. **Large literals cause stack overflow** — `1000000000000000000` as nat literal triggers warning and can fail. Parameterize: `forall (divisor : nat), divisor > 0 -> ...` instead of hardcoding.
2. **`Nat.div_le_mono` signature:** `forall a b c, c <> 0 -> a <= b -> a/c <= b/c`. Arguments are (numerator_a, numerator_b, divisor, proof_div_neq_0, proof_a_le_b). NOT (a, b, c) with implicit proofs.
3. **`Nat.div_mul_le` in Coq 8.18:** Returns `forall c0, c <> 0 -> c0 * (a/c) <= c0*a/c`. Must `specialize (H1 c HCNZ)` then rewrite `Nat.mul_comm` to get `(a/c)*c <= a`.
4. **`nia` limitations:** Cannot handle nonlinear arithmetic combined with division. Use explicit lemma application (`Nat.div_le_mono`, `Nat.div_mul`, `Nat.div_mul_le`) + `nia` for the linear parts.
5. **Deprecated names:** `Nat.div_le_upper_bound` → `Div0.div_le_upper_bound`, `Nat.div_le_mono` → `Div0.div_le_mono`, `Nat.div_mul_le` → `Div0.div_mul_le` in Coq 8.17+. Old names still work with warnings.
6. **`lia` is a tactic, not a term** — cannot pass as argument to `specialize`. Use `assert (x <> 0) as H by lia.` first.
7. **Compile:** `coqc file.v` — exit code 0 = all proofs verified. Warnings are OK.

### When to use Coq vs Z3:
- Z3: quick checks, counterexamples, overflow detection (seconds)
- Coq: permanent mathematical proofs, library verification (hours)
- Coq proofs are reusable artifacts; Z3 scripts are one-off checks

## CodeQL (v2.26.2)

**Install:**
```bash
curl -sL "https://github.com/github/codeql-cli-binaries/releases/latest/download/codeql-linux64.zip" -o codeql.zip
unzip -q codeql.zip -d /opt/
export PATH="/opt/codeql:$PATH"
codeql version  # 2.26.2
```

**CRITICAL: CodeQL has NO Solidity support.** Supported: Python, Java, JS, C#, C++, Go, Ruby, Rust, Swift. Use Semgrep/Slither for Solidity. Use CodeQL for auditing Python/JS audit scripts and web apps.

### Verified workflow (6 taint-flow findings):

```bash
# 1. Create database
codeql database create python-db --language=python --source-root=.

# 2. Download query pack (first time only)
codeql pack download codeql/python-queries

# 3. Run security-extended suite (52 queries)
codeql database analyze python-db \
  codeql/python-queries:codeql-suites/python-security-extended.qls \
  --format=sarif-latest --output=results.sarif

# 4. Read SARIF results
python3 -c "
import json
with open('results.sarif') as f:
    data = json.load(f)
for run in data.get('runs', []):
    for r in run.get('results', []):
        rule = r.get('ruleId', '?')
        line = r.get('locations',[{}])[0].get('physicalLocation',{}).get('region',{}).get('startLine','?')
        print(f'{rule} (line {line}): {r[\"message\"][\"text\"][:100]}')
"
```

### Findings detected (6 vulnerabilities in test file):
- `py/command-line-injection` (CWE-78) — `os.system(user_input)`, `subprocess.call(body, shell=True)`
- `py/sql-injection` (CWE-89) — string concatenation in SQL query
- `py/path-injection` (CWE-22) — `open("/var/data/" + filename)`
- `py/unsafe-deserialization` (CWE-502) — `pickle.loads(user_input)`
- `py/weak-sensitive-data-hashing` (CWE-327) — `hashlib.md5(password)`

### CodeQL pitfalls:
- `python-security-and-quality.qls` (basic) found 0 on simple test file — use `python-security-extended.qls` for taint-flow detection
- Database creation is the expensive step — cache and reuse
- SARIF output is standard — integrates with GitHub Code Scanning, CI/CD
- Query pack download requires internet (first time only, cached in `~/.codeql/packages/`)

## Cross-Validation Matrix

```
Property                    Z3    Coq   K     Echidna  Certora  CodeQL
──────────────────────────────────────────────────────────────────────
k-invariant holds           ✅    ❌*   ✅    ✅       ✅(spec) —
Fee bounded                 ✅    ✅    —     ✅       ✅(spec) —
Share price monotonic       ✅    ❌*   —     ✅       ✅(spec) —
CBR zero → zero             ✅    ✅    —     —        —        —
Double floor ≤ original     ✅    ✅    ✅    ✅       —        —
Overflow detection          ✅    —     —     —        —        —
Taint-flow vulns            —     —     —     —        —        ✅

* Coq nonlinear+division proofs need manual lemma guidance (nia insufficient)
```

**Strategy:** Z3 first (seconds, catches overflow + quick proofs) → Echidna/Medusa (minutes, finds invariant violations) → Certora/Coq (hours, mathematical proof of fixed invariants) → CodeQL on audit scripts (taint-flow in Python tooling).
