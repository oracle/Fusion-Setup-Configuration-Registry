"""Apply the XLSX column-hiding capability absent from the authoring API."""
import argparse
import io
from fsm_task_adapter import read_input_bytes, _validate_new_outputs
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'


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
        if high < 24 or low > 26: continue
        cols.remove(column)
        boundaries = sorted({low, high + 1, max(low, 24), min(high + 1, 27)})
        for start, end in zip(boundaries, boundaries[1:]):
            part = ET.SubElement(cols, '{%s}col' % NS, dict(column.attrib, min=str(start), max=str(end - 1)))
            if 24 <= start <= 26:
                part.set('hidden', '1'); covered.update(range(start, end))
    for index in {24, 25, 26} - covered:
        ET.SubElement(cols, '{%s}col' % NS, min=str(index), max=str(index), hidden='1')
    cols[:] = sorted(cols, key=lambda c: int(c.get('min')))
    ET.register_namespace('', NS)
    return ET.tostring(tree, encoding='utf-8', xml_declaration=True)


def finalize(source, destination):
    _validate_new_outputs([destination], [source])
    with zipfile.ZipFile(io.BytesIO(read_input_bytes(source))) as original:
        infos=original.infolist()
        if len({item.filename for item in infos})!=len(infos) or sum(item.file_size for item in infos)>20_000_000:
            raise ValueError("Duplicate entries or expanded workbook limit exceeded.")
        for item in infos:
            if item.filename.startswith("/") or ".." in Path(item.filename.replace(chr(92), "/")).parts or chr(92) in item.filename:
                raise ValueError("Unsafe workbook archive member.")
            if any(part in item.filename.lower() for part in ("vbaproject", "externallink", "embeddings/", "connections.xml", "querytables/")):
                raise ValueError("Executable, embedded or externally linked content is unsupported.")
            if item.filename.endswith(".rels") and any(rel.get("TargetMode") == "External" for rel in ET.fromstring(original.read(item.filename))):
                raise ValueError("External workbook relationships are unsupported.")
        workbook = ET.fromstring(original.read('xl/workbook.xml'))
        sheets = workbook.findall('{%s}sheets/{%s}sheet' % (NS, NS))
        names = [s.get('name') for s in sheets]
        if names != ['Audit Selection Rules']:
            raise ValueError('Expected only the Audit Selection Rules input sheet.')
        rels = {r.get('Id'): r for r in ET.fromstring(original.read('xl/_rels/workbook.xml.rels'))}
        changed = {}
        for sheet in sheets:
            rel = rels[sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]
            target = rel.get('Target', '')
            member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            if rel.get('TargetMode') == 'External' or '..' in Path(member).parts or not member.startswith('xl/worksheets/') or member in changed:
                raise ValueError('Unsafe or ambiguous input worksheet path.')
            changed[member] = hidden_columns(original.read(member))
        # Exclusive creation prevents a race from replacing the user's output.
        with destination.open('xb') as target:
            with zipfile.ZipFile(target, 'w') as output:
                for info in original.infolist():
                    output.writestr(info, changed.get(info.filename, original.read(info.filename)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    finalize(args.source, args.destination)


if __name__ == '__main__':
    main()
