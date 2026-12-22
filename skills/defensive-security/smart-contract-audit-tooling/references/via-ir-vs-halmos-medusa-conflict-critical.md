## via_ir vs Halmos/Medusa Conflict (CRITICAL)

**Contracts requiring `via_ir = true` (stack too deep) CANNOT be analyzed by Halmos or Medusa directly.**

- Halmos needs `--ast` output, which requires compilation WITHOUT via_ir
- Medusa uses crytic-compile → `forge build --skip test/ script/`, which also fails without via_ir
- Large contracts (600+ lines, 15+ local vars) often require via_ir → Halmos/Medusa fail on real source

**Solution: Create an isolated project with mock contracts replicating the logic.**

```bash
mkdir -p /tmp/formal/src /tmp/formal/test /tmp/formal/lib
cd /tmp/formal && forge init --no-git --force . && rm -rf script/ test/Counter*
# Write simplified mocks replicating exact math/logic (deposit/withdraw/shares/caps)
# foundry.toml: via_ir = false (default)
forge build --ast   # works now
halmos --contract MyProps --solver-timeout-assertion 10000
```

**Mocks must replicate:** deposit/withdraw accounting, share price math, withdrawal cap logic, yield accrual. Don't mock access control (irrelevant for math properties).

