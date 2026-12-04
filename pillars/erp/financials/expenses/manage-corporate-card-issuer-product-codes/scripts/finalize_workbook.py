"""Hide only the two same-sheet validation helper columns absent from the authoring API."""
import argparse
import base64
import io
import json
import os
import sys
import zipfile
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E

from issuer_artifact_publication import SUPPORTED as SAFE_IO, publish_files
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'

def finalized_content(source):
 with ZipFile(source) as z:
  book=E.fromstring(z.read('xl/workbook.xml'))
  if [s.get('name') for s in book.findall('{'+NS+'}sheets/{'+NS+'}sheet')]!=['Product Codes']:raise ValueError('Expected the single Product Codes input sheet.')
  changes={}
  for name in z.namelist():
   if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
    tree=E.fromstring(z.read(name));cols=tree.find('{'+NS+'}cols')
    if cols is None:
     cols=E.Element('{'+NS+'}cols');tree.insert(list(tree).index(tree.find('{'+NS+'}sheetData')),cols)
    rewritten=[];covered=set()
    for col in cols:
     lo,hi=int(col.get('min')),int(col.get('max'));bounds=sorted({lo,hi+1,*[v for v in [24,26] if lo<v<hi+1]})
     for start,end in zip(bounds,bounds[1:]):
      attrs=dict(col.attrib,min=str(start),max=str(end-1))
      if 24<=start<=25:attrs['hidden']='1';covered.update(range(start,end))
      rewritten.append(E.Element('{'+NS+'}col',attrs))
    for c in {24,25}-covered:rewritten.append(E.Element('{'+NS+'}col',min=str(c),max=str(c),hidden='1'))
    cols[:]=sorted(rewritten,key=lambda c:int(c.get('min')));changes[name]=E.tostring(tree,encoding='utf-8',xml_declaration=True)
  result=io.BytesIO()
  with ZipFile(result,'w') as out:
   for info in z.infolist():out.writestr(info,changes.get(info.filename,z.read(info.filename)))
  return result.getvalue()


def destinations(destination, preview=None):
    paths = [Path(destination).absolute(), Path(str(destination) + '.inspect.ndjson').absolute()]
    if preview is not None:
        paths.append((Path(preview) / 'Product-Codes.png').absolute())
    if len(set(paths)) != len(paths):
        raise ValueError('Workbook, inspection and preview destinations must be distinct')
    for path in paths:
        if '..' in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError('Workbook outputs must not traverse or follow linked paths')
        if path.exists():
            raise FileExistsError('Refusing to overwrite a workbook output')
    return paths


def publish(files):
    publish_files(files, verify_parent=False)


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
