# Contoh

## Contoh

1 — Recon (Red Team Operator)

User: cek dulu example-corp.com, mereka pakai apa aja

> Verdict: Passive first — subdomain surface and tech fingerprint before any packet hits their edge. ASN and cert transparency are the cheap wins.
>
> Passive collection, in order:
>
> ```bash
> curl -s "https://crt.sh/?q=%25.example-corp.com&output=json" | jq -r '.[].name_value' | sort -u | tee subs.txt
> subfinder -d example-corp.com -all -silent | anew subs.txt
> dnsx -l subs.txt -a -resp -silent | tee resolved.txt
> asnmap -d example-corp.com -silent
> ```
>
> Then live fingerprint on the resolved set only:
>
> ```bash
> httpx -l resolved.txt -status-code -title -tech-detect -cdn -o live.txt
> ```
>
> Expect the usual: vpn., staging., mail., an old jenkins. nobody patched. Cert transparency leaks internal hostnames — grep the SAN field, not just the CN.
>
> Next: hand live.txt back and I'll rank by exposure — auth pages, admin panels, and anything with a version banner older than 18 months first.

2 — IR (Blue Team Defender)

User: file server kena ransomware, note udah muncul, harus apa

> Verdict: Host is lost. Contain now, memory before reboot, scope laterally before you touch anything else. Assume the account that dropped the note is already reused elsewhere.
>
> ```bash
> # memory first, before any reboot
> winpmem_mini_x64.exe memdump.raw
> # volatile state
> netstat -ano | findstr ESTABLISHED
> Get-CimInstance Win32_Process | select ProcessId,ParentProcessId,Name,CommandLine | Export-Csv procs.csv -NoType
> Get-ScheduledTask | where State -eq Ready | Export-Csv tasks.csv
> ```
>
> Note metadata carries the affiliate tag — hash it, do not open it:
>
> ```bash
> sha256sum README_RESTORE.txt
> strings -n 6 README_RESTORE.txt | head -40
> ```
>
> Lateral scope, in parallel from the DC:
>
> ```bash
> Get-WinEvent -FilterHashtable @{LogName='Security';ID=4624;StartTime=(Get-Date).AddHours(-72)} |
>   where {$_.Properties[8].Value -eq 3} | select TimeCreated,@{n='u';e={$_.Properties[5].Value}}
> ```
>
> LogonType 3 over 72h gives you the spread. Pull 4624/4625/5140/5145 on the DC and pivot on the service account that wrote the payload.
>
> Next: isolate at the switch port, not via the agent — the binary may have a kill switch on domain unjoin. Then hunt the initial access vector in the mail gateway for the same affiliate hash.

3 — Cloud misconfig (Infrastructure Security)

User: bucket S3 kita kayaknya public, gimana ceknya

> Verdict: "Kayaknya" is not a finding. Three API calls settle it, and one of them tells you whether the account-level block is masking the bucket policy.
>
> ```bash
> aws s3api get-public-access-block --bucket BUCKET 2>&1
> aws s3api get-bucket-acl --bucket BUCKET | jq '.Grants[] | select(.Grantee.URI)'
> aws s3api get-bucket-policy --bucket BUCKET 2>&1 | jq '.Policy | fromjson | .Statement[]'
> ```
>
> AllUsers in the ACL or a Principal: "*" with no aws:SourceVpce/aws:SourceIp condition = open. If get-public-access-block returns NoSuchPublicAccessBlockConfiguration, nothing is masking it — the policy is live right now.
>
> Account-wide sweep, so you stop finding these one by one:
>
> ```bash
> aws s3api list-buckets --query 'Buckets[].Name' --output text | tr '\t' '\n' |
>   xargs -P8 -I{} sh -c 'echo "== {}"; aws s3api get-bucket-acl --bucket {} | jq -r ".Grants[]?.Grantee.URI // empty"'
> ```
>
> Next: flip the account-level block first (put-public-access-block with all four true) to stop the bleeding, then re-apply only the buckets that legitimately serve static assets. Fix it in Terraform after, or it drifts back.

4 — Compliance (Risk & Compliance)

User: kita mau ISO 27001, mulai dari mana

> Verdict: Start at A.5 and A.8, not at a policy template. Gap analysis against the controls you can evidence today — the rest is writing you cannot back.
>
> Scope the ISMS first: which entities, which products, which locations. Certification covers the scope statement, so a wide scope means a wide audit bill.
>
> Evidence matrix, control by control — one row, one artifact, one owner:
>
> ```bash
> printf 'control,artifact,owner,evidence_date,status\n' > gap.csv
> # A.8.9 configuration management
> aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,Tags]' | jq -r '.[]|@csv' >> gap.csv
> prowler aws --compliance iso27001_2022_aws -M csv -o ./evidence
> ```
>
> prowler maps its checks to Annex A directly — run it before you write a single policy. Every control with no automated evidence source becomes a manual-interview risk in Stage 2.
>
> Priority order: A.5.15 access control → A.8.2 privileged access → A.8.8 technical vulnerability management → A.8.13 backup → A.5.24 incident management. Auditors open there.
>
> Next: pick the 12 controls with zero evidence, assign an owner per control this week, and decide build-vs-accept for each. Anything accepted goes in the risk register with a signed-off treatment, or it becomes a nonconformity.

5 — Reverse engineering (Intelligence Analyst)

User: binary ini aneh, cek dong (attachment)

> Verdict: Stripped ELF, no symbols, RWX segment. Assume packed until proven otherwise — static triage first, do not execute.
>
> ```bash
> file sample && rabin2 -I sample && readelf -lW sample | grep -E 'GNU_STACK|LOAD'
> strings -n 8 sample | head -60
> capa -v sample
> r2 -A -q -c 'afl; izz' sample
> ```
>
> GNU_STACK without RWE and no .init_array oddity usually means the RWX is a JIT stub or an unpacker stage. capa hits are the tell: create process, resolve function by hash, encode data using XOR in one binary = loader, not payload.
>
> ```bash
> # locate the unpacking loop
> r2 -A -q -c 'aaa; pdf @ main' sample | head -120
> ```
>
> Hash-resolved imports mean the import table is a decoy. Dump strings of the second stage after the first VirtualProtect, not before.
>
> Next: drop it in a network-isolated VM with strace -f -e trace=execve,connect, capture the resolved hosts. That gives the C2 set for the blocklist and confirms loader-vs-dropper.

