#!/usr/bin/env python3
"""Offline SRC approval and sheet-specific flat-action contracts; never calls Fusion.

The assistant interprets the document directly into the existing SRC format. This
module does not pretend to be a general natural-language policy extractor.
"""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from src_engine.validation import (VOTES, require, actions_for_sheet, rule_description,
                                   priority as validate_priority, sheet_references,
                                   decimal_condition)

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    def nonfinite(_):
        raise ValueError('Non-finite numbers are not valid SRC JSON')
    return json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)


def decode_json_bytes(raw):
    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    return raw.decode(encoding)


def read_json(path):
    return parse_json(decode_json_bytes(Path(path).read_bytes()))


def read_office(path):
    """Read bounded Office package without extraction, links, or macro execution."""
    if not hasattr(path, 'read'):
        path = Path(path)
        if any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file() or path.stat().st_size > 50_000_000:
            raise ValueError('Require regular Office file <= 50 MB without symlink ancestors')
    with ZipFile(path) as z:
        infos = z.infolist()
        if len(infos) > 1000 or sum(i.file_size for i in infos) > 100_000_000:
            raise ValueError('Office package exceeds inspection limits')
        if len({i.filename for i in infos}) != len(infos):
            raise ValueError('Duplicate Office member')
        data = {}
        for i in infos:
            p = PurePosixPath(i.filename)
            if (p.is_absolute() or '..' in p.parts or '\\' in i.filename
                    or i.flag_bits & 1 or i.file_size > 50_000_000
                    or i.file_size > max(1, i.compress_size) * 500):
                raise ValueError('Unsafe Office member')
            data[i.filename] = z.read(i)
        return data


def workbook(path):
    parts = read_office(path)
    ss = []
    if 'xl/sharedStrings.xml' in parts:
        ss = [''.join(e.itertext()) for e in ET.fromstring(parts['xl/sharedStrings.xml'])]
    rels = {e.get('Id'): e.get('Target') for e in
            ET.fromstring(parts['xl/_rels/workbook.xml.rels']) if e.get('TargetMode') != 'External'}
    sheets = {}
    for sheet in ET.fromstring(parts['xl/workbook.xml']).find('s:sheets', NS):
        target = rels[sheet.get(REL)]
        member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
        cells = {}
        for c in ET.fromstring(parts[member]).findall('.//s:sheetData/s:row/s:c', NS):
            value = c.find('s:v', NS)
            if c.get('t') == 'inlineStr':
                cells[c.get('r')] = ''.join(t.text or '' for t in c.findall('.//s:t', NS))
            elif value is not None and value.text is not None:
                cells[c.get('r')] = ss[int(value.text)] if c.get('t') == 's' else value.text
        sheets[sheet.get('name')] = {'state': sheet.get('state', 'visible'), 'cells': cells}
    return sheets


def metadata(path):
    """Compatibility view of the header-driven, source-backed template contract."""
    from src_engine.metadata import compile_contract
    return compile_contract(workbook(path), sha(path)).metadata()


def sheet_actions(meta, sheet):
    """Keep repeated display labels scoped to their declared worksheet."""
    return actions_for_sheet(meta, sheet)


def validate_rule_description(value):
    return rule_description(value)


def validate(draft, meta, product):
    """Compatibility entry point for shared native document validation."""
    from src_engine.validation import validate_native
    return validate_native(draft, meta, product)
