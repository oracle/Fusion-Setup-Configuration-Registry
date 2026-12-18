"""Worker-local media archive admission and bounded manifest reads.

Media assets remain on disk. Core budgets bound inspected manifest bytes and
directory entries; the Learning worker supplies the hard process deadline.
"""
import io
from pathlib import Path
import struct
import zipfile

import processing_limits as core


def _directory(stream, budget):
    """Check actual central records before ZipFile allocates its member list."""
    end = zipfile._EndRecData(stream)
    if not end:
        raise zipfile.BadZipFile('Missing ZIP directory')
    budget.limits.check('zip.maxEntries', end[zipfile._ECD_ENTRIES_TOTAL], budget.source)
    size = end[zipfile._ECD_SIZE]
    budget.limits.check('zip.maxCompressedBytes', size, budget.source)
    start = end[zipfile._ECD_LOCATION] - size
    if end[zipfile._ECD_SIGNATURE] == zipfile.stringEndArchive64:
        start -= zipfile.sizeEndCentDir64 + zipfile.sizeEndCentDir64Locator
    if start < 0:
        raise zipfile.BadZipFile('Invalid ZIP directory bounds')
    stop, position, count = start + size, start, 0
    while position < stop:
        budget.check_time()
        stream.seek(position)
        header = stream.read(46)
        if len(header) != 46 or header[:4] != b'PK\x01\x02':
            raise zipfile.BadZipFile('Invalid ZIP directory entry')
        name, extra, comment = struct.unpack_from('<HHH', header, 28)
        position += 46 + name + extra + comment
        count += 1
        budget.limits.check('zip.maxEntries', count, budget.source)
    if position != stop:
        raise zipfile.BadZipFile('Truncated ZIP directory')


class ManifestArchive(zipfile.ZipFile):
    def __init__(self, source):
        self.fp = None  # ZipFile.__del__ also runs when admission rejects input.
        limits = core.current_limits()
        # Use the existing configured XML-part and aggregate XML/ZIP budgets
        # for manifests, without imposing a file-size ceiling on opaque media.
        values = dict(limits.values)
        values['file.maxBytes'] = min(limits['file.maxBytes'], limits['xlsx.maxXmlPartBytes'])
        values['zip.maxTotalExpandedBytes'] = min(limits['zip.maxTotalExpandedBytes'], limits['xlsx.maxTotalXmlBytes'])
        self.budget = core.Budget(core.Limits(tuple(values.items())), 'Learning package manifests')
        self.cache = {}
        stream = Path(source).open('rb') if isinstance(source, Path) else io.BytesIO(source)
        try:
            _directory(stream, self.budget)
        finally:
            stream.close()
        super().__init__(source if isinstance(source, Path) else io.BytesIO(source))

    def read(self, name, pwd=None):
        if pwd:
            raise ValueError('SPL-PACKAGE-MANIFEST: encrypted manifests are unsupported')
        member = name if isinstance(name, zipfile.ZipInfo) else self.getinfo(name)
        if member.filename not in self.cache:
            data = io.BytesIO()
            for chunk in core.member_chunks(self, member, self.budget, member.filename):
                data.write(chunk)
            self.cache[member.filename] = data.getvalue()
        return self.cache[member.filename]
