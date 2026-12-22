#!/usr/bin/env python3
"""Sonde izin SES sebuah kunci AWS: turunkan sandi SMTP (algoritma resmi v4/v2), coba login, opsional peta kirim.

  python3 aws_ses_smtp.py <AK> <SK> --login
  python3 aws_ses_smtp.py <AK> <SK> --peta --kepada x@y.z

--login  : login + QUIT di 5 region (tidak mengirim apa pun).
--peta   : login lalu coba kirim per (region x pengirim), jeda 1,1 dtk (batas sandbox 1/dtk).
Klasifikasi jawaban: KIRIM-OK | DITOLAK-IZIN | PENGIRIM-BELUM-VERIFIKASI | KUOTA/RATE | LAIN.
"""
import argparse, base64, hashlib, hmac, smtplib, ssl, time

REGION = ["us-east-1", "us-east-2", "us-west-2", "ap-southeast-1", "ap-south-1"]


def _h(k, m):
    return hmac.new(k, m.encode(), hashlib.sha256).digest()


def v4(secret, region):
    k = _h(("AWS4" + secret).encode(), "11111111")
    for t in (region, "ses", "aws4_request", "SendRawEmail"):
        k = _h(k, t)
    return base64.b64encode(bytes([0x04]) + k).decode()


def v2(secret):
    return base64.b64encode(bytes([0x02]) + hmac.new(
        secret.encode(), b"SendRawEmail", hashlib.sha256).digest()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ak"); ap.add_argument("sk")
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--peta", action="store_true")
    ap.add_argument("--kepada", default="")
    ap.add_argument("--dari", nargs="*", default=[])
    ap.add_argument("--region", nargs="*", default=REGION)
    a = ap.parse_args()
    if not (a.login or a.peta):
        ap.error("pilih --login atau --peta")

    for region in a.region:
        sandi = v4(a.sk, region)
        try:
            s = smtplib.SMTP(f"email-smtp.{region}.amazonaws.com", 587, timeout=20)
            s.ehlo(); s.starttls(context=ssl.create_default_context()); s.ehlo()
            s.login(a.ak, sandi)
        except smtplib.SMTPAuthenticationError as e:
            # v2 hanya dicoba bila v4 ditolak auth: user IAM lama memakai varian lama
            try:
                s = smtplib.SMTP(f"email-smtp.{region}.amazonaws.com", 587, timeout=20)
                s.ehlo(); s.starttls(context=ssl.create_default_context()); s.ehlo()
                s.login(a.ak, v2(a.sk)); print(f"[{region}] LOGIN v2 OK", flush=True)
            except Exception as e2:
                print(f"[{region}] LOGIN GAGAL {str(e2)[:80]}", flush=True); continue
        except Exception as e:
            print(f"[{region}] galat {type(e).__name__} {str(e)[:70]}", flush=True); continue
        else:
            print(f"[{region}] LOGIN OK", flush=True)
            if not a.peta:
                s.quit(); continue

        if not a.kepada or not a.dari:
            s.quit(); continue
        for dari in a.dari:
            time.sleep(1.1)
            pesan = (f"From: {dari}\r\nTo: {a.kepada}\r\nSubject: SES probe {region}\r\n"
                     "Content-Type: text/plain; charset=utf-8\r\n\r\nprobe\r\n").encode()
            try:
                s.sendmail(dari, [a.kepada], pesan)
                print(f"[{region}] {dari:26} KIRIM-OK", flush=True)
            except Exception as e:
                t = str(e)
                v = ("DITOLAK-IZIN" if "SendRawEmail" in t else
                     "PENGIRIM-BELUM-VERIFIKASI" if "not verified" in t.lower() else
                     "KUOTA/RATE" if any(x in t.lower() for x in ("quota", "throttl", "rate")) else
                     "LAIN: " + t[:200])
                print(f"[{region}] {dari:26} {v}", flush=True)
        try:
            s.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()
