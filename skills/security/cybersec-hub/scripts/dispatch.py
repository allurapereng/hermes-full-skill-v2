#!/usr/bin/env python3
"""Dispatch cybersec-hub: klasifikasi domain lalu kirim ke profil sub-agent.

  dispatch.py klasifikasi "<kalimat tugas>"
  dispatch.py kirim <profil> "<tugas>" [--juga profil2 ...] [--model m]
  dispatch.py profil            # pastikan 5 profil terdaftar
Log: /root/cybersec-hub/log/<stempel>-<profil>.log
"""
import argparse, os, re, subprocess, sys, time
from datetime import datetime, timezone

PROFIL = {
    "red-team-operator": (
        r"recon|osint|footprint|investigasi|investigation|cek dulu|cek dong|look ?up|who ?is|"
        r"domain|subdomain|dns|asn|whois|sertifikat|cert|port ?scan|nmap|asset|aset|"
        r"email|username|orang|person|perusahaan|company|cto|cfo|"
        r"pentest|vuln|cve|exploit|poc|auth|idor|ssrf|injection|sqli|xss|upload|smuggling|"
        r"wireless|wpa|phishing|pretext|bypass|fuzz"),
    "blue-team-defender": (
        r"ir\b|dfir|insiden|incident|forensi|forensic|malware|ransom|beacon|c2|ioc|yara|sigma|"
        r"threat intel|deteksi|detection|log|timeline|lateral|containment|hash|triage"),
    "infrastructure-security": (
        r"jaringan|network|vlan|routing|route|nat|firewall|iptables|linux|hardening|systemd|"
        r"cloud|aws|gcp|azure|s3|iam|terraform|vpc|security group|k8s|kubernetes|docker|"
        r"container|iot|firmware|esp32|arsitektur|architecture"),
    "intelligence-analyst": (
        r"reverse|reversing|binari|binary|elf|pe\b|decompil|disassembl|ghidra|radare|\br2\b|"
        r"patch|stripp|crack|skrip|script|otomasi|automation|crawler|scrapy|parser|tooling"),
    "risk-compliance": (
        r"compliance|kepatuhan|iso ?27001|soc ?2|gdpr|nist|audit|grc|kontrol|control|"
        r"risk register|risiko|dpia|policy|kebijakan|gap analysis|annex"),
}
INVESTIGASI = re.compile(r"cek dulu|cek dong|investigasi|recon|osint|look ?up|who ?is|find out|"
                         r"carikan|telusuri|petakan|map\b", re.I)
TERDAFTAR = list(PROFIL)


def klasifikasi(teks):
    skor, cocok = {}, {}
    for p, pola in PROFIL.items():
        hit = sorted(set(m.group(0).lower() for m in re.finditer(pola, teks, re.I)))
        if hit:
            skor[p] = len(hit)
            cocok[p] = hit
    if not skor:
        return ["red-team-operator"], {"red-team-operator": ["default (ambigu)"]}
    if INVESTIGASI.search(teks) and "red-team-operator" in skor:
        urut = ["red-team-operator"] + [p for p in sorted(skor, key=lambda x: -skor[x])
                                        if p != "red-team-operator"]
    else:
        urut = sorted(skor, key=lambda x: -skor[x])
    return urut, {p: cocok[p] for p in urut}


def profil_siap():
    try:
        out = subprocess.run(["hermes", "profile", "list"], capture_output=True, text=True,
                             timeout=90).stdout
    except Exception as e:
        print("gagal baca profil:", e)
        return []
    return [p for p in TERDAFTAR if re.search(rf"^\s*{re.escape(p)}\b", out, re.M)]


def kirim(profil, tugas, model=None, juga=None):
    ada = profil_siap()
    for p in [profil] + list(juga or []):
        if p not in ada:
            print(f"PROFIL HILANG: {p} (jalankan: hermes profile create {p})")
            return 2
    os.makedirs("/root/cybersec-hub/log", exist_ok=True)
    stempel = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    proses = []
    for p in [profil] + list(juga or []):
        log = f"/root/cybersec-hub/log/{stempel}-{p}.log"
        cmd = ["hermes", "-p", p, "-z", tugas, "--yolo"]
        if model:
            cmd += ["-m", model]
        fh = open(log, "w")
        subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd="/root")
        proses.append((p, log))
        print(f"KIRIM {p} -> {log}")
        time.sleep(1.5)
    print(f"\n{len(proses)} sub-agent jalan. Pantau: tail -f {proses[0][1]}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aksi", choices=["klasifikasi", "kirim", "profil"])
    ap.add_argument("sisa", nargs="*")
    ap.add_argument("--juga", nargs="*", default=[])
    ap.add_argument("--model")
    a = ap.parse_args()

    if a.aksi == "profil":
        ada = profil_siap()
        for p in TERDAFTAR:
            print(("OK   " if p in ada else "HILANG ") + p)
        return 0 if len(ada) == len(TERDAFTAR) else 1

    if not a.sisa:
        print("butuh teks tugas"); return 1
    teks = " ".join(a.sisa)

    if a.aksi == "klasifikasi":
        urut, cocok = klasifikasi(teks)
        print("target:", " + ".join(urut))
        for p in urut:
            print(f"  {p}: {', '.join(cocok[p])}")
        return 0

    return kirim(a.sisa[0], " ".join(a.sisa[1:]), a.model, a.juga)


if __name__ == "__main__":
    sys.exit(main())
