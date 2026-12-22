#!/usr/bin/env python3
"""Export a signed release APK WITHOUT ever putting a credential in the repo.

Pattern: copy the project to a scratch dir, add the keystore lines to the
SCRATCH copy's export_presets.cfg, export from there, and verify that the
shipped preset is still credential-free. The keystore + password live under
~/.android/, outside any tree you deliver.

Usage:   python3 tools/build_apk.py <output-apk-path>
Install: copy to <project>/tools/build_apk.py  (GAME is derived from __file__)
Adjust:  JAVA_HOME, GODOT, ANDROID_HOME, and the preset name below.
"""
import hashlib
import os
import secrets
import shutil
import subprocess
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH = "/tmp/game-release"
HOME = os.path.expanduser("~")
KS_DIR = os.path.join(HOME, ".android")
KS = os.path.join(KS_DIR, "game-release.keystore")
PASS_FILE = os.path.join(KS_DIR, "game-release.pass")
ALIAS = "gamerelease"
JAVA_HOME = "/usr/lib/jvm/java-17-openjdk-amd64"
GODOT = "/root/godot-bin/godot"          # or just "godot" if it is on PATH
PRESET = "Android"


def ensure_keystore() -> str:
    """Create the throwaway release key once; never print the password."""
    os.makedirs(KS_DIR, exist_ok=True)
    if not os.path.exists(PASS_FILE):
        with open(PASS_FILE, "w") as fh:
            fh.write(secrets.token_urlsafe(24))
        os.chmod(PASS_FILE, 0o600)
    password = open(PASS_FILE).read().strip()
    if not os.path.exists(KS):
        r = subprocess.run([
            f"{JAVA_HOME}/bin/keytool", "-genkeypair", "-v",
            "-keystore", KS, "-alias", ALIAS,
            "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
            "-storepass", password, "-keypass", password,
            "-dname", "CN=Prototype, OU=Prototype, O=Prototype, C=ID",
            "-deststoretype", "pkcs12",
        ], capture_output=True, text=True)
        if r.returncode != 0:
            print("keytool FAILED:", r.stderr[-400:])
            sys.exit(1)
    return password


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(GAME), "build", "game.apk")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    password = ensure_keystore()

    if os.path.exists(SCRATCH):
        shutil.rmtree(SCRATCH)
    os.makedirs(SCRATCH)
    shutil.copytree(GAME, os.path.join(SCRATCH, "game"),
                    ignore=shutil.ignore_patterns("*.tmp", ".git"))
    preset = os.path.join(SCRATCH, "game", "export_presets.cfg")
    src = open(preset).read()
    assert "keystore/release" not in src, "scratch preset unexpectedly signed"
    open(preset, "w").write(src + (
        'keystore/release="%s"\nkeystore/release_user="%s"\n'
        'keystore/release_password="%s"\n' % (KS, ALIAS, password)))

    env = dict(os.environ, JAVA_HOME=JAVA_HOME, ANDROID_HOME="/root/android-sdk")
    r = subprocess.run(
        [GODOT, "--headless", "--path", os.path.join(SCRATCH, "game"),
         "--export-release", PRESET, out],
        capture_output=True, text=True, env=env, timeout=900)
    for line in (r.stdout + r.stderr).strip().splitlines()[-6:]:
        print("   ", line)
    if not os.path.exists(out):
        print("EXPORT FAILED: no APK written")
        sys.exit(2)
    print("APK:", out)
    print("size:", os.path.getsize(out), "bytes")
    print("sha256:", hashlib.sha256(open(out, "rb").read()).hexdigest())
    print("shipped preset still credential-free:",
          "keystore/release" not in open(
              os.path.join(GAME, "export_presets.cfg")).read())


if __name__ == "__main__":
    main()
