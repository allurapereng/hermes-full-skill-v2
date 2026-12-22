# reverse-engineer-anything (sumber lama, digabung)


# REA

## When to Use
Reverse engineer native, managed, Electron/JavaScript,.

Use REA when a claim depends on a shipped binary or package, decompilation,
requested runtime evidence, or comparison with
behavior not established by available source. For ordinary analysis of a
complete source repository, use normal repository tools and do not run REA
readiness or provider commands.

## Continue when no route recognizes the file

A `file_format_rejected` refusal means no REA format route reads the file, not
that it cannot be analyzed. Keep working and keep the facts attributable:

1. Start from `details.file_bytes` and `details.leading_bytes`, and identify
   the magic from published specifications where you can.
2. Run `inspect_byte_entropy` for the SHA-256 and its high- and low-entropy
   ranges, as places to inspect. Entropy measures byte distribution only: it
   does not establish plaintext, compression or encryption.
   Use `inspect_yara_matches` when rules apply. Open with `raw-binary` only for
   headerless machine code with a known architecture and entry point.
3. When REA has n