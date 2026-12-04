"""Apply the XLSX column-hiding capability absent from the authoring API."""
import argparse
import base64
from contextlib import ExitStack, contextmanager
import io
import json
import os
from pathlib import Path
import secrets
import sys
import zipfile
from xml.etree import ElementTree as ET

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
SAFE_IO = (all(hasattr(os, name) for name in ('O_DIRECTORY', 'O_NOFOLLOW'))
           and all(fn in os.supports_dir_fd for fn in (os.open, os.mkdir, os.link, os.unlink)))


def hidden_columns(raw):
    tree = ET.fromstring(raw)
    cols = tree.find('{%s}cols' % NS)
    if cols is None:
        cols = ET.Element('{%s}cols' % NS)
        before = tree.find('{%s}sheetData' % NS)
        tree.insert(list(tree).index(before), cols)
    covered = set()
    for column in list(cols):
        low, high = int(column.get('min')), int(column.get('max'))
        if high < 12 or low > 14: continue
        cols.remove(column)
        boundaries = sorted({low, high + 1, max(low, 12), min(high + 1, 15)})
        for start, end in zip(boundaries, boundaries[1:]):
            part = ET.SubElement(cols, '{%s}col' % NS, dict(column.attrib, min=str(start), max=str(end - 1)))
            if 12 <= start <= 14:
                part.set('hidden', '1'); covered.update(range(start, end))
    for index in {12, 13, 14} - covered:
        ET.SubElement(cols, '{%s}col' % NS, min=str(index), max=str(index), hidden='1')
    cols[:] = sorted(cols, key=lambda c: int(c.get('min')))
    ET.register_namespace('', NS)
    return ET.tostring(tree, encoding='utf-8', xml_declaration=True)


def finalized_content(source):
    with zipfile.ZipFile(source) as original:
        workbook = ET.fromstring(original.read('xl/workbook.xml'))
        sheets = workbook.findall('{%s}sheets/{%s}sheet' % (NS, NS))
        names = [s.get('name') for s in sheets]
        if names != ['Merchant Category Codes']:
            raise ValueError('Expected only the Merchant Category Codes input sheet.')
        rels = {r.get('Id'): r for r in ET.fromstring(original.read('xl/_rels/workbook.xml.rels'))}
        changed = {}
        for sheet in sheets:
            rel = rels[sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]
            target = rel.get('Target', '')
            member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            if rel.get('TargetMode') == 'External' or '..' in Path(member).parts or not member.startswith('xl/worksheets/') or member in changed:
                raise ValueError('Unsafe or ambiguous input worksheet path.')
            changed[member] = hidden_columns(original.read(member))
        result = io.BytesIO()
        with zipfile.ZipFile(result, 'w') as output:
            for info in original.infolist():
                output.writestr(info, changed.get(info.filename, original.read(info.filename)))
        return result.getvalue()


def destinations(destination, preview=None):
    paths = [Path(destination).absolute(), Path(str(destination) + '.inspect.ndjson').absolute()]
    if preview is not None:
        paths.append((Path(preview) / 'input.png').absolute())
    if len(set(paths)) != len(paths):
        raise ValueError('Workbook, inspection and preview destinations must be distinct')
    for path in paths:
        if '..' in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError('Workbook outputs must not traverse or follow linked paths')
        if path.exists():
            raise FileExistsError('Refusing to overwrite a workbook output')
    return paths


@contextmanager
def output_directory(path):
    if not SAFE_IO:
        raise OSError('Safe directory-relative workbook publication is unavailable')
    with ExitStack() as stack:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = os.open(path.anchor, flags)
        stack.callback(os.close, fd)
        for part in path.parts[1:]:
            try:
                os.mkdir(part, mode=0o700, dir_fd=fd)
            except FileExistsError:
                pass
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def publish(files):
    """Stage every file before exposing complete outputs without overwrite."""
    with ExitStack() as stack:
        directories = {p: stack.enter_context(output_directory(p)) for p in dict.fromkeys(path.parent for path in files)}
        staging = {}
        for directory in directories.values():
            name = '.lookup-workbook-' + secrets.token_hex(16)
            os.mkdir(name, 0o700, dir_fd=directory)
            stack.callback(os.rmdir, name, dir_fd=directory)
            stage = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            stack.callback(os.close, stage)
            staging[directory] = stage
        staged = []
        for index, (path, content) in enumerate(files.items()):
            directory = directories[path.parent]
            stage = staging[directory]
            name = str(index)
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=stage)
            stack.callback(os.unlink, name, dir_fd=stage)
            with os.fdopen(fd, 'wb') as stream:
                if stream.write(content) != len(content):
                    raise OSError('Incomplete workbook artifact write')
                stream.flush()
                os.fsync(stream.fileno())
            staged.append((stage, name, directory, path.name))
        # A multi-file commit can fail after a link succeeds. Leave completed
        # files in place because another writer can already own their names.
        for stage, name, directory, destination in staged:
            os.link(name, destination, src_dir_fd=stage, dst_dir_fd=directory, follow_symlinks=False)


def finalize(source, destination):
    path = destinations(destination)[0]
    publish({path: finalized_content(source)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--preview-dir', type=Path)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    try:
        paths = destinations(args.destination, args.preview_dir)
        if args.preflight:
            return
        if not args.publish:
            finalize(args.source, args.destination)
            return
        raw = sys.stdin.buffer.read(32 * 1024 * 1024 + 1)
        if len(raw) > 32 * 1024 * 1024:
            raise ValueError('Rendered workbook exceeds the supported size')
        payload = json.loads(raw)
        if set(payload) != {'workbook', 'inspection', 'preview'}:
            raise ValueError('Unsupported workbook publication envelope')
        content = finalized_content(io.BytesIO(base64.b64decode(payload['workbook'], validate=True)))
        files = {paths[0]: content}
        if payload['inspection'] is not None:
            files[paths[1]] = base64.b64decode(payload['inspection'], validate=True)
        if bool(args.preview_dir) != (payload['preview'] is not None):
            raise ValueError('Preview bytes and destination must be supplied together')
        if args.preview_dir:
            preview = base64.b64decode(payload['preview'], validate=True)
            if not preview.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError('Rendered preview must be a PNG')
            files[paths[2]] = preview
        publish(files)
    except (ValueError, OSError, zipfile.BadZipFile):
        raise SystemExit('Workbook publication failed; use new, unlinked output paths and check available disk space') from None


if __name__ == '__main__':
    main()
