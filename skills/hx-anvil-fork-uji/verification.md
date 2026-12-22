# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Lab: `anvil --fork-url http://127.0.0.1:8588/base --fork-block-number 72627195 --chain-id 8453 --balance 100`.
- Bukti fork benar: `cast chain-id` = 8453, `cast block-number` = 72627195 (sama dengan blok fork).
- Bukti snapshot/revert: saldo awal 100000000000000000000 → `anvil_setBalance` 0xde0b6b3a7640000 → 1000000000000000000
  → `evm_revert 0x1` → benar (`true`) → saldo kembali 100000000000000000000.
- Uji kasus salah: `anvil_setBalance` dengan hex ganjil ditolak `-32602 odd number of digits` (dicatat sebagai jebakan).
- Token budget: SKILL.md 4,1 KB + 2 rujukan + dorks.
