---
name: hermes-s6-container-supervision
description: 'Use when debugging s6 services in the Hermes Docker image.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [hermes, docker, s6-overlay, supervision, container, gateway]
triggers:
  - "service s6 di image Docker Hermes tidak start/restart"
  - "gateway per-profil mati setelah docker restart"
  - "menambah atau mengubah service di s6-rc.d / cont-init.d"
dependencies:
  - akses ke repo hermes-agent (Dockerfile, docker/)
  - docker
  - s6-overlay v3
metadata:
  hermes:
    category: devops
---

# Hermes s6-overlay Container Supervision

## When to use

- Menambah/menghapus service statis di image Docker Hermes (mis. dashboard) yang harus dijaga setiap start.
- Mendiagnosis gateway per-profil yang tidak start, tidak restart, atau tidak selamat dari `docker restart`.
- Memahami mengapa CMD container `/opt/hermes/docker/main-wrapper.sh` dan bagaimana argumen berawalan dash sampai ke program pengguna.
- Mengubah `cont-init.d` (UID remap, seeding volume, rekonsiliasi profil) atau run-script gateway per-profil.

Bukan untuk: menjalankan Hermes Agent dengan Docker sebagai pengguna biasa (lihat `website/docs/user-guide/docker.md`), atau navigasi umum kode hermes-agent (`hermes-agent-dev`).

## Langkah kerja

1. Tentukan lapisan: entrypoint/CMD, cont-init.d, atau service s6-rc.d. Baca file di tabel "Key files" sebelum mengubah.
2. Di dalam container, pakai path absolut `/command/s6-svstat /run/service/<name>` (PATH `/command` hanya untuk proses yang di-spawn pohon supervisi).
3. Baca log boot: `docker logs <c> | grep -E '02-reconcile|stage2|s6'`.
4. Periksa kepemilikan: `docker exec <c> ls -la $HERMES_HOME/profiles` — harus milik `hermes`, bukan root.
5. Perbaiki penyebab (config profil, SOUL.md, izin), lalu `docker restart <c>` dan buktikan service `up`.
6. Uji ulang dengan `docker restart` kedua kali — perbaikan harus bertahan, bukan hanya sekali.

## Perintah

```bash
docker exec <c> /command/s6-svstat /run/service/<name>
docker exec <c> /command/s6-svstat -o up,wantedup,pid,exitcode /run/service/<name>
docker logs <c> 2>&1 | grep -E '02-reconcile|s6|PermissionError'
docker exec --user hermes <c> ls -la /root/.hermes/profiles
docker restart <c>
```

## Key files

| Path | Role |
|---|---|
| `Dockerfile` | s6-overlay install + cont-init.d wiring + `ENTRYPOINT ["/opt/hermes/docker/entrypoint-dispatch.sh"]` |
| `docker/entrypoint-dispatch.sh` | PID-1 dispatcher: exec's `/init` + main-wrapper when the image owns PID 1; on wrapped runtimes (Fly Machines, `docker run --init`) falls back to stage2-hook + main-wrapper directly, restoring the s6 helper PATH first (#38349). |
| `docker/stage2-hook.sh` | The "old entrypoint logic" — UID remap, chown, seed, skills sync. Runs as cont-init.d/01-hermes-setup. |
| `docker/cont-init.d/02-reconcile-profiles` | Calls `hermes_cli.container_boot` on every boot to restore profile gateway slots from the persistent volume. |
| `docker/main-wrapper.sh` | The container's CMD. Routes user args, drops to hermes via `s6-setuidgid`, exec's the chosen program. |
| `docker/s6-rc.d/main-hermes/run` | No-op `sleep infinity` — slot exists so the s6-rc user bundle is valid; main hermes runs as the CMD, not as a supervised service. |
| `docker/s6-rc.d/dashboard/run` | Conditional service — `exec sleep infinity` unless `HERMES_DASHBOARD` is truthy. |
| `docker/entrypoint.sh` | Back-compat shim that `exec`s the stage2 hook. External scripts that hard-coded the old entrypoint path still work. |
| `hermes_cli/service_manager.py` | `S6ServiceManager`: `register_profile_gateway`, `unregister_profile_gateway`, `start/stop/restart/is_running`, `list_profile_gateways`. |
| `hermes_cli/container_boot.py` | `reconcile_profile_gateways()` — walks persistent profiles, regenerates s6 slots, emits `container-boot.log`. |
| `hermes_cli/gateway.py::_dispatch_via_service_manager_if_s6` | Intercepts `hermes gateway start/stop/restart` and routes to s6 when running in a container. |

## Common pitfalls

### "command not found" via `docker exec`

`/command/` (where s6-overlay puts its binaries) is on PATH only for processes spawned by the supervision tree — services, cont-init.d, main-wrapper.sh. `docker exec <c> s6-svstat …` will fail with "command not found"; always use the absolute path `/command/s6-svstat`. The `hermes` binary works because the Dockerfile adds `/opt/hermes/.venv/bin` to the runtime `ENV PATH`.

### Profile directory ownership

The cont-init reconciler runs as hermes (`s6-setuidgid hermes` in `02-reconcile-profiles`). If a profile dir ends up root-owned (e.g. because `docker exec <c> hermes profile create …` ran as root by default), the reconciler can't read SOUL.md and fails with `PermissionError`. Mitigation: `stage2-hook.sh` chowns `$HERMES_HOME/profiles` to hermes on **every** boot, idempotently. Don't remove that block.

### Files written by `docker exec` are root-owned

`docker exec` defaults to root. Either pass `--user hermes` or rely on the stage2 chown sweep next reboot. Don't write files under `$HERMES_HOME/profiles/<name>/` as root manually — the next reconcile pass will sweep them but in-flight operations may hit perm errors.

### Service slot exists but s6-svstat says "s6-supervise not running"

The service directory is on tmpfs and was wiped on container restart. Either the cont-init reconciler hasn't run yet (give it a moment after `docker restart`) or it failed. Check `docker logs <c> | grep '02-reconcile'`.

### Gateway starts then immediately exits (`down (exitcode 1)` in svstat)

Most likely the profile has no model or auth configured. The service slot is correct — the gateway itself is unconfigured. Run `hermes -p <profile> setup` first. The s6 supervisor will keep restarting it; that's the desired behavior (when you fix the config, the next attempt succeeds and stays up).

### Reconciler skipped a profile

The reconciler keys on the **presence of `SOUL.md`** as the "real profile" marker. `hermes profile create` always seeds it. If a profile dir is missing SOUL.md (stray directory, partial restore, backup-in-progress), the reconciler skips it intentionally. Add a `SOUL.md` (even empty) to opt back in.

### "Help, the container exits 143!"

Check whether something is invoking `s6-svscanctl -t` or `/run/s6/basedir/bin/halt` — both cause /init to begin stage 3 shutdown but return 143 (SIGTERM) rather than the desired exit code. This was the Phase 2 architecture pivot from A to B. For container shutdown with a real exit code, you must let the CMD (main-wrapper.sh) exit normally; do **not** try to control exit from a finish script.

## Pitfalls (tambahan)

- **`/command` bukan di PATH `docker exec`** — gunakan `/command/s6-svstat`, `/command/s6-svscanctl`, dst.
- **Slot di tmpfs hilang saat restart** — reconciler harus jalan; kalau tidak, service `s6-supervise not running`.
- **Profil tanpa `SOUL.md` dilewati** reconciler; jangan mengira rusak.
- **Direktori milik root** membuat reconciler `PermissionError`; jangan hapus blok chown di stage2.
- **`exitcode 1` berulang** biasanya config gateway belum lengkap, bukan bug s6 — supervisor sengaja restart terus.
- **`s6-svstat` output**: dokumentasi s6 menyebut format pendek `up (pid …) …` dan opsi `-o up,wantedup,pid,exitcode,…` untuk parsing; jangan mengandalkan teks bebas.
- **Exit 143** dari `s6-svscanctl -t`/`halt` bukan exit code yang diminta; jangan mengatur exit dari finish script.

## Guardrail

- Jangan menghapus blok chown `$HERMES_HOME/profiles` di `stage2-hook.sh`; itu mitigasi kepemilikan root.
- Jangan menulis berkas ke `$HERMES_HOME/profiles/...` sebagai root dari `docker exec`; pakai `--user hermes`.
- Jangan mencoba mengatur exit code container dari finish script; biarkan CMD (`main-wrapper.sh`) keluar normal.
- Jangan menjalankan `s6-svscanctl -t` untuk "restart cepat" di container produksi — itu memicu shutdown stage 3.

## Related skills

- `hermes-agent-dev`: General hermes-agent codebase navigation
- `hermes-tool-quirks`: Specific Hermes-tool workarounds (sed/grep/etc.) — load when debugging the s6 stack's interaction with hermes built-in tools.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `/command/s6-svstat /run/service/<name>` menunjukkan `up` (bukan `down`).
- [ ] `docker logs <c> | grep 02-reconcile` tidak menunjukkan traceback.
- [ ] `docker restart` kedua kali tetap `up` — perbaikan bertahan.
- [ ] Kepemilikan `$HERMES_HOME/profiles` milik `hermes`.
- [ ] Perubahan file disebut path-nya dan alasan arsitekturnya (CMD vs supervised).

## Sumber

- https://skarnet.org/software/s6/s6-svstat.html — format output, opsi `-o up,wantedup,pid,exitcode,…`.
- https://skarnet.org/software/s6/s6-svscanctl.html — `-t` memicu tahap shutdown.
- https://github.com/just-containers/s6-overlay — init stages, cont-init.d, CMD vs service, exit code.

## Detail references
- `references/quick-recipes.md` — Quick recipes
- `references/why-architecture-b-cmd-as-main-program-not-s.md` — Why Architecture B (CMD as main program, not s6-supervised)
- `references/architecture-at-a-glance.md` — Architecture at a glance
