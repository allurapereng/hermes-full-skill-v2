## PGP-required programs — encrypt the SUBMISSION, not just the attachment

Some programs state the requirement in the brief itself ("Please use our PGP public key to encrypt
any email submissions to us at security@<domain>"). That is a program FORMAT rule (rule 15 family).
When it applies, the finding PDF must travel **inside** an encrypted payload, not as a plaintext
attachment. This does NOT relax RULE 0 — still one draft per finding; "PDF attached" becomes "an
encrypted attachment that decrypts to the report body plus the PDF".

Three things to hold onto:
- **Confirm the requirement** and quote the sentence; if the brief does not ask for PGP, keep the
  plaintext PDF attachment — do not invent an encryption step.
- **The outer body is a plaintext cover note only** (greeting, policy URL, recipient key
  fingerprint, pointer to the encrypted attachment, signature). The vulnerability detail lives
  inside the encrypted payload. This deliberately overrides rule 12 for PGP programs; flag the
  trade-off in the hand-off.
- **Read-back is still mandatory** — for a `.asc` the magic check is `-----BEGIN PGP MESSAGE-----`
  (the analogue of `%PDF-`), plus size+sha256 against the local file and `gpg --list-packets`
  showing the recipient **encryption subkey**.

Full recipe (key extraction from the policy HTML, import, inner-MIME -> gpg -> `.asc`, cover note,
verification, and the MSYS `GNUPGHOME` + long-heredoc traps): `references/pgp-required-programs.md`.

