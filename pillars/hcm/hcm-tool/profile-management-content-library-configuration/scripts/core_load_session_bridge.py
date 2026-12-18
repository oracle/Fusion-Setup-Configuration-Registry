"""Relay a host's live Core session; retain only its terminal receipt in memory.

The host evaluates task rules and sends Core's preview/approval commands. This
bridge never creates approvals, reads saved envelopes or records event payloads.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time
from typing import Sequence


def run_core_session(command: Sequence[str], cwd: Path, timeout: int,
                     *, input_stream=None, output_stream=None) -> subprocess.CompletedProcess[str]:
    incoming = input_stream if input_stream is not None else sys.stdin
    outgoing = output_stream if output_stream is not None else sys.stdout
    # Core owns its approval inactivity deadline; this watchdog bounds stalled I/O.
    # Never spool input/output to a file or start a detached process.
    deadline = time.monotonic() + max(timeout, 1800)
    process = subprocess.Popen(list(command), cwd=cwd, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=None, bufsize=0)
    terminal = None
    buffered = b""
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ, "core")
            selector.register(incoming, selectors.EVENT_READ, "host")
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, max(timeout, 1800))
                events = selector.select(min(1, remaining))
                for key, _mask in events:
                    chunk = os.read(key.fd, 65536)
                    if chunk:
                        deadline = time.monotonic() + max(timeout, 1800)
                    if key.data == "host":
                        if not chunk:
                            selector.unregister(incoming)
                            process.stdin.close()  # Core cancels pending work on EOF.
                        elif not process.stdin.closed:
                            process.stdin.write(chunk)
                            process.stdin.flush()
                        continue
                    if not chunk:
                        if buffered:
                            raise ValueError("Core returned a truncated session event")
                        code = process.wait(timeout=10)
                        if terminal is None:
                            return subprocess.CompletedProcess(command, code or 1, "", "Core session ended without a terminal receipt")
                        markdown = terminal.get("markdown") or terminal.get("message") or terminal.get("error") or "Core session did not accept a load"
                        return subprocess.CompletedProcess(command, code, str(markdown), "")
                    buffered += chunk
                    while b"\n" in buffered:
                        line, buffered = buffered.split(b"\n", 1)
                        event = json.loads(line.decode("utf-8"))
                        if not isinstance(event, dict):
                            raise ValueError("Core returned a non-object session event")
                        outgoing.write(line.decode("utf-8") + "\n")
                        outgoing.flush()
                        if event.get("state") in {"success", "failure", "cancelled", "expired"}:
                            terminal = event
                        # No automatic 'rules', 'preview' or 'approve' commands.
    finally:
        if process.stdin and not process.stdin.closed:
            process.stdin.close()
        if process.poll() is None:
            # EOF first gives Core a chance to stop at its next write boundary.
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=5)
        if process.stdout:
            process.stdout.close()
