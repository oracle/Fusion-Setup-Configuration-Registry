"""Bounded FSM archive snapshots and metadata parsing (local processing only).

Uses Data Loader env.properties byte/entry/time budgets. FSM additionally rejects
compression ratios over 200, metadata over 1 MiB, depth over 64, and over 10,000
XML elements. DTD/entity declarations are forbidden, including UTF-16 input.
"""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import xml.etree.ElementTree as ET

import sys
import hashlib
import json

for _parent in Path(__file__).resolve().parents:
    if (_parent / "core/data-loader/scripts").is_dir():
        sys.path.insert(0, str(_parent / "core/data-loader/scripts"))
        break
import processing_limits as processing

MAX_COMPRESSION_RATIO = 200
MAX_METADATA_BYTES = 1024 * 1024
MAX_XML_DEPTH = 64
MAX_XML_ELEMENTS = 10_000


def snapshot(path: Path) -> bytes:
    try:
        return processing.read_source(path)
    except processing.Error as exc:
        raise ValueError(str(exc)) from exc


@contextmanager
def open_archive(content: bytes):
    try:
        with processing.GuardedZip(content, "FSM ZIP") as archive:
            for member in archive.infolist():
                if member.file_size > MAX_COMPRESSION_RATIO * max(1, member.compress_size):
                    raise ValueError("FSM ZIP member exceeds compression ratio limit.")
            yield archive
    except processing.Error as exc:
        raise ValueError(str(exc)) from exc


class _MetadataTree(ET.TreeBuilder):
    def __init__(self):
        super().__init__()
        self.depth = self.elements = 0

    def doctype(self, name, pubid, system):
        raise ValueError("FSM metadata DTD/entity declarations are forbidden.")

    def start(self, tag, attrs):
        self.depth += 1
        self.elements += 1
        if self.depth > MAX_XML_DEPTH or self.elements > MAX_XML_ELEMENTS:
            raise ValueError("FSM metadata XML depth/element limit exceeded.")
        return super().start(tag, attrs)

    def end(self, tag):
        self.depth -= 1
        return super().end(tag)


def metadata_root(archive, member):
    info = member if hasattr(member, "file_size") else archive.getinfo(member)
    if info.file_size > MAX_METADATA_BYTES:
        raise ValueError("FSM metadata exceeds byte limit.")
    data = archive.read(info)
    if len(data) > MAX_METADATA_BYTES:
        raise ValueError("FSM metadata exceeds byte limit.")
    try:
        return ET.fromstring(data, parser=ET.XMLParser(target=_MetadataTree()))
    except ET.ParseError as exc:
        raise ValueError("FSM metadata is not valid XML.") from exc
