# Probe harness — independent cryptographic probes

## Why a separate crate
A probe that lives inside the audited crate shares its build, its feature flags and its bugs. Create
`<workspace>/probe` with a path dependency on the audited crate, run it with
`cargo run --release --offline`, and keep the output next to the finding.

## AEAD bit-flip probe (count everything)
```rust
// counts: tag bytes*8 (both ends), AAD bytes*8, nonce bytes*8, truncations, extensions
fn probe_aead() -> (u64, u64) {
    let (mut checks, mut fails) = (0u64, 0u64);
    let key = [7u8; 32];
    let nonce = [3u8; 12];
    let aad = b"probe";
    let ct = seal(&key, &nonce, aad, b"payload");
    for i in 0..ct.len() {
        for b in 0..8 {
            let mut bad = ct.clone();
            bad[i] ^= 1 << b;
            checks += 1;
            if open(&key, &nonce, aad, &bad).is_ok() { fails += 1; }
        }
    }
    for cut in 1..ct.len() {            // truncate
        checks += 1;
        if open(&key, &nonce, aad, &ct[..ct.len() - cut]).is_ok() { fails += 1; }
        checks += 1;
        if open(&key, &nonce, aad, &[ct.clone(), vec![0u8; cut]].concat()).is_ok() { fails += 1; }
    }
    (checks, fails)
}
```
Report `<checks> checks, <fails> failed`. Zero failures over thousands of cases is the sentence that
makes the audit credible; no number means no evidence.

## Signature sweep
- flip every Nth bit (stride keeps a large signature tractable — e.g. `for i in (0..sig.len()).step_by(97)`)
- truncated and extended signature
- correct signature, wrong message; correct message, wrong context/domain tag
- correct pair, wrong public key
Each case must be rejected; a single acceptance is the finding, and it must be re-run 3× before reporting.

## KAT cross-check without trusting the code under audit
- parse the repository's own vector files (CAVP-style `.txt`, `keygen/sigver/encap/decap` folders)
- recompute the parts the spec defines in Python: e.g. `K = G(m || H(ek))[:32]` for ML-KEM encaps
- count how many decapsulation vectors land on the implicit-rejection branch (`k == SHAKE256(z||c, 32)`) —
  that count is the proof that the FO transform exists, independent of the Rust code

## Numeric cross-validation outside the crate
Re-derive the fixed-point helpers and compare over the whole input range, in Python:
- compress/decompress for every `d` in {1,4,5,10,11}
- `byte_decode_12(c) == c mod q` for `c` in `[0, 4096)` (both the multiply-shift form and the division form)
- packing offsets and hint ranges at the parameter boundaries

## Wording that survives triage
```
Berkas uji : evidence/uji-<topik>-<tgl>.txt  (log mentah, bukan ringkasan)
Perintah   : cargo test --offline / cargo run --release --offline (probe)
Hasil      : <N> checks, 0 failed · KAT <n>/<n> lulus · deviasi: <daftar + arahnya>
Kontrol    : vektor yang MEMANG harus ditolak (sig rusak, storage kosong, kunci degenerat)
```
The negative control matters as much as the hit: a probe with no control cannot distinguish "the library
rejects everything" from "the library is correct".
