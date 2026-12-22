---
name: tmux
description: "Use when tmux sessions must survive SSH disconnects."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Tmux

## When to use

- Use when setting up or managing persistent terminal sessions on remote servers
- Use when the user needs to run long-running processes that survive SSH disconnects
- Use when scripting multi-pane terminal layouts (e.g., logs + shell + editor)
- Use when automating `tmux` commands from bash scripts without user interaction
- Bukan untuk: menjalankan proses sekali selesai di foreground (cukup `bash -c`); terminal
  interaktif lokal tanpa kebutuhan persistensi; mengelola daemon/unit (pakai systemd); mengirim
  perintah ke pane milik sesi user lain tanpa izin.

## Alur kerja

1. Cek biner: `command -v tmux || apt-get install -y tmux` (di host ini tmux belum terpasang).
2. Buat sesi idempoten: `tmux has-session -t name 2>/dev/null || tmux new-session -d -s name -x 220 -y 50`.
3. Tambah window/pane dengan target eksplisit `session:window.pane`; beri nama window.
4. Jalankan perintah dengan `send-keys ... Enter` atau langsung sebagai argumen `new-session`/`split-window`.
5. Ambil bukti: `tmux capture-pane -p -t session:window.pane | tail -30`, atau `pipe-pane` ke log.
6. Bersihkan: `kill-session`/`kill-window` yang spesifik; jangan `kill-server` di mesin bersama.

## Session Management

```bash
# Create a new named session
tmux new-session -s work

# Create detached (background) session
tmux new-session -d -s work

# Create detached session and start a command
tmux new-session -d -s build -x 220 -y 50 "make all"

# Attach to a session
tmux attach -t work
tmux attach          # attaches to most recent session

# List all sessions
tmux list-sessions
tmux ls

# Detach from inside tmux
# Prefix + d   (Ctrl-b d)

# Kill a session
tmux kill-session -t work

# Kill all sessions except the current one
tmux kill-session -a

# Rename a session from outside
tmux rename-session -t old-name new-name

# Switch to another session from outside
tmux switch-client -t other-session

# Check if a session exists (useful in scripts)
tmux has-session -t work 2>/dev/null && echo "exists"
```

## Window Management

```bash
# Create a new window in the current session
tmux new-window -t work -n "logs"

# Create a window running a specific command
tmux new-window -t work:3 -n "server" "python -m http.server 8080"

# List windows
tmux list-windows -t work

# Select (switch to) a window
tmux select-window -t work:logs
tmux select-window -t work:2       # by index

# Rename a window
tmux rename-window -t work:2 "editor"

# Kill a window
tmux kill-window -t work:logs

# Move window to a new index
tmux move-window -s work:3 -t work:1

# From inside tmux:
# Prefix + c     — new window
# Prefix + ,     — rename window
# Prefix + &     — kill window
# Prefix + n/p   — next/previous window
# Prefix + 0-9   — switch to window by number
```

## Pane Management

```bash
# Split pane vertically (left/right)
tmux split-window -h -t work:1

# Split pane horizontally (top/bottom)
tmux split-window -v -t work:1

# Split and run a command
tmux split-window -h -t work:1 "tail -f /var/log/syslog"

# Select a pane by index
tmux select-pane -t work:1.0

# Resize panes
tmux resize-pane -t work:1.0 -R 20   # expand right by 20 cols
tmux resize-pane -t work:1.0 -D 10   # shrink down by 10 rows
tmux resize-pane -Z                   # toggle zoom (fullscreen)

# Swap panes
tmux swap-pane -s work:1.0 -t work:1.1

# Kill a pane
tmux kill-pane -t work:1.1

# From inside tmux:
# Prefix + %     — split vertical
# Prefix + "     — split horizontal
# Prefix + arrow — navigate panes
# Prefix + z     — zoom/unzoom current pane
# Prefix + x     — kill pane
# Prefix + {/}   — swap pane with previous/next
```

## Perintah nyata (otomasi & bukti)

```bash
# buat sesi idempoten lalu jalankan perintah
tmux has-session -t work 2>/dev/null || tmux new-session -d -s work -x 220 -y 50
tmux send-keys -t work:0 "cd /srv/app && python3 worker.py" Enter

# cek output pane tanpa attach (bukti)
tmux capture-pane -p -t work:0 | tail -30
tmux list-panes -t work -F '#{pane_index} #{pane_current_command} #{pane_dead}'

# rekam seluruh output ke file
tmux pipe-pane -o -t work:0 'cat >> /tmp/work.log'

# tunggu sinyal dari pane (sinkronisasi skrip)
tmux wait-for -S build_done
tmux wait-for build_done

# konfirmasi sesi masih hidup sesudah SSH putus
tmux ls | grep -q '^work:' && echo alive
```

## Scripting a Full Workspace Layout

```bash
#!/usr/bin/env bash
set -euo pipefail
S=work
tmux has-session -t "$S" 2>/dev/null || tmux new-session -d -s "$S" -x 220 -y 50 -n editor
tmux new-window -t "$S" -n logs "tail -f /var/log/app.log"
tmux new-window -t "$S" -n shell
tmux select-window -t "$S":editor
tmux split-window -h -t "$S":editor "watch -n2 'uptime'"
```

## Configuration (`~/.tmux.conf`)

```tmux
set -g mouse on
set -g history-limit 100000
set -g base-index 1
setw -g pane-base-index 1
set -g remain-on-exit on
set -g @plugin 'tmux-plugins/tpm'
run '~/.tmux/plugins/tpm/tpm'
bind -n M-1 select-window -t 1
```

## Copy Mode and Scrollback

- Prefix + `[` enters copy mode; arrows/PgUp scroll; Space starts selection, Enter copies.
- `tmux capture-pane -p -S -200` prints the last 200 lines to stdout (works when copy-mode UI cannot).
- Mouse mode makes selection copy to the system clipboard on some setups; otherwise pipe to
  `xclip -selection clipboard`.
- `set -g history-limit` only affects new panes; existing panes keep the old limit.

## Best Practices

- Always name sessions (`-s name`) in scripts — unnamed sessions are hard to target reliably
- Use `tmux has-session -t name 2>/dev/null` before creating to make scripts idempotent
- Set `-x` and `-y` when creating detached sessions to give panes a proper size for commands that check terminal dimensions
- Use `send-keys ... Enter` for automation rather than piping stdin — it works even when the target pane is running an interactive program
- Keep `~/.tmux.conf` in version control for reproducibility across machines
- Read-only attach (`-r`) is appropriate when sharing sessions with others to prevent accidental input
- Quote targets with braces when session names contain special chars: `tmux send-keys -t 'work:{0}' ...`

## Common Pitfalls

- **Problem:** `tmux` commands from a script fail with "no server running" — no session exists yet;
  create one (`new-session -d`) or check `has-session` first. Outside a TTY, tmux needs `-d`.
- **Problem:** Pane size is 0x0 when creating a detached session — pass `-x 220 -y 50` (or
  `-d -s name` plus a size); commands that query terminal width misbehave otherwise.
- **Problem:** `send-keys` types the text but doesn't run the command — add `Enter` as the last
  argument; some programs need a short `sleep 0.3` before Enter.
- **Problem:** Script creates a duplicate session each run — guard with
  `has-session 2>/dev/null || new-session`; `new-session -A -s name` attaches-or-creates.
- **Problem:** Copy-mode selection doesn't work as expected — mouse mode intercepts drags; check
  `set -g mouse`, or use `capture-pane` for scripted extraction.
- **Problem:** Pane dies right after the command finishes — set `remain-on-exit on` (or
  `new-session ... "cmd; read"`), then `respawn-pane` to rerun.
- **Problem:** `send-keys` goes to the wrong target because the window index shifted — use named
  windows (`-n logs`) and target `session:window` by name, not index.
- **Problem:** A pane silently exits and the session disappears — inspect exit status with
  `remain-on-exit`, or `list-panes -F '#{pane_dead} #{pane_dead_status}'`.

## Security & Safety Notes

- Prefer `bind -n` for bindings that don't need the prefix, but only for keys that don't conflict with application shortcuts
- `send-keys` executes commands in a pane without confirmation — verify the target (`-t session:window.pane`) before use in scripts to avoid sending keystrokes to the wrong pane
- Avoid storing secrets in tmux window/pane titles or environment variables exported into sessions on shared machines
- Never run `tmux kill-server` on a shared machine; kill only your session.
- `pipe-pane` logs may contain secrets; restrict permissions (`chmod 600`) and remove after use.

## Remote and SSH Workflows

- `ssh host 'tmux new-session -d -s work "long-job"'` starts work without an interactive shell;
  the process survives the SSH disconnect.
- Reattach later with `ssh -t host 'tmux attach -t work'`; use `-r` for read-only viewing.
- For Ansible/systemd, use `tmux new-session -d -s name -x 220 -y 50 <cmd>` and check exit via
  `capture-pane`, not the ssh exit code (SSH returns once detached).

## Rujukan

- references/asli.md

## Sumber

- https://github.com/tmux/tmux/wiki
- https://man7.org/linux/man-pages/man1/tmux.1.html
- https://github.com/tmux-plugins/tpm
- https://github.com/tmux/tmux

## Verifikasi

- `tmux has-session -t work` mengembalikan 0 sesudah pembuatan dan non-zero sesudah `kill-session`.
- Jalankan `capture-pane` sesudah `send-keys`; output harus memuat hasil perintah, bukan sekadar
  editan baris perintah.
- Jalankan skrip layout 2×; `tmux ls | grep -c '^work:'` harus tetap 1.
- Uji kasus salah: `send-keys` ke target `work:99` harus error, bukan mengetik ke pane acak.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
