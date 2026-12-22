---
name: bun-runtime
description: "Use when running, testing or installing JS with Bun."
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# hx-bun-runtime

> Isi teknis diambil ulang utuh dari `affaan-m/ECC :: .agents/skills/bun-runtime/SKILL.md` (sumber asli).
> Bagian pemicu, alur kerja, perintah, jebakan, verifikasi, dan sumber ditambahkan untuk Hermes.

Bun is a fast all-in-one JavaScript runtime and toolkit: runtime, package manager, bundler, and test runner.

## When to Use

- Memulai proyek JS/TS baru, migrasi dari Node, atau ingin satu toolchain (run + install + test + build).
- Menulis/mendebug skrip atau tes `bun test`, mengatur `bun.lock`, atau deploy ke Vercel dengan runtime Bun.
- Membandingkan apakah Bun aman untuk dependensi yang ada (native addon, `node:` internal).

- **Bukan untuk:** Workers/Deno edge runtime (pakai skill platform masing-masing) atau bundling khusus browser yang butuh plugin Vite/Webpack.

- **Prefer Bun** untuk proyek JS/TS baru, skrip yang butuh install/run cepat, Vercel dengan runtime Bun, dan satu toolchain (run + install + test + build).
- **Prefer Node** untuk kompatibilitas ekosistem maksimum, tooling lama yang mengasumsikan Node, atau dependensi dengan isu Bun yang diketahui.

## Alur Kerja

1. Cek versi: `bun --version`; panduan ini menargetkan Bun 1.4.x.
2. Pasang dependensi dengan `bun install`; commit `bun.lock` (teks), jangan campur `bun.lockb`.
3. Jalankan skrip: `bun run dev` / `bun src/index.ts`; `bun x` untuk npx-style.
4. Tes dengan `bun test`; build dengan `bun build ./src/index.ts --outdir=dist`.
5. Di CI pakai `bun install --frozen-lockfile` lalu `bun test && bun run build`.
6. Untuk Vercel set `bunVersion: "1.4.x"` di `vercel.json`.
7. Audit dependensi: `bun audit` (hanya membaca, tidak mengubah lockfile).

## Perintah

```bash
bun --version || curl -fsSL https://bun.sh/install | bash
bun install --frozen-lockfile
bun run build
bun test
bun pm ls --all
bun audit
bun run --filter <pkg-name> <script>
```

## Jebakan

- `bun install` tanpa `--frozen-lockfile` di CI bisa mengubah lockfile dan membuat build tidak reprodusibel.
- Versi lama memakai `bun.lockb` (biner), versi baru `bun.lock` (teks); jangan commit keduanya.
- Belum 100% kompatibel Node: sebagian native addon dan `node:` internal langka masih gagal; uji sebelum produksi.
- Nama flag CLI bisa berubah antar rilis (runtime 1.4 ditulis ulang ke Rust); cek `bun --help` sebelum mengandalkan flag.
- `bun audit` melewati registry berlingkup yang tidak punya endpoint advisory dan itu tidak memengaruhi exit code.
- `bun audit fix` mengubah lockfile + node_modules; perlakukan seperti install yang memodifikasi.
- Di host ini `bun` belum terpasang (`bun: command not found`), jadi pasang dulu sebelum menjalankan contoh.

---

## How It Works

- **Version baseline**: guidance below targets Bun 1.4.x. Check the actual version with `bun --version` before relying on flag names, since CLI flags can change between releases.
- **Runtime**: Drop-in Node-compatible runtime, built on JavaScriptCore. As of Bun 1.4 the runtime itself is implemented in Rust (migrated from Zig). Not 100% Node-compatible — some native addons, less-common `node:` internal APIs, and packages that depend on Node-specific internals can still fail; verify before depending on it in production.
- **Package manager**: Bun includes a package manager; installation performance depends on the project, network conditions, and cache state. Lockfile is `bun.lock` (text) by default in current Bun; older versions used `bun.lockb` (binary) — Bun still reads that format for migration, but new projects should use `bun.lock`.
- **Bundler**: Built-in bundler and transpiler for apps and libraries.
- **Test runner**: Built-in `bun test` with a Jest-like API.

**Migration from Node**: Replace `node script.js` with `bun run script.js` or `bun script.js`. Run `bun install` in place of `npm install`; most packages work. Use `bun run` for npm scripts; `bun x` for npx-style one-off runs. Node built-ins are supported; prefer Bun APIs where they exist for better performance.

**Package and workspace commands**: `bun add <pkg>` / `bun remove <pkg>` / `bun update [pkg]` manage dependencies; `bun outdated` lists stale deps. `bun pm ls` lists project dependencies and resolved versions using the lockfile; `--all` includes transitive dependencies. It is not an integrity check of installed file contents. [`bun audit`](https://bun.com/docs/pm/cli/audit) queries registry advisories using package names and versions from `bun.lock`; it does not modify `package.json`, `bun.lock`, or `node_modules`. Review approved destinations before sending private package metadata. Packages whose scoped registry lacks an advisory endpoint are skipped and do not affect the exit code. `bun audit fix` upgrades and installs dependencies, changing the lockfile and installed packages and sometimes direct version pins; review it as a modifying install operation, including applicable lifecycle scripts. `bun dedupe` collapses duplicate installs, and `bun prune` removes packages no longer referenced. Monorepos use a root `workspaces` array in `package.json` (same convention as npm/yarn); run a script in one workspace with `bun run --filter <pkg-name> <script>`.

**Built-in APIs**: reach for these before adding a dependency — `Bun.file` / `Bun.write` for file I/O, `bun:sqlite` for an embedded SQLite database, `Bun.serve` for an HTTP/WebSocket server, [`Bun.sql`](https://bun.com/docs/runtime/sql) for SQL databases, [`Bun.redis`](https://bun.com/docs/runtime/redis) for Redis, and [`Bun.S3Client`](https://bun.com/docs/runtime/s3) for S3-compatible object storage. See the [1.4 release notes](https://bun.com/blog/bun-v1.4) for the rest of what's new.

**Vercel**: Set `bunVersion: "1.4.x"` in `vercel.json` to use Bun 1.4 (Rust runtime). See [Vercel's Bun runtime docs](https://vercel.com/docs/functions/runtimes/bun). Build: `bun run build` or `bun build ./src/index.ts --outdir=dist`. Install: `bun install --frozen-lockfile` for reproducible deploys.

**Reference**: [Bun 1.4 release notes](https://bun.com/blog/bun-v1.4).

## Examples

### Run and install

```bash
# Install dependencies (creates/updates bun.lock)
bun install

# Run a script or file
bun run dev
bun run src/index.ts
bun src/index.ts
```

### Scripts and env

```bash
bun run --env-file=.env dev
FOO=bar bun run script.ts
```

### Testing

```bash
bun test
bun test --watch
```

For CI on Bun 1.4, available options include `bun test --changed[=<ref>]` for affected tests, `bun test --isolate` for per-file globals, `bun test --parallel[=<n>]` for worker processes, and `bun test --shard=<n>/<count>` for CI partitioning. `--isolate` creates a fresh JavaScript global for each file in the same process and cleans up documented per-file resources; it is not a process or security sandbox. `--parallel` enables it by default. `--timings=<file>` reads prior durations for scheduling; `--update-timings` records durations. Example: `bun test --parallel --timings=./test-timings.json --update-timings`. Check the installed version's help and documentation before choosing timing-file paths for a multi-shard workflow.

```typescript
// test/example.test.ts
import { expect, test } from "bun:test";

test("add", () => {
  expect(1 + 2).toBe(3);
});
```

### Runtime API

```typescript
const file = Bun.file("package.json");
const json = await file.json();

Bun.serve({
  port: 3000,
  fetch(req) {
    return new Response("Hello");
  },
});
```

## Best Practices

- Commit the lockfile (`bun.lock`) for reproducible installs.
- Prefer `bun run` for scripts. For TypeScript, Bun runs `.ts` natively.
- Keep dependencies up to date; Bun and the ecosystem evolve quickly.

## Verifikasi

- `bun test && bun run build` dua kali berturut-turut memberi hasil sama.
- `git status` menunjukkan `bun.lock` ter-commit dan tidak ada `bun.lockb` liar.
- `bun pm ls --all` menampilkan versi yang cocok dengan lockfile.

## Sumber

- https://bun.com/docs
- https://bun.com/docs/cli/test
- https://bun.com/docs/runtime/bun-apis
- https://github.com/affaan-m/ECC/blob/main/.agents/skills/bun-runtime/SKILL.md
