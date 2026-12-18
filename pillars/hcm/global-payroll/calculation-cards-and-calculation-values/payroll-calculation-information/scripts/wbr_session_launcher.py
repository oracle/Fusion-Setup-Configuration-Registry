#!/usr/bin/env python3
"""Launch the WBR adapter with the repository core session first on imports."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
SCRIPT_DIRECTORY = Path(__file__).resolve().parent
ADAPTER = (SCRIPT_DIRECTORY / "wbr_native_session.py").resolve(strict=True)
CORE_SCRIPTS = (REPOSITORY_ROOT / "core/data-loader/scripts").resolve(strict=True)
_PATH_OPTIONS = frozenset({
    "--task-context", "--properties", "--config", "--run-config", "--token-cache",
})
_CHILD_CODE = (
    "import runpy,sys; adapter=sys.argv[1]; "
    "sys.argv=sys.argv[1:]; runpy.run_path(adapter,run_name='__main__')"
)


def _validate_containment():
    """Fail closed unless both fixed executable locations remain in this checkout."""
    try:
        ADAPTER.relative_to(REPOSITORY_ROOT / "pillars")
        CORE_SCRIPTS.relative_to(REPOSITORY_ROOT / "core")
    except ValueError as error:
        raise RuntimeError("WBR_LAUNCH_PATH_OUTSIDE_REPOSITORY") from error
    if ADAPTER.parent != SCRIPT_DIRECTORY or not ADAPTER.is_file():
        raise RuntimeError("WBR_ADAPTER_UNAVAILABLE")
    session_path = CORE_SCRIPTS / "load_session.py"
    if not session_path.is_file():
        raise RuntimeError("CORE_SESSION_UNAVAILABLE")
    if session_path.resolve(strict=True) != session_path:
        raise RuntimeError("CORE_SESSION_INTERFACE_UNTRUSTED")


def _absolute_path_arguments(arguments):
    """Keep caller-relative file options intact when the child changes cwd."""
    result = []
    pending_path = False
    for argument in arguments:
        option, separator, value = argument.partition("=")
        if pending_path:
            if argument.startswith("--") or not argument:
                raise ValueError("WBR_PATH_ARGUMENT_REQUIRED")
            result.append(str(Path(argument).expanduser().absolute()))
            pending_path = False
        elif option in _PATH_OPTIONS:
            if separator:
                if not value:
                    raise ValueError("WBR_PATH_ARGUMENT_REQUIRED")
                result.append(option + "=" + str(Path(value).expanduser().absolute()))
            else:
                result.append(argument)
                pending_path = True
        else:
            result.append(argument)
    if pending_path:
        raise ValueError("WBR_PATH_ARGUMENT_REQUIRED")
    # Do not resolve symlinks here: core must still see the lexical cache path
    # when enforcing its own containment and private-storage rules.
    return result


def main(argv=None):
    _validate_containment()
    adapter_args = _absolute_path_arguments(sys.argv[1:] if argv is None else argv)
    result = subprocess.run(
        [sys.executable, "-B", "-c", _CHILD_CODE, str(ADAPTER), *adapter_args],
        cwd=CORE_SCRIPTS,
        check=False,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
