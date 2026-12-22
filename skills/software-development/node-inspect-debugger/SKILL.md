---
name: node-inspect-debugger
description: 'Use when debugging Node.js with --inspect and CDP.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [nodejs, debugging, inspector, cdp, breakpoints, v8]
triggers: [node inspect, chrome devtools node, node --inspect-brk, debug node test]
dependencies: [node, curl, chrome-devtools-protocol]
metadata:
  hermes:
    category: software-development
    tags: [nodejs, debugging, inspector, cdp, breakpoints, v8]
    related_skills: [python-debugpy, systematic-debugging, browser-testing-with-devtools]
---

# Node.js Inspect Debugger

## Overview

When `console.log` isn't enough, drive Node's built-in V8 inspector programmatically from the terminal. You get real breakpoints, step in/over/out, call-stack walking, local/closure scope dumps, and arbitrary expression evaluation in the paused frame.

Two tools, pick one:

- **`node inspect`** — built-in, zero install, CLI REPL. Best for quick poking.
- **`ndb` / CDP via `chrome-remote-interface`** — scriptable from Node/Python; best when you want to automate many breakpoints, collect state across runs, or debug non-interactively from an agent loop.

**Prefer `node inspect` first.** It's always available and the REPL is fast.

## When to Use

- A Node test fails and you need to see intermediate state (`vitest`, `jest`, `node --test`).
- ui-tui crashes or behaves wrong and you want to inspect React/Ink state pre-render.
- tui_gateway child processes (`_SlashWorker`, PTY bridge workers) misbehave.
- You need to inspect a value in a closure that `console.log` can't reach without patching.
- Perf: attach to a running process to capture a CPU profile or heap snapshot.
- An agent loop needs deterministic, non-interactive inspection (CDP script instead of REPL).

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: error Python (`python-debugpy`), error di browser tab (`browser-testing-with-devtools`), atau debugging dengan print statement yang selesai <1 menit.

## Prerequisites

- Node 18+ (inspector protocol stable since Node 8; `--inspect` flags unchanged).
- Port 9229 free, atau pilih port lain: `node --inspect=127.0.0.1:9230 app.js`.
- `curl` untuk membaca endpoint `/json/list`.
- Untuk CDP script: `npm i chrome-remote-interface` (atau `puppeteer-core` yang sudah membawa CDP client).

## REPL Commands (node inspect)

| Command | Arti |
|---|---|
| `sb('file.js', 42)` | set breakpoint di baris 42; `sb('fn')` di entry fungsi |
| `sb('file.js', 42, 0)` | breakpoint dengan kolom |
| `clear('file.js', 42)` | hapus breakpoint |
| `cont` / `c` | lanjut sampai breakpoint berikutnya |
| `next` / `n`, `step` / `s`, `out` / `o` | step over / into / out |
| `bt` | backtrace (call stack) |
| `repl` | masuk REPL frame yang sedang pause; `Ctrl+D` kembali |
| `exec <expr>` | evaluasi ekspresi di frame pause |
| `pause` | pause proses yang berjalan (tanpa breakpoint) |
| `setBreakpoint(...)` | sama dengan `sb` |
| `scripts` | daftar script yang dimuat |
| `.exit` | keluar dari debugger (proses tetap jalan) |

## Attaching to a Running Process

When the process is already running (e.g. a long-lived dev server or the TUI gateway):

```bash
# 1. Send SIGUSR1 to enable the inspector on an existing process
kill -SIGUSR1 <pid>
# Node prints: Debugger listening on ws://127.0.0.1:9229/<uuid>

# 2. Verify which target is listening (host:port, pid, title)
curl -s http://127.0.0.1:9229/json/list | python3 -m json.tool

# 3. Attach the debugger CLI
node inspect -p <pid>
# or by URL
node inspect ws://127.0.0.1:9229/<uuid>
```

To start a process with the inspector from the beginning:

```bash
node --inspect script.js                # listen on 127.0.0.1:9229, keep running
node --inspect-brk script.js            # listen AND pause on first line
node --inspect=0.0.0.0:9230 script.js   # custom host:port (needed inside Docker)
```

For TypeScript via tsx:

```bash
node --inspect-brk --import tsx script.ts
# or older tsx
node --inspect-brk -r tsx/cjs script.ts
```

If the entrypoint is a wrapper (`npm test`, `pnpm dev`), pass the flag through, not before `npm`:

```bash
NODE_OPTIONS='--inspect-brk' npx vitest run src/app/foo.test.tsx
```

## Running Vitest Tests Under the Debugger

```bash
cd <hermes-agent-repo>/ui-tui
# Run a single test file paused on entry
node --inspect-brk ./node_modules/vitest/vitest.mjs run --no-file-parallelism src/app/foo.test.tsx
```

In another terminal: `node inspect -p <pid>`, then `sb('src/app/foo.tsx', 42)`, `cont`.

Use `--no-file-parallelism` (vitest) or `--runInBand` (jest) so only one worker exists — debugging a pool is painful.

## Programmatic CDP (agent-friendly, non-interactive)

When there is no human to type `cont`, drive the WebSocket directly:

```bash
npm i chrome-remote-interface
```

```js
// inspect-once.mjs — pause at a line, dump locals, resume, exit
import CDP from 'chrome-remote-interface';
const client = await CDP({ port: 9229 });
const { Debugger, Runtime } = client;
await Debugger.enable();
Debugger.paused(async ({ callFrames }) => {
  const top = callFrames[0];
  for (const s of top.scopeChain) {
    if (s.type === 'local' || s.type === 'closure') {
      const { result } = await Runtime.getProperties({ objectId: s.object.objectId });
      console.log(s.type, result.map(p => `${p.name}=${p.value?.value ?? p.value?.description}`));
    }
  }
  console.log('at', top.location);
  await Debugger.resume();
  await client.close();
});
const { breakpointId } = await Debugger.setBreakpointByUrl({
  lineNumber: 41, urlRegex: 'foo\\.js$',
});
console.log('breakpoint', breakpointId);
await Runtime.runIfWaitingForDebugger();
```

Pitfall: `urlRegex` must match the **script URL Node reports**, not the path you typed. Run `Debugger.scriptParsed` and print `url` first when unsure.

## Verification Checklist

After setting up a debug session, verify:

- [ ] `curl -s http://127.0.0.1:9229/json/list` returns exactly the target you expect
- [ ] First breakpoint actually hits (if it doesn't, you likely missed `--inspect-brk` or attached after execution completed)
- [ ] Source listing at pause shows the right file (mismatch = sourcemap issue, see pitfalls)
- [ ] `exec process.pid` in `repl` returns the PID you meant to attach to

## One-Shot Recipes

**"Why is this variable undefined at line X?"**
```bash
node --inspect-brk script.js &
node inspect -p $!
# debug>
sb('script.js', X)
cont
# paused. Now:
repl
> myVariable
> Object.keys(this)
```

**"What's the call path into this function?"**
```
debug> sb('suspectFn')
debug> cont
# paused on entry
debug> bt
```

**"This async chain hangs — where?"**
```bash
# Start with --inspect (no -brk), let it run to the hang, then:
debug> pause
debug> bt
# Now you see the stuck frame
```

**"Profile a running server without stopping it"**
```bash
node --inspect=127.0.0.1:9229 server.js &
# collect a CPU profile for 5s from another shell
node -e "
const CDP=require('chrome-remote-interface');
(async()=>{const c=await CDP({port:9229});const {Profiler}=c;
await Profiler.enable();await Profiler.start();
setTimeout(async()=>{const {profile}=await Profiler.stop();
require('fs').writeFileSync('cpu.cpuprofile',JSON.stringify(profile));
await c.close();},5000);})()"
```

## Jebakan

- **`--inspect-brk` tampak tidak pause**: banyak proses sudah berjalan sebelum flag dibaca (worker thread, cluster fork). Cek `/json/list` — kalau ada lebih dari satu target, pilih `id` yang benar dengan `node inspect -p <pid>`.
- **Port 9229 sudah dipakai** (`EADDRINUSE`): proses lain masih hidup. `lsof -i :9229` lalu matikan, atau pakai `--inspect=127.0.0.1:9230`; jangan asal `pkill node`.
- **`/json/list` 404 atau connection refused**: inspector hanya bind ke `127.0.0.1`; di dalam container perlu `--inspect=0.0.0.0:9229` dan port di-publish. Jangan buka ke publik tanpa auth — inspector memberi eksekusi kode penuh.
- **Baris meleset / file salah**: source map. Pakai `--enable-source-maps` untuk stack trace, dan ingat `sb()` memakai koordinat file **hasil compile** kecuali sourcemap didaftarkan.
- **`SIGUSR1` tidak berefek**: inspector mungkin sudah aktif (Node mencetak pesan sekali saja) atau proses dijalankan lewat `sudo`/user lain. Cek dengan `curl /json/list`, bukan dari layar.
- **`node inspect` keluar dan proses ikut mati** saat `--inspect-brk`: itu normal bila debugger satu-satunya yang menahan event loop; jalankan proses di background lalu attach.
- **Edit file saat paused**: breakpoint pada baris bergeser setelah file berubah; `clear` dan `sb` ulang setelah edit.
- **Async stack terpotong**: `bt` hanya menampilkan frame sinkron. Rekam `async_hooks` atau pakai `--async-stack-traces` (default on di Node 12+) dan lihat kolom `async` di DevTools.

## Verifikasi

- Jalankan `curl -s http://127.0.0.1:9229/json/list` dan cocokkan `webSocketDebuggerUrl` dengan target yang di-debug.
- Ulangi resep yang sama 2×; breakpoint harus hit di baris yang sama.
- Uji kasus negatif: `sb('tidak-ada.js', 1)` harus gagal/beri peringatan, bukan diam-diam jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references

- `references/programmatic-cdp-scripting-from-terminal.md` — Programmatic CDP (scripting from terminal)
- `references/common-pitfalls.md` — Common Pitfalls
- `references/debugging-hermes-ui-tui.md`
- `references/quick-reference-node-inspect-repl.md`
- `references/heap-snapshots-cpu-profiles-non-interactive.md`

## Sumber

- https://nodejs.org/api/debugger.html — flag `--inspect`, `--inspect-brk`, `SIGUSR1`, dan perintah REPL `node inspect`.
- https://nodejs.org/en/learn/getting-started/debugging — alur debugging resmi Node, termasuk attach ke proses berjalan.
- https://chromedevtools.github.io/devtools-protocol/ — domain `Debugger`, `Runtime`, `Profiler` yang dipakai skrip CDP.
