# Document fan-out (writing a multi-file reference set)

## Document fan-out (writing a multi-file reference set)

When the work is *writing depth documents* rather than code — one skill's `references/` set, one
audit dossier per subsystem — the contract is different from implementation: children never edit
shared files and never write the entry point.

- **One child = one output file at a disjoint path.** Two children on one file always lose work;
  the parent is the only writer of the entry `SKILL.md` that stitches them.
- **Give every child the same skeleton, in `context`:** what the document must cover (numbered),
  the hard constraints ("commands must be valid on <version>; mark anything version-specific"),
  the size ceiling, and a mandatory closing section — **"what I refused to claim"** — for facts the
  child could not verify. That section is what makes the output trustworthy: it surfaces the
  invented-percentage instinct before it reaches the page.
- **Ask for a machine-checkable return**, not prose: absolute path, byte size, 3–6 key facts, the
  commands actually verified, and the refusals. Then verify **on disk** (`ls -l`, `wc -c`, grep the
  refusal heading) — a child summary is a self-report and can claim a file it never wrote.
- **Do not wait on the whole batch to make progress.** Stragglers happen even with no error: in a
  10-child document wave, 9 finished and one lagged; assembling the nine and writing the entry file
  while the tenth ran cost nothing. Cap the planning number below the ceiling and keep the batch
  small enough that one straggler is not the critical path.
- **Same facts in every context.** Repeat the measured baseline (the numbers, the stack, the
  constraints) in each `context` block — children share no memory, and a child that has to guess the
  baseline writes generic advice.
- **Assemble, then gate.** The parent writes the entry `SKILL.md` as a *decision procedure* over the
  new files (ordered steps, hard gates, pitfalls), runs the format gates, and only then reports.
  Files without a stitched entry point are an unread pile, not a skill.

