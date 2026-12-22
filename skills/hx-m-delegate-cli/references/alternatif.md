# Perintah langsung per tool (tanpa relay)

Relay di `scripts/relay.mjs` khusus opencode. Untuk tool lain, pakai bentuk langsung + tetap patuhi prosedur
(brief berkas, batas waktu, review sendiri).

## codex
```bash
codex exec --full-auto -C "$REPO" < /tmp/brief.txt
```

## agy
```bash
agy run --cd "$REPO" --brief /tmp/brief.txt --max-turns 12
```

## qoder
```bash
qodercli --version && qodercli --list-models
qodercli run --cd "$REPO" --brief /tmp/brief.txt
```

## pi
```bash
pi --cwd "$REPO" --task /tmp/brief.txt
```

## warp
```bash
oz run --cd "$REPO" --prompt "$(cat /tmp/brief.txt)"
```

## zcode
```bash
ls ~/.config/zcode/cli/config.json
zcode run --cd "$REPO" --brief /tmp/brief.txt
```

## vibe
```bash
vibe --cd "$REPO" --file /tmp/brief.txt
```

## omp
```bash
omp run --dir "$REPO" --brief /tmp/brief.txt
```
Bila bentuk perintah tool berubah, `--help` menang atas berkas ini; perbarui di sini setelah terbukti.
