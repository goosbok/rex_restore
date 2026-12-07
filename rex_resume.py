#!/usr/bin/env python3
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time


def main():
    payload = json.load(sys.stdin)
    session_id = payload.get("session_id", "")
    cwd = payload.get("cwd", "")
    token = os.environ.pop("OSC7577_TOKEN", None)
    if not token or not re.fullmatch(
        r"session_[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", session_id
    ):
        return
    if not os.path.isabs(cwd) or any(ord(char) < 32 for char in cwd):
        return

    owner = os.getppid()
    for _ in range(8):
        command = subprocess.check_output(
            ["ps", "-p", str(owner), "-o", "command="], text=True
        ).strip()
        if command == "kimi-code" or command.startswith("kimi-code "):
            break
        owner = int(subprocess.check_output(
            ["ps", "-p", str(owner), "-o", "ppid="], text=True
        ).strip())
        if owner <= 1:
            return
    else:
        return

    argv = ",".join(
        base64.b64encode(arg.encode()).decode()
        for arg in ("kimi-code", "--session", session_id)
    )
    encoded_cwd = base64.b64encode(cwd.encode()).decode()
    body = f"pid={owner}:time={int(time.time())}:argv={argv}:cwd={encoded_cwd}"
    mac = hashlib.sha256(f"{body}:{token}".encode()).hexdigest()
    terminal_name = subprocess.check_output(
        ["ps", "-p", str(owner), "-o", "tty="], text=True
    ).strip()
    if not re.fullmatch(r"ttys[0-9]+", terminal_name):
        return
    with open(f"/dev/{terminal_name}", "wb", buffering=0) as terminal:
        terminal.write(f"\x1b]7577;{body}:mac={mac}\x1b\\".encode())


if __name__ == "__main__":
    main()
