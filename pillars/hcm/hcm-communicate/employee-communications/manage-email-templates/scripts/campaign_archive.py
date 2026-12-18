"""Bound offline Campaign inputs using the existing Core processing service."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
import importlib.util
from pathlib import Path
import sys

CORE_SCRIPTS = Path(__file__).resolve().parents[6] / "core/data-loader/scripts"
if str(CORE_SCRIPTS) in sys.path:
    sys.path.remove(str(CORE_SCRIPTS))
sys.path.insert(0, str(CORE_SCRIPTS))
_PROCESSING_PATH = CORE_SCRIPTS / "processing_limits.py"
try:
    _PROCESSING_SPEC = importlib.util.find_spec("processing_limits")
    if (_PROCESSING_SPEC is None or _PROCESSING_SPEC.origin is None
            or Path(_PROCESSING_SPEC.origin).resolve() != _PROCESSING_PATH
            or ("processing_limits" in sys.modules
                and Path(getattr(sys.modules["processing_limits"], "__file__", "")).resolve() != _PROCESSING_PATH)):
        raise ImportError("Processing helper must originate from Core Data Loader scripts.")
except (ValueError, TypeError, OSError, RuntimeError):
    raise ImportError('Processing helper must originate from Core Data Loader scripts.') from None

import processing_limits as processing


class ArchiveError(ValueError):
    """An offline Campaign input violates its supported contract."""


def diagnostic(error):
    """Keep untrusted diagnostics on one line, including terminal controls."""
    return json.dumps(str(error), ensure_ascii=True)[1:-1]


@contextmanager
def open_archive(path, *, allowed_members=None):
    try:
        with processing.scope():
            content = processing.read_source(path)
            with processing.GuardedZip(content, str(path)) as archive:
                names = archive.namelist()
                if len(names) != len(set(names)):
                    raise ArchiveError("Archive contains duplicate member names.")
                if allowed_members is not None and set(names) != set(allowed_members):
                    raise ArchiveError("Campaign archive must contain exactly its three task CSVs and ASM metadata.")
                yield archive
    except processing.Error as error:
        raise ArchiveError(str(error)) from error


def csv_table(content, source):
    """Parse CSV under Core record, field, byte and execution limits."""
    try:
        rows = iter(processing.csv_rows(content, source))
        try:
            fields = next(rows)
            if not fields or any(not field for field in fields) or len(fields) != len(set(fields)):
                raise ArchiveError("CSV requires unique nonblank column names.")
            records = []
            for row in rows:
                if not row:
                    continue
                if len(row) != len(fields):
                    raise ArchiveError("CSV row does not match its header.")
                records.append(dict(zip(fields, row)))
            return fields, records
        finally:
            rows.close()
    except StopIteration as error:
        raise ArchiveError("CSV has no header.") from error
    except processing.Error as error:
        raise ArchiveError(str(error)) from error


def read_csv_file(path):
    try:
        return csv_table(processing.read_source(path), str(path))
    except processing.Error as error:
        raise ArchiveError(str(error)) from error


@contextmanager
def output_destination(path):
    """Pin an offline destination before processing; never replace a file.

    POSIX directory handles prevent ancestor swaps from redirecting creation.
    Platforms without openat/no-follow support retain exclusive creation, but
    require destination ancestors to remain controlled by the invoking user.
    """
    path = Path(path)
    target = path.parent.resolve() / path.name
    guarded = (os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd
               and hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW"))
    if not guarded:
        def fallback(*, binary=False, create_parents=False):
            if target.parent.resolve() != target.parent:
                raise ArchiveError("Output parent changed after validation.")
            if create_parents:
                target.parent.mkdir(parents=True, exist_ok=True)
            return target.open("xb" if binary else "x", **({} if binary else {"encoding": "utf-8"}))
        yield fallback
        return

    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(target.anchor, flags)
    missing = ()
    try:
        parts = target.parent.parts[1:]
        for index, part in enumerate(parts):
            try:
                child = os.open(part, flags, dir_fd=descriptor)
            except FileNotFoundError:
                missing = parts[index:]
                break
            os.close(descriptor)
            descriptor = child

        def exclusive(*, binary=False, create_parents=False):
            parent = os.dup(descriptor)
            try:
                for part in missing:
                    if create_parents:
                        try:
                            os.mkdir(part, dir_fd=parent)
                        except FileExistsError:
                            pass
                    child = os.open(part, flags, dir_fd=parent)
                    os.close(parent)
                    parent = child
                file_descriptor = os.open(
                    target.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=parent,
                )
            finally:
                os.close(parent)
            return os.fdopen(file_descriptor, "wb" if binary else "w",
                             **({} if binary else {"encoding": "utf-8"}))
        yield exclusive
    finally:
        os.close(descriptor)
