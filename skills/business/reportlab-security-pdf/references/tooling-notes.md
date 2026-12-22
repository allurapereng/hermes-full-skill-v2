## Tooling notes
- reportlab + PIL exist in BOTH `C:/Users/WINDOWS10/AppData/Local/Programs/Python/Python314/python.exe` and `C:/Users/WINDOWS10/AppData/Local/Python/bin/python.exe` and the Hermes venv.
- On Windows, use native Windows paths in Python (MSYS `/c/...` paths break `open()`); write the generator with write_file and run via terminal (avoid execute_code for long reportlab scripts — escape/quote traps).
- **When `write_file` is not in the toolset, build the generator with `cat > gen.py <<'EOF'` in
  CHUNKS, not one long heredoc.** A single heredoc past ~110-120 lines silently truncates and the
  shell dies with a misleading `unexpected EOF while looking for matching '` (the heredoc never
  closed). Write the header/imports/styles first with `>`, then append the finding stories with
  `>>`, ~50-60 lines per chunk. Keep the source free of literal `&` in the *command* (the terminal
  tool scans the raw command for `&` and rejects it as backgrounding) — define `A = chr(38)` and
  build `esc()` from it (`s.replace(A, A+"amp;")`), and avoid `&` in any repro commands you embed.
  A `mkdir -p` in the same failed command never ran (parse-time failure), so create the output dir
  in a separate call.
- `pdf2image` is NOT installed — don't rely on it for visual preview; use `pypdf` text checks.
- Avoid style names already in `getSampleStyleSheet` (`Code`, `Bullet`, `Title`, `Normal`, `Heading1-6`, `BodyText`) — use custom names.

