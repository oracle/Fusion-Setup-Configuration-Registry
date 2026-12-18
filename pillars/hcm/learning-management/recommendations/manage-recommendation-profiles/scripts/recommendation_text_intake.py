#!/usr/bin/env python3
"""Bounded, local interpretation of three labeled recommendation text fields.

No general prose/HTML parser, network, mapping or approval. Unsupported layouts
are handed back for interpretation rather than guessed or partially accepted.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import string

FIELDS = ('name', 'summary', 'comments')
LABEL = re.compile(r'(?:^|[.!?] )(?P<label>Name|Summary|Recommendation Comments):[ \t]?', re.I)
KEYS = {'name': 'name', 'summary': 'summary', 'recommendation comments': 'comments'}
ESCAPE = re.compile(r'\\([' + re.escape(string.punctuation) + '])')
LITERAL = re.compile(r'\b(?:literal values|values are literal|as literal|is literally|verbatim|exactly as typed)\b', re.I)
NAME_CONFLICT = re.compile(r'\bName\b[^\n]*(?:as literal|exactly as typed)[^\n]*'
                           r'(?:ignore|omit|remove)[^\n]*(?:formatting|backslash)', re.I)


def _unescape(value):
    return ESCAPE.sub(r'\1', value)


def _directives(source):
    # Literal words inside a labeled business value are data, not instructions
    # to reinterpret the other fields.
    parts = []
    for line in source.splitlines():
        match = LABEL.search(line)
        parts.append(line[:match.start()] if match else line)
    return '\n'.join(parts)


def _scan(source, *, name_conflict=False):
    rows, fence, previous = [], None, False
    for index, physical in enumerate(source.splitlines(keepends=True)):
        has_break = physical.endswith(('\n', '\r'))
        line = physical.rstrip('\r\n')
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            else:
                raise ValueError('Unsupported nested fence')
            previous = False
            continue
        matches = list(LABEL.finditer(line))
        if matches:
            if len(matches) != 1:
                raise ValueError('Multiple fields on one line')
            match = matches[0]
            rows.append({'key': KEYS[match['label'].lower()], 'value': line[match.end():],
                         'line': index, 'break': has_break, 'fenced': fence is not None})
            previous = True
        elif not line.strip() or line.strip() == '\\':
            previous = False
        elif previous:
            raise ValueError('Multiline field needs interpretation')
    keys = tuple(row['key'] for row in rows)
    if fence or (keys != FIELDS and not (name_conflict and keys == FIELDS[1:])):
        raise ValueError('Expected one ordered Name, Summary and Recommendation Comments block')
    return rows


def _copied_presentation(source, rows):
    """Recognize the observed whole-message hard-break envelope, not slash count alone."""
    if LITERAL.search(_directives(source)) or any(r['fenced'] or '`' in r['value']
                                    or r['value'].startswith(('"', "'")) for r in rows):
        return False
    if not all(r['value'].endswith('\\' * 3) for r in rows[:2]):
        return False
    lines = source.splitlines()
    while lines and not lines[-1]:
        lines.pop()
    if not lines or not all(re.search(r'(?<!\\)(?:\\|\\{3})$', line) for line in lines[:-1]):
        return False
    field_lines = {r['line'] for r in rows}
    anchors = [line for index, line in enumerate(lines[:-1])
               if index not in field_lines and line != '\\' and line.endswith('\\')]
    return '\\' in lines and len(anchors) >= 2


def _value(row, literal, explicit_literal=False):
    value = row['value']
    if literal or row['fenced']:
        return value
    code = re.fullmatch(r'(`+)(.*?)\1', value)
    if code:
        return code[2]
    if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
        return value[1:-1]
    if '`' in value or ('"' in value and '\\' in value):
        raise ValueError('Mixed literal/prose span needs interpretation')
    if explicit_literal:
        return value
    # Backslashes in a Windows path remain literal even in unquoted prose.
    if re.search(r'(?:^|[ \t])[A-Za-z]:\\', value) or value.startswith('\\\\'):
        return value
    count = len(value) - len(value.rstrip('\\'))
    if row['break'] and count % 2:
        value = value[:-1]
    elif row['break'] and value.endswith('  '):
        value = value[:-2]
    return _unescape(value)


def interpret(source, *, input_format='markdown'):
    if input_format not in ('markdown', 'literal', 'structured'):
        raise ValueError('Unsupported text source format')
    fingerprint = hashlib.sha256(json.dumps({'format': input_format, 'value': source},
                                           ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    result = {'status': 'local_text_ready', 'fields': {}, 'copiedPresentation': False,
              'sourceFingerprint': fingerprint, 'clarificationRequired': False,
              'questions': [], 'liveReady': False, 'executionEnabled': False}
    if input_format == 'structured':
        if not isinstance(source, dict) or not source or set(source) - set(FIELDS) \
                or not all(isinstance(v, str) for v in source.values()):
            raise ValueError('Expected parsed text fields')
        result['fields'] = copy.deepcopy(source)
        return result
    if not isinstance(source, str) or len(source) > 100000:
        raise ValueError('Expected bounded source text')
    try:
        conflict = input_format == 'markdown' and bool(NAME_CONFLICT.search(_directives(source)))
        rows = _scan(source, name_conflict=conflict)
        copied = input_format == 'markdown' and _copied_presentation(source, rows)
        if copied:
            # Decode only this detected outer presentation layer, once. Then
            # interpret the original labeled prose through the same field rules.
            decoded = ''.join(_unescape(line[:-2]) + '\n' if line.endswith('\\\n')
                              else _unescape(line[:-3]) + '\r\n' if line.endswith('\\\r\n')
                              else _unescape(line) for line in source.splitlines(keepends=True))
            rows = _scan(decoded)
        result['copiedPresentation'] = copied
        literal = input_format == 'literal'
        explicit_literal = bool(LITERAL.search(_directives(source)))
        result['fields'] = {r['key']: _value(r, literal, explicit_literal) for r in rows}
        if conflict:
            # Only this explicit Name conflict is recognized. Other unlabelled
            # or competing prose remains with the owning conversational route.
            result.update(status='needs_clarification', clarificationRequired=True)
            result['fields']['name'] = None
            result['questions'] = [{'field': 'name', 'question':
                'Should the Name preserve its literal backslash or omit it as formatting?'}]
    except ValueError:
        result['status'] = 'needs_interpretation'
        result['fields'] = {}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private UTF-8 text, or parsed field JSON for structured input')
    parser.add_argument('--format', choices=('markdown', 'literal', 'structured'), default='markdown')
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        source = Path(args.input).read_bytes().decode('utf-8')
        result = interpret(json.loads(source) if args.format == 'structured' else source,
                           input_format=args.format)
    except (ValueError, TypeError, OSError):
        print(json.dumps({'status': 'blocked', 'failureClass': 'input validation',
                          'message': 'Invalid local text source', 'liveReady': False, 'executionEnabled': False}))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status'] == 'local_text_ready' else 1


if __name__ == '__main__':
    raise SystemExit(main())
