# Alat per domain — pasang, cek, padanan

Cek dulu, janji kemudian. Kalau alat tidak ada, pakai padanan di kolom kanan dan sebutkan penggantinya di laporan.

## Recon / OSINT

| Alat | Pasang | Fungsi | Padanan kalau tidak ada |
|---|---|---|---|
| curl + jq | apt: curl jq | crt.sh, API publik, parsing JSON | `python3 -c` urllib |
| subfinder | `go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest` | enumerasi subdomain | crt.sh + rapidDNS + `dig` loopp |
| dnsx | go install projectdiscovery/dnsx | resolve massal | `python3` socket.getaddrinfo |
| httpx | go install projectdiscovery/httpx | fingerprint HTTP, status, tech | `curl -sS -o /dev/null -w '%{http_code}'` |
| anew | go install tomnomnom/anew | dedup append | `sort -u` |
| asnmap | go install projectdiscovery/asnmap | ASN dari domain | whois -h whois.radb.net -- '-i origin AS…' |
| nmap | apt | port scan | `python3` socket connect, atau `bash /dev/tcp/host/port` |
| masscan | apt | sweep besar | nmap -p- --min-rate |
| whatweb / wafw00f | pip | WAF & tech fingerprint | header grep via curl -D- |

## Uji web

| Alat | Pasang | Padanan |
|---|---|---|
| ffuf | go install ffuf/ffuf | `curl` loop dengan wordlist kecil |
| feroxbuster | release GitHub | ffuf |
| nuclei | go install projectdiscovery/nuclei | tes manual per template |
| sqlmap | pip | manual `'` + `--` |
| dalfox (XSS) | go install hahwul/dalfox/v2 | payload manual + HTML escape check |

## Insiden / forensi

| Alat | Pasang | Catatan |
|---|---|---|
| velociraptor | release GitHub | hunt massal, artefak VQL |
| kape / winpmem | unduh manual di host Windows | memory dulu sebelum reboot |
| volatility3 | pip | dump memory offline |
| chainsaw | cargo install chainsaw | triase EVTX cepat |
| yara | apt | aturan deteksi berkas |
| sigma-cli | pip | konversi aturan Sigma |

## Infrastruktur / cloud

| Alat | Pasang | Padanan |
|---|---|---|
| awscli v2 | bundel resmi AWS | boto3 `python3 -c` |
| prowler | pip (di venv) | pemeriksaan manual per kontrol |
| scoutsuite | pip | sama |
| trivy | apt/GitHub | `docker scout` atau audit manual image |
| kube-bench / kube-hunter | release | cek manual manifest |
| terraform | apt hashicorp | `grep -r acl =` + review module |
| tcpdump / tshark | apt | baca pcap di Wireshark lokal |

## Reverse engineering

| Alat | Pasang | Padanan |
|---|---|---|
| radare2 / rizin | apt | `objdump -d`, ghidra GUI |
| ghidra | unduh | r2 dengan -A |
| capa | pip | strings + grep API call |
| binwalk | pip | `file`, `xxd`, entropi manual |
| upx | apt | `-d` unpack |
| strace / ltrace | apt | jalankan di VM terisolasi |

## GRC

| Alat | Pasang | Catatan |
|---|---|---|
| prowler | pip | memetakan kontrol ISO/SOC2 langsung |
| osv-scanner | go install | CVE dependensi untuk bukti A.8.8 |
| spreadsheet/CSV | – | matriks bukti satu baris per kontrol |

## Aturan pemakaian alat

1. Satu alat satu tujuan. Jangan menembak tiga alat ke target yang sama tanpa alasan.
2. Laju ≤5 req/detik pada target orang lain, kecuali program mengizinkan lebih.
3. Alat yang mengubah keadaan (nuclei -as, sqlmap --risk 3) disebut beda dari yang read-only.
4. Keluaran alat disimpan ke berkas, bukan cuma dicetak — laporan butuh bukti yang bisa diperiksa.
5. Kalau alat gagal karena versi, sebut versinya; jangan menebak penyebabnya.
