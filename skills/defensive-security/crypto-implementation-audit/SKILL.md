---
name: crypto-implementation-audit
description: "Use when audit pustaka crypto from-scratch (PQC, AEAD)."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [audit, crypto, pqc, aead, rng]
triggers:
  - "audit ML-KEM/ML-DSA/SLH-DSA from scratch"
  - "AEAD atau hash implementasi sendiri"
  - "RNG/zeroize di pustaka kripto"
dependencies: [cargo, python3, rustc]
metadata:
  hermes:
    category: defensive-security
    tags: [audit, cryptography, pqc]
    related_skills: [manual-review-engine, consensus-fork-audit, seed-entropy-audit]
---

# Crypto implementation audit — from-scratch PQC, AEAD, hash and RNG libraries

## When to Use

- Scope berisi pustaka kripto tulis-sendiri (ML-KEM, ML-DSA, SLH-DSA, AES-GCM, ChaCha20-Poly1305, SHA-2/3, RNG, zeroize).
- README menyebut 'ditulis dari spesifikasi, belum diaudit independen' — setiap kelas di bawah bisa diuji lokal tanpa jaringan.
- Audit repo (konsensus, manual review) menyerahkan modul kripto untuk pendalaman.
- Bukan untuk: pemakaian pustaka mapan (bukan audit implementasi); audit protokol DeFi (pakai `manual-review-engine`); entropi seed wallet saja (pakai `seed-entropy-audit`).

A scope asset is a cryptography library written from scratch (ML-KEM, ML-DSA, SLH-DSA, AES-GCM,
ChaCha20-Poly1305, SHA-2/SHA-3/SHAKE, RNG, zeroize) or the crypto core of a chain/SDK. The README
usually says it in one line — "written from scratch to the FIPS specifications, validated against NIST
test vectors, not independently audited" — and that sentence is the invitation: every class below is
testable locally, offline, without touching the network.

Use it also when a repo audit skill (`consensus-fork-audit`, `manual-review-engine`) hands you a crypto
module; this file is the depth for that module.

## 0. Baseline before opinion

```bash
cargo test --offline 2>&1 | tail -5      # record "N passed; 0 failed" verbatim
grep -rc '#\[test\]' src/*.rs            # a suite that exists but is tiny is itself worth noting
```
Green KATs mean the tooling works, not that the library is right: published KATs rarely cover the
boundary values where fixed-point arithmetic and bit packing break. Red KATs are an instant finding.

Record the revision the CONSUMER pins (`Cargo.toml` `rev=`/build log) and `git diff --stat <pin> HEAD`
before treating a HEAD-region defect as live — the shipped revision is what a triager answers with
(`triage-validation` rule 14).

## 1. Never let the code under audit validate itself

Re-implement the numeric parts from the spec in a different runtime (Python) and compare exhaustively
over the parameter set:
- compression/decompression for every `d` and modulus
- `byte_decode`/`byte_encode` against `c mod q` across the full coefficient range
- sampling ranges, hint decoding, packing offsets
Report the comparison as a number ("0 mismatch over the full range"), never as an impression.

## 2. Adversarial probe in its OWN crate

A separate crate (or binary) that depends on the audited library — never a test inside it. Flip every
bit of the MAC tag in both truncation directions, of the AAD and of the nonce/IV; truncate and extend
ciphertexts and signatures; sweep signature bit-flips on a stride. Print the check count and the
failure count: `3269 checks, 0 failed` is evidence, "looks fine" is not. Skeleton:
`references/probe-harness.md`.

## 3. Triage spec deviations by DIRECTION, not by existence

Every from-scratch implementation deviates from the spec. Sort each deviation before writing it up:
- **over-reject** (extra norm / zero / degenerate-key check the spec lacks) → interop or consensus risk
  at most; state the false-positive rate against legitimate keys before anyone calls it a vulnerability
- **extra heuristic inside verify** → interop risk; check it cannot reject a valid signature
- **a missing check that would only have made verification stricter** → fine, say so and move on
- **a missing check that accepts a malformed object** → candidate; prove it by feeding the malformed
  object and quoting the acceptance
Write the direction of every deviation; a list without directions is noise.

## 4. Security-parameter gates: audit the parameter the verifier USES

A soundness/security-bits gate is only as strong as the value it multiplies. Look for a clamp on one side
and the advertised value on the other (shape check uses `min(num_queries, domain/2)`, the bits computation
uses raw `num_queries`). Then ask who chooses the parameter:
- chosen by the verifier from its own constants/config → hardening note, not a finding
- supplied by the prover/attacker (proof header, request body, wire config) → critical class; prove it by
  building a proof under the weak parameter and getting it accepted
Also look for "relaxed" siblings (`*_relaxed`, `*_at_any_strength`, `verify_unsafe`): they matter only if
production code calls them. In-crate tests often alias them (`use ... verify_relaxed as verify`), so grep
the `use` lines, not only the call lines.

## 5. Signed-but-not-displayed attributes

When the structure carries a free-form field (memo, note, metadata) on its way into a signature, check
whether the approval UI renders it. Signed-and-shown is nothing; signed-but-unshown is a real Medium.

## 6. Reporting shape

- quote `file.rs:LINE` for the defect AND for the spec clause it departs from
- paste the probe/KAT numbers verbatim (counts, not adjectives)
- state what is GUARDED too, each with file:line — an honest zero that lists the guarded properties
  (branchless implicit rejection, CTR counters, constant-time tag compare, domain-separated addressing)
  is what makes the next round cheap for the operator
- cap severity at what the exposure trace in §7 allows

## 7. Exposure trace — the step that deletes half the candidates

A probe that calls the library API directly proves the primitive is wrong, not that anything reachable is
wrong. Enumerate production callers, read who supplies their arguments, keep only candidates where
network/peer/user input reaches the function, and ledger the rest with the reason. Same gate as
`triage-validation` rule 11 — run it before drafting, not after a triager asks.

## Pitfalls

- Running the audited crate's own suite from inside the probe crate proves nothing about the library; a
  separate dependency edge is what makes the probe independent.
- Aliasing a relaxed verifier as `verify` inside tests makes both "only tests use it" and "production uses
  it" greppable and both wrong.
- Telemetry payload encryption with `key == IV == build-time password` (AES-CBC, no MAC) is real but Low
  when the payload is sanitised metrics — name the data class that flows through it before rating it.
- A PRNG seeded by the caller (`encaps(ek, m)`) is a KAT affordance; only the OS-random sibling is safe.
  Log it as an API hazard, not a CVE.
- OOM/SIGKILL of the test binary on a small host is a suite property (`--test-threads=1`), not a defect.
- Keep the probe and its output in the target's `evidence/` — a re-runnable probe is what lets the next
  session re-verify instead of re-reading your summary.

## Support files

- `references/probe-harness.md` — AEAD/signature bit-flip probe skeleton, KAT cross-check and
  numeric cross-validation patterns with the counts to report.

## Perintah kunci

1. Baseline KAT dan jumlah test

```bash
cargo test --offline 2>&1 | tail -5 && grep -rc '#\[test\]' src/*.rs
```

2. Bandingkan implementasi dengan runtime lain

```bash
python3 - <<'PY'
# re-implementasi packing dari spesifikasi lalu bandingkan vektor
print('vector check: N cases, 0 mismatch')
PY
```

3. Probe adversarial di crate terpisah

```bash
cargo run --manifest-path probe/Cargo.toml 2>&1 | tail -3
```

## Jebakan

- **KAT hijau bukan bukti benar**: vektor NIST/Wycheproof jarang menyentuh nilai batas tempat fixed-point dan packing patah. Tambahkan uji batas dan probe adversarial.
- **Verifier sebagai sumber parameter**: bila parameter keamanan datang dari prover/header (bukan konstanta verifier), itu kelas kritis — buktikan dengan menerima proof di parameter lemah.
- **Wycheproof** (repo C2SP, pushed 2026-12-14) berisi vektor JSON dengan hasil yang diharapkan; pakai sebagai pembanding eksternal, bukan pengganti probe.
- **NIST FIPS 203/204/205**: ML-KEM, ML-DSA, SLH-DSA adalah tiga standar terpisah — jangan menyamakan parameter set antar standar.
- **Revisi yang dipin konsumen** (`rev=` di Cargo.toml) menentukan apakah cacat di HEAD masih hidup.

## Kriteria selesai

- [ ] Perbandingan ulang di runtime lain dilaporkan sebagai angka (mis. 0 mismatch / N kasus).
- [ ] Probe adversarial di crate terpisah melaporkan jumlah cek dan gagal.
- [ ] Setiap deviasi spesifikasi diberi arah (over-reject / accept malformed).
- [ ] Jalur exposure (pemanggil produksi) ditelusuri sebelum memberi severity.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://csrc.nist.gov/pubs/fips/203/final — FIPS 203: ML-KEM (key-encapsulation mechanism).
- https://csrc.nist.gov/pubs/fips/204/final — FIPS 204: ML-DSA.
- https://csrc.nist.gov/pubs/fips/205/final — FIPS 205: SLH-DSA.
- https://github.com/C2SP/wycheproof — Wycheproof: vektor uji JSON untuk known attacks (pushed 2026-12-14).
