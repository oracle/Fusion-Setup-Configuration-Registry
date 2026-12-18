"""Keep namespace aliases used in Excel markup-compatibility attribute values."""
import io
import re
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr

MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'


def serialize(root, source_xml):
    bindings = {}
    for _, (prefix, uri) in ET.iterparse(io.BytesIO(source_xml), events=('start-ns',)):
        if prefix in bindings and bindings[prefix] != uri:
            raise ValueError('Conflicting Excel namespace aliases cannot be rewritten safely.')
        bindings[prefix] = uri
    required = set()
    for node in root.iter():
        for key, value in node.attrib.items():
            if key.startswith('{'+MC+'}') or (node.tag == '{'+MC+'}Choice' and key == 'Requires'):
                required.update(part.split(':', 1)[0] for part in value.split())
    raw = ET.tostring(root, encoding='unicode')
    present = dict(re.findall(r'xmlns:([\w.-]+)="([^"]+)"', raw))
    additions = []
    for prefix in sorted(required):
        if prefix in present:
            if prefix in bindings and present[prefix] != bindings[prefix]:
                raise ValueError('Excel namespace alias changed meaning during rewrite: '+prefix)
            continue
        if prefix not in bindings:
            raise ValueError('Excel compatibility metadata references an undeclared namespace alias: '+prefix)
        additions.append(' xmlns:'+prefix+'='+quoteattr(bindings[prefix]))
    end = raw.index('>')
    return (raw[:end]+''.join(additions)+raw[end:]).encode('utf-8')
