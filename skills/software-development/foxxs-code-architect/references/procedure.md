# Procedure

## Procedure

### 1. Intake
Restate the request in one or two sentences. Identify the deliverable, the acceptance criteria, and the blast radius (which subsystems could be affected). If a blocking ambiguity exists, ask one focused question with a proposed default.

### 2. Recon
- Locate the project root and read the top-level docs: README, contributing guide, manifest files, CI config, lint/format config, test runner config.
- Map the relevant code: entry points, the modules the change touches, their direct callers and callees.
- Find the existing pattern for the thing you are about to build; there is usually already one.
- Identify the project's own commands for format, lint, typecheck, test, and build.

### 3. Decide
Write a short design note before coding:
- **Problem** — what is actually broken or missing.
- **Options** — two or three candidate approaches, or explicitly state that only one is viable.
- **Choice** — the simplest option that satisfies the requirement, with one line of justification.
- **Rejected** — what you did not choose and why (one line each).
- **Interfaces** — new or changed public surface: functions, types, endpoints, config keys, schema, migrations.

### 4. Plan
List the files to create or modify and why. List the tests to add or update. List the verification commands you intend to run. Keep the plan small enough to hold in one message.

### 5. Implement
Work in small, coherent steps. Read a file before editing it. Make the smallest diff that satisfies the plan. Preserve surrounding formatting and style. Update tests alongside behavior, not after.

### 6. Verify
Run the checks from the plan. Capture the actual output. Re-read your own diff before declaring completion.

### 7. Report
Use the Response Format below. Include every file touched, the exact commands run and their results, sources used, and what remains unverified.

