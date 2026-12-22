#!/usr/bin/env python3
"""Dorong setMyCommands dari commands.json. Hanya stdlib.

commands.json: {"default": [{"command": "start", "description": "Start"}],
                "chat": [{"command": "ban", "description": "Ban user"}]}
Pakai: TOKEN=... python3 register-commands.py [commands.json]
"""
import json
import os
import sys
import urllib.request

API = "https://api.telegram.org/bot{}/setMyCommands"
SCOPES = {
    "default": {"type": "default"},
    "all_private": {"type": "all_private_chats"},
    "all_group": {"type": "all_group_chats"},
    "chat": {"type": "all_chat_administrators"},
}


def call(token, payload):
    req = urllib.request.Request(
        API.format(token),
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    token = os.environ.get("TOKEN")
    if not token:
        sys.exit("TOKEN env var required")
    path = sys.argv[1] if len(sys.argv) > 1 else "commands.json"
    with open(path) as f:
        spec = json.load(f)
    for key, commands in spec.items():
        if key not in SCOPES:
            sys.exit(f"scope tidak dikenal: {key} (sah: {', '.join(SCOPES)})")
        if len(commands) > 100:
            sys.exit(f"scope {key}: {len(commands)} command, maks 100")
        for c in commands:
            if len(c["command"]) > 32 or len(c["description"]) > 256:
                sys.exit(f"command tidak sah {c['command']}: panjang melewati batas")
        res = call(token, {"commands": commands, "scope": SCOPES[key]})
        print(f"{key}: {res.get('ok')} ({len(commands)} command)")


if __name__ == "__main__":
    main()
