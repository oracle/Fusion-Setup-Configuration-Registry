"""ABO CLI boundaries: immutable in-memory profiles and visible login prompts."""

from contextlib import contextmanager
import io
import os
from pathlib import Path
import sys
from threading import Thread
from typing import Mapping


class InteractiveConsole(io.StringIO):
    """Capture CLI results while keeping interactive prompts on stderr."""

    def write(self, text: str) -> int:
        sys.stderr.write(text)
        sys.stderr.flush()
        return super().write(text)


@contextmanager
def profile_pipe(properties: Mapping[str, str]):
    """Supply one public CLI profile read without persisting or rereading it.

    The mapping is the snapshot already used for validation. Only the read end
    may be inherited by a child; stdin remains available for interactive login.
    A producer thread avoids pipe-capacity deadlocks for larger profiles.
    """
    lines = []
    for key, value in dict(properties).items():
        if (not isinstance(key, str) or not isinstance(value, str)
                or not key or key.startswith("#") or "=" in key
                or key != key.strip() or value != value.strip()):
            raise ValueError("Invalid profile snapshot")
        line = f"{key}={value}"
        if line.splitlines() != [line]:
            raise ValueError("Invalid profile snapshot")
        lines.append(line)
    payload = ("\n".join(lines) + "\n").encode("utf-8")
    if not Path("/dev/fd").is_dir():
        raise ValueError("This workflow requires POSIX descriptor paths")
    reader, writer = os.pipe()
    errors = []

    def supply():
        try:
            with os.fdopen(writer, "wb") as stream:
                stream.write(payload)
        except BrokenPipeError:
            pass  # A rejected command may exit without consuming its profile.
        except OSError as exc:
            errors.append(exc)

    producer = Thread(target=supply, name="abo-profile")
    try:
        producer.start()
    except BaseException:
        os.close(reader)
        os.close(writer)
        raise
    try:
        yield f"/dev/fd/{reader}", reader
    finally:
        os.close(reader)
        producer.join()
    if errors:
        raise ValueError("Unable to supply the validated profile") from errors[0]
