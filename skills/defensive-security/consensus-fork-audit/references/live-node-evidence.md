# Live-node evidence for a chain-node audit

Use when the repo is in scope and the program also accepts DoS / node-level bugs. Everything here
runs on a local node you started; never point the probes at the project's production RPC.

## 1. Build and start a local node

```bash
export PATH=/usr/local/go26/bin:/usr/local/go/bin:$PATH GOTOOLCHAIN=local
go build -o /tmp/node ./cmd/<binary>

/tmp/node --network testnet --data-dir /root/node-lab/data \
  --api-addr 127.0.0.1:8679 --p2p-port 11335 --max-peers 0 --verbosity 2 \
  > /tmp/node-lab.log 2>&1
```

- `--max-peers 0` disables P2P sync: the RPC comes up at genesis in seconds instead of syncing for
  hours, and no traffic leaves the host.
- **`--network devnet` is usually not a network name.** The flag takes `mainnet|main|testnet|test`
  **or a path to a genesis file**, so `devnet` fails with
  `open genesis file: open devnet: no such file or directory` and the node never starts. Use
  `testnet` for an RPC surface test; a custom devnet needs an actual genesis JSON.
- Wait for the API: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8679/blocks/best` -> 200.

## 1b. Full replay of a public network (fork-transition evidence)

When the program scope includes the fork/upgrade code and the chain has a public testnet, replay it:

```bash
/tmp/node --network testnet --data-dir /root/node-lab/data --api-addr 127.0.0.1:8679 \
  --p2p-port 11335 --max-peers 25 --cache 1024 --verbosity 2
```

- Size the disk first. A testnet at tens of millions of blocks grew the data dir to ~68 GB in a
  couple of hours; check `df -h` and abort if free space is under ~3x the current data dir.
- Cap the trie cache. The default is often 4096 MB; on a 15 GB box a long sync plus that cache gets
  the process OOM-killed (`dmesg | grep -i oom-kill` names the victim). `--cache 1024` and a
  supervisor memory cap keep it alive.
- Sync is **resumable**. A process that dies at height N restarts from N; print `/blocks/best` before
  relaunching so no report claims a replay from genesis when it resumed mid-chain.
- Milestone proof: read the network's fork table from the repo (named-network genesis id -> block
  numbers), then watch a field that appears only after the fork. `baseFee: null` -> non-null is a
  clean, quotable marker that the transition block was validated.
- An invalid block stops the import at that height; that is the only replay result that is a finding.
  Everything before it is just progress.

## 2. Probes that produce quotable numbers

Run them against the local node in this order and record the status + body prefix for each:

```bash
B=http://127.0.0.1:8679
python3 -c "open('/tmp/big.json','w').write('{\"raw\":\"'+'A'*300000+'\"}')"
curl -s -o /tmp/r1 -X POST "$B/transactions" -H 'Content-Type: application/json' \
     --data-binary @/tmp/big.json -w 'body-limit: %{http_code}\n'      # >200KB -> 400 request body too large
curl -s -o /tmp/r2 "$B/blocks/..%2f..%2fetc%2fpasswd" -w 'traversal: %{http_code}\n'
curl -s -o /tmp/r3 "$B/blocks/999999999999" -w 'range: %{http_code}\n'
curl -s -o /dev/null "$B/blocks/best" -w 'alive-after: %{http_code}\n'
```

What each result means:

- body over the limit answered with a clean `400 request body too large` **and** the node still 200
  afterwards = the guard works; write it in the ledger as a negative result, not a finding.
- a `301` on a traversal path is usually normalisation, not disclosure — follow it once and confirm
  what it serves before saying anything.
- an out-of-range block number answered `400 block number out of max uint32` = input validated; a
  panic or a dead process would be the finding.

## 3. Fuzz the decoders (cheap, loud signal)

```bash
go test -run=XXX -fuzz=FuzzTransactionDecoding -fuzztime=90s ./tx/
go test -run=XXX -fuzz=FuzzBlockDecoding       -fuzztime=90s ./block/
```

- Quote the **final** `elapsed: 1m30s, execs: N` line. Mid-run lines undercount by millions and a
  report carrying the wrong number gets challenged.
- New `testdata/fuzz/` entry = crash corpus = finding candidate. No new file = nothing found.
- `-run=XXX` keeps the ordinary tests from running under fuzz mode.

## 4. Stopping the node without collateral damage

Never `pkill -f`: on a shared host it kills other sessions' shells. The background wrapper of a
`cmd; echo` launcher is a **shell**, and killing it leaves the real binary running.

```bash
ps -eo pid,ppid,args | grep '[/]tmp/node --network'
kill <child-pid>                       # the binary, not the /bin/sh wrapper
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8679/blocks/best   # 000 = stopped
```

## 4b. Supervising a long replay with PM2 (and not lying to yourself)

```bash
export HOME=/root
pm2 start /tmp/node --name node-replay --max-memory-restart 9G -- \
  --network testnet --data-dir /root/node-lab/data --api-addr 127.0.0.1:8679 \
  --p2p-port 11335 --max-peers 25 --cache 1024
```

- A stale node holding the DB lock makes every restart fail with
  `open main database [.../main.db]: resource temporarily unavailable`, and PM2 loops to `errored`.
  Kill the *child* binary found via `ps -eo pid,ppid,args`, then restart.
- `pm2 list` showing `online` is not proof of work. Verify with three independent signals: RPC
  answers, `pm2 logs` advancing, and the log file's mtime vs `date`. A process that died hours ago
  still reads "online" in a stale list; the giveaway is a log mtime far behind the wall clock.
- `RPC` returning `000` while the log prints `Syncing log db 794118/794118` is a reindex, not a
  death — check the PID before writing either conclusion in the ledger.

## 5. What to put in the ledger

One table row per probe with the command's status and body prefix, plus a closing line naming the
classes that were **not** exercised (fork transition on real chain data, mempool pressure, P2P
gossip). An honest "guards held" table is worth more to the next session than prose.
