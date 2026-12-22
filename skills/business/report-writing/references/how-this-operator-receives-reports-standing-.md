# HOW THIS OPERATOR RECEIVES REPORTS (standing preference)

## HOW THIS OPERATOR RECEIVES REPORTS (standing preference)

- **Paste-ready, inline in chat, one block per platform field.** Not a ZIP, not a PDF, not a file dump: he copies
  field by field into the platform form himself. Zip/PDF only when he explicitly asks for one.
- **Cover exactly the fields the live form asks for, in its order:** Title / Severity / Category / Description /
  Impact / Steps to reproduce / Suggested fix / Attachments. If the form has an extra field, mirror it. A finding
  with no matching field is not ready to ship.
- **Attachments = real absolute paths on disk**, one per line, so nothing has to be searched for at submit time.
  Verify each path exists before listing it.
- **Report body in English** (these platforms are English-language); the chat explanation around it stays in
  Indonesian. Do not translate the technical body into Indonesian, and do not mix both languages inside one field.
- **Operator submits; the agent prepares.** Never submit, never auto-fill a platform form, never post to a program
  channel on his behalf. Label drafts that must not go out (e.g. "DO NOT SUBMIT") at the top of the block.
- **Scope-ambiguous host → ticket first, or an explicit Scope note.** When the defective control lives on a host
  that is NOT listed verbatim in the asset table (typical case: the backend API behind an in-scope SPA), either
  (a) send a short scope-clarification message before submitting, or (b) include a "Scope note" paragraph naming the
  in-scope asset, the unlisted host, and that you will withdraw if it is out of scope. Never quietly submit an
  unlisted host as if it were in scope, and never inflate to compensate for the scope doubt.
- **Severity honesty beats severity theatre.** Downgrade your own claim the moment counter-evidence appears, and say
  so in both the report and chat (a Medium becomes a Low when the escalation is disproven; an unlisted host caps the
  claim at what was demonstrated). Self-downgrades build the credibility that survives triage.
- **Setiap form siap-tempel WAJIB disertai jalan masuknya:** URL halaman submit program (launcher), jalur klik singkat,
  dan status gerbang akun — biaya submit, poin reputasi, KYC. Operator yang submit sendiri butuh pintunya, bukan hanya
  isi laporannya. Kelas yang BELUM diuji ditulis di catatan chat, bukan di badan laporan.
- **Kenaikan severity setelah laporan terkirim = ADDENDUM di tiket yang sama**, bukan tiket baru. Buka dengan
  "Adding an addendum to this report, because what I originally submitted was the read side only", taruh bukti barunya,
  lalu tutup dengan "Requested severity: <naik>" plus kalimat yang MENYEBUT pemicunya. Dua tiket untuk satu kontrol yang
  sama = duplikat, walau buktinya berbeda.
- **Five-layer necessity appendix for strong crypto/contract findings** (keeps the body short, makes the claim hard to
  dispute): invariant broken in one sentence -> minimal trigger sequence from a shrunk counterexample -> one-command
  reproduce with exit code -> formal/symbolic evidence OR its stated limit -> one-sentence necessity claim. Ship the raw
  logs as attachments, not inline transcripts.

---

