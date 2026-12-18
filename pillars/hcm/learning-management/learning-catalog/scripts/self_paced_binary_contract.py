"""Single uploaded-file SPL create through the registered three-section DAT.

Only local source preparation and request-bound validation live here. Fusion
reads, Data Loader writes and ESS submissions stay with their declared owners.
"""
import base64
import binascii
from copy import deepcopy
import csv
import hashlib
from pathlib import Path
import re
import stat
import sys
import tempfile
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
from xml.parsers import expat
import zipfile

from catalog_access import validate_envelope
from self_paced_content_contract import validate_url_format
from community_create_resolver import attributes, resource, resolve_lookup, VERSION
import self_paced_registration as registration
import self_paced_create_linkage as create_linkage
import self_paced_deferred_upload as deferred

ROOT = 'learningSelfPacedItems'
PROVIDER = 'learning-catalog.manage-self-paced-learning'
SOURCE = 'self_paced_binary_contract.collect_observation'
from self_paced_workflow import capability
FORMATS = {
    'PDF': ('.pdf', 'application/pdf', 'ORA_PDF', 'ORA_DOCUMENT', 'ORA_OTH_CONT_TYPE'),
    'MP4': ('.mp4', 'video/mp4', 'ORA_VIDEO', 'ORA_VIDEO', 'ORA_VIDEO_CONTENT_TYPE'),
    'PPTX': ('.pptx', 'application/vnd.openxmlformats-officedocument.presentationml.presentation', 'ORA_PPT', 'ORA_PRESENTATION', 'ORA_OTH_CONT_TYPE'),
    'PPSX': ('.ppsx', 'application/vnd.openxmlformats-officedocument.presentationml.slideshow', 'ORA_PPT', 'ORA_PRESENTATION', 'ORA_OTH_CONT_TYPE'),
    'SCORM 1.2': ('.zip', 'application/zip', 'ORA_SCORM_12', 'ORA_ONLINE_COURSE', 'ORA_OTH_CONT_TYPE'),
    'SCORM 2004': ('.zip', 'application/zip', 'ORA_SCORM_2004', 'ORA_ONLINE_COURSE', 'ORA_OTH_CONT_TYPE'),
    'HACP': ('.zip', 'application/zip', 'ORA_HACP', 'ORA_ONLINE_COURSE', 'ORA_OTH_CONT_TYPE'),
    'CMI5': ('.zip', 'application/zip', 'ORA_CMI5', 'ORA_ONLINE_COURSE', 'ORA_OTH_CONT_TYPE'),
}
CONTENT_OPTIONS = ('displayMode', 'autoLaunchOnPageOpen', 'storageProviderNumber', 'deliveryProviderNumber')
BINARY_FIELDS = ('DatatypeCode', 'FileName', 'UploadedFileContentType', 'CategoryName',
                 'UploadedFileLength', 'FileContents')


def _processing():
    from community_create_resolver import REPO
    common = REPO / 'pillars/hcm/learning-management/learning-management-common/scripts'
    if str(common) not in sys.path:
        sys.path.insert(0, str(common))
    import learning_processing
    return learning_processing


def _bounded_xml(data):
    """Reject entities and excessive XML structure before constructing a tree."""
    processing = _processing()
    limits = processing.current_limits()
    limits.check('xlsx.maxXmlPartBytes', len(data), 'Learning package manifest')
    budget = processing.Budget(limits, 'Learning package manifest')
    parser = expat.ParserCreate()
    root, nodes = {}, 0
    def reject(*args):
        raise ValueError('SPL-PACKAGE-MANIFEST: DTD/entity declarations are unsupported')
    def start(name, attributes):
        nonlocal nodes
        nodes += 1
        budget.check_time()
        limits.check('xlsx.maxPopulatedCellsPerWorkbook', nodes, budget.source)
        if nodes == 1:
            root.update(attributes)
    parser.StartDoctypeDeclHandler = parser.EntityDeclHandler = parser.ExternalEntityRefHandler = reject
    parser.StartElementHandler = start
    parser.Parse(data, True)
    return root


def zip_content_names(archive):
    """Validate paths without extracting; ignore desktop metadata for discovery."""
    entries = archive.infolist()
    names = [entry.filename for entry in entries]
    if (len(names) != len(set(names)) or
            any(name.startswith('/') or re.match(r'^[A-Za-z]:', name) or '\\' in name
                or any(part in ('', '.', '..') for part in name.rstrip('/').split('/'))
                or stat.S_ISLNK(entry.external_attr >> 16)
                for name, entry in zip(names, entries))):
        raise ValueError('SPL-PACKAGE-PATH: unsafe or duplicate ZIP package members')
    return [entry.filename for entry in entries if not entry.is_dir()
            and not any(part.startswith('._') or part == '.DS_Store' or part.casefold() == '__macosx'
                        for part in entry.filename.split('/'))]


def scorm_manifest_name(names):
    """Use actual archive paths; never guess when multiple manifests exist."""
    matches = [name for name in names if name.rsplit('/', 1)[-1].casefold() == 'imsmanifest.xml']
    if len(matches) > 1:
        raise ValueError('SPL-PACKAGE-AMBIGUOUS: multiple SCORM manifests found; '
                         'provide one unambiguous learning package before upload')
    return matches[0] if matches else None


def cmi5_manifest_name(names):
    matches = [name for name in names if name.rsplit('/', 1)[-1].casefold() == 'cmi5.xml']
    if len(matches) > 1 or matches and (
            scorm_manifest_name(names) is not None or any(name.lower().endswith('.au') for name in names)):
        raise ValueError('SPL-PACKAGE-AMBIGUOUS: multiple cmi5 manifests or competing learning package formats')
    return matches[0] if matches else None


def check_cmi5_launches(archive, names, manifest_name):
    """Bounded structure/launch checks, not XSD or xAPI runtime certification."""
    data = archive.read(manifest_name)
    try:
        _bounded_xml(data)
        structure = ElementTree.fromstring(data)
    except (expat.ExpatError, ElementTree.ParseError) as error:
        raise ValueError('SPL-PACKAGE-MANIFEST: invalid cmi5 XML') from error
    ns = '{https://w3id.org/xapi/profiles/cmi5/v1/CourseStructure.xsd}'
    if structure.tag != ns + 'courseStructure' or len(structure.findall(ns + 'course')) != 1:
        raise ValueError('SPL-PACKAGE-MANIFEST: cmi5 courseStructure and exactly one course required')
    nodes, units, identifiers = list(structure), [], set()
    while nodes:
        node = nodes.pop()
        if node.tag not in (ns + 'course', ns + 'block', ns + 'au'):
            continue  # Vendor extensions do not define course units.
        identifier = node.get('id', '').strip()
        if not identifier or identifier in identifiers:
            raise ValueError('SPL-PACKAGE-MANIFEST: missing or duplicate cmi5 course/block/AU identifier')
        identifiers.add(identifier)
        if node.tag == ns + 'block':
            nodes.extend(node)
        if node.tag != ns + 'au':
            continue
        units.append(node)
        urls = node.findall(ns + 'url')
        launch = (urls[0].text or '').strip() if len(urls) == 1 else ''
        if not launch or any(char.isspace() or ord(char) < 32 for char in launch) or '\\' in launch:
            raise ValueError('SPL-PACKAGE-MANIFEST: cmi5 AU requires one valid launch URL')
        try:
            url = urlsplit(launch)
            if url.scheme or url.netloc:
                validate_url_format(launch)
                continue
        except ValueError as error:
            raise ValueError('SPL-PACKAGE-MANIFEST: invalid cmi5 HTTP(S) launch URL') from error
        path = unquote(url.path)
        if (not path or path.startswith('/') or '\\' in path or re.match(r'^[A-Za-z]:', path)
                or any(part in ('', '..') for part in path.split('/'))
                or any(ord(char) < 32 for char in path) or re.search(r'%(?![0-9A-Fa-f]{2})', url.path)):
            raise ValueError('SPL-PACKAGE-PATH: unsafe cmi5 local launch reference')
        if str(Path(manifest_name).parent / path) not in names:
            raise ValueError('SPL-PACKAGE-MANIFEST: cmi5 local launch resource missing')
    if not units:
        raise ValueError('SPL-PACKAGE-MANIFEST: at least one cmi5 AU required')


def aicc_course_files(names):
    """Resolve one course set at its actual folder; never rewrite the archive."""
    units = [name for name in names if name.lower().endswith('.au')]
    if len(units) > 1:
        raise ValueError('SPL-PACKAGE-AMBIGUOUS: multiple AICC courses found')
    if not units:
        raise ValueError('SPL-PACKAGE-FORMAT: no supported AICC course found')
    base = units[0][:-3]
    files = {}
    for suffix in ('au', 'crs', 'cst', 'des'):
        matches = [name for name in names if name.casefold() == (base + '.' + suffix).casefold()]
        if len(matches) > 1:
            raise ValueError('SPL-PACKAGE-AMBIGUOUS: ambiguous AICC course file names')
        if not matches:
            raise ValueError('SPL-PACKAGE-FORMAT: AICC course package parts missing')
        files[suffix] = matches[0]
    return files


def check_aicc_launches(archive, names):
    files = aicc_course_files(names)
    processing = _processing()
    try:
        for name in files.values():
            archive.read(name)
        data = archive.read(files['au'])
        table = list(processing.core.csv_rows_local(
            (data[i:i + processing.CHUNK] for i in range(0, len(data), processing.CHUNK)),
            processing.current_limits(), files['au']))
    except (UnicodeDecodeError, csv.Error) as error:
        raise ValueError('SPL-PACKAGE-MANIFEST: invalid AICC AU CSV') from error
    except processing.Error as error:
        if error.response:
            raise  # Keep configured resource/deadline failures classified.
        raise ValueError('SPL-PACKAGE-MANIFEST: invalid AICC AU CSV') from error
    headers = [value.strip().casefold() for value in table[0]] if table else []
    required = {'system_id', 'command_line', 'file_name', 'core_vendor'}
    rows = [row for row in table[1:] if row]  # Empty physical lines are harmless.
    if (not required <= set(headers) or len(headers) != len(set(headers))
            or any(not header for header in headers) or not rows
            or any(len(row) != len(headers) for row in rows)):
        raise ValueError('SPL-PACKAGE-MANIFEST: AICC AU requires a CSV header and consistent records '
                         'with System_ID, Command_Line, File_Name and Core_Vendor fields')
    ids = set()
    folder = str(Path(files['au']).parent)
    for row in rows:
        record = dict(zip(headers, row))
        identifier = record['system_id'].strip().casefold()
        if not identifier or identifier in ids:
            raise ValueError('SPL-PACKAGE-MANIFEST: missing or duplicate AICC AU identifier')
        ids.add(identifier)
        launch = record['file_name'].strip()
        if not launch or any(char.isspace() or ord(char) < 32 for char in launch) or '\\' in launch:
            raise ValueError('SPL-PACKAGE-MANIFEST: invalid AICC launch reference')
        try:
            url = urlsplit(launch)
            if url.scheme or url.netloc:
                # A hosted course need not include the remote lesson in the ZIP.
                # Validate syntax only: no content fetch, login or URL rewriting.
                validate_url_format(launch)
                continue
        except ValueError as error:
            raise ValueError('SPL-PACKAGE-MANIFEST: invalid AICC HTTP(S) launch URL') from error
        path = unquote(url.path)
        if (not path or path.startswith('/') or '\\' in path
                or re.match(r'^[A-Za-z]:', path) or '..' in path.split('/')):
            raise ValueError('SPL-PACKAGE-PATH: unsafe AICC local launch reference')
        if str(Path(folder) / path) not in names:
            raise ValueError('SPL-PACKAGE-MANIFEST: AICC local launch resource missing')


def scorm_manifest_format(data):
    """Check edition and the inspected Fusion parser's literal detection hint.

    This is an upload compatibility check, not full SCORM/XSD validation.
    Never rewrite the customer's manifest or fetch its schema locations.
    """
    attributes = _bounded_xml(data)
    manifest = ElementTree.fromstring(data)
    if manifest.tag.rsplit('}', 1)[-1] != 'manifest':
        raise ValueError('SPL-PACKAGE-MANIFEST: SCORM manifest root element required')
    versions = {e.text.strip() for e in manifest.iter()
                if e.tag.rsplit('}', 1)[-1].lower() == 'schemaversion' and e.text and e.text.strip()}
    if len(versions) != 1:
        raise ValueError('SPL-BINARY: one unambiguous SCORM schema version required')
    version = versions.pop()
    if version == '1.2':
        kind = 'SCORM 1.2'
    elif re.fullmatch(r'2004(?:\s+(?:[234](?:nd|rd|th)\s+Edition))?', version, re.I):
        kind = 'SCORM 2004'
    else:
        raise ValueError('SPL-BINARY: unsupported or ambiguous SCORM schema version')
    # ElementTree expands attribute prefixes. Fusion's SAXContentImporter instead
    # asks for the exact qName xsi:schemaLocation, so retain that distinction.
    value = attributes.get('xsi:schemaLocation', '').lower()
    valid_namespace = attributes.get('xmlns:xsi') == 'http://www.w3.org/2001/XMLSchema-instance'
    detected = {fmt for marker, fmt in (('adlcp_v1p3', 'SCORM 2004'),
                                       ('imscp_rootv1p1p2', 'SCORM 1.2')) if marker in value}
    # Missing hints retain Fusion's initial 1.2 parser; they cannot qualify 2004.
    if not detected and kind == 'SCORM 1.2':
        return kind, version
    if not valid_namespace or detected != {kind}:
        raise ValueError('SPL-SCORM-DETECTION: manifest edition and Fusion detection metadata disagree; '
                         'provide an xsi:schemaLocation matching the declared SCORM edition '
                         '(adlcp_v1p3 for 2004; imscp_rootv1p1p2 for 1.2). '
                         'Correct and validate a separate package copy before a new preview; no upload was performed.')
    return kind, version


def inspect_source(path):
    return _processing().inspect_package(Path(path), inspect_source=True)


def _inspect_source_local(path):
    """Infer supported content from a private staged file, never its name alone."""
    path = Path(path)
    if not path.is_absolute() or path.is_symlink() or not path.is_file() or not is_staged_path(path):
        raise ValueError('SPL-BINARY: private staged file required for inspection')
    before = path.stat()
    kind = {'.pdf':'PDF','.mp4':'MP4','.pptx':'PPTX','.ppsx':'PPSX'}.get(path.suffix.lower())
    version = None
    if path.suffix.lower() == '.zip':
        try:
            from self_paced_package_inspection import ManifestArchive
            with ManifestArchive(path) as archive:
                names = zip_content_names(archive)
                cmi5_name = cmi5_manifest_name(names)
                manifest_name = scorm_manifest_name(names)
                if cmi5_name is not None:
                    kind = 'CMI5'
                elif manifest_name is not None:
                    kind, version = scorm_manifest_format(archive.read(manifest_name))
                elif any(name.lower().endswith('.au') for name in names):
                    kind = 'HACP'  # Qualify actual AICC parts below; never assume any ZIP is AICC.
                else:
                    raise ValueError('SPL-PACKAGE-FORMAT: no SCORM/cmi5 manifest or supported AICC course found')
                _check_archive(archive, kind, names,
                    scorm=(kind, version) if manifest_name is not None and cmi5_name is None else None)
        except (zipfile.BadZipFile, ElementTree.ParseError, expat.ExpatError) as error:
            raise ValueError('SPL-PACKAGE-MANIFEST: invalid ZIP or SCORM manifest XML') from error
    if kind is None:
        raise ValueError('SPL-BINARY: supported learning content file required')
    if path.suffix.lower() != '.zip':
        _check_package_local(path, {'format':kind})
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda:source.read(1024*1024),b''): digest.update(chunk)
    after = path.stat()
    identity = lambda info: (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    if identity(before) != identity(after):
        raise ValueError('SPL-BINARY: source changed during package inspection')
    return {'format':kind,'schema_version':version,'mime':FORMATS[kind][1],
            'length':path.stat().st_size,'sha256':digest.hexdigest()}


def _safe(value, label):
    if not isinstance(value, str) or not value.strip() or any(c in value for c in '|\r\n\x00'):
        raise ValueError('SPL-BINARY: safe nonblank ' + label + ' required')
    return value


def source_bytes(selected):
    """Read a private file and recheck immutable source identity."""
    path = Path(selected['path'])
    if path.is_symlink() or not path.is_file() or path.stat().st_size != selected['length']:
        raise ValueError('SPL-BINARY: staged source changed or is not a regular file')
    data = path.read_bytes()
    if len(data) != selected['length'] or hashlib.sha256(data).hexdigest() != selected['sha256']:
        raise ValueError('SPL-BINARY: staged bytes differ from retained source fingerprint')
    return data


def _check_package(data, selected):
    return _processing().inspect_package(data, kind=selected['format'])


def _check_archive(archive, kind, names=None, scorm=None):
    names = zip_content_names(archive) if names is None else names
    if kind in ('PPTX', 'PPSX'):
        if not {'[Content_Types].xml', 'ppt/presentation.xml'} <= set(names):
            raise ValueError('SPL-BINARY: presentation package parts missing')
    elif cmi5_manifest_name(names) is not None:
        if kind != 'CMI5':
            raise ValueError('SPL-PACKAGE-FORMAT: cmi5 manifest conflicts with selected format')
        check_cmi5_launches(archive, names, cmi5_manifest_name(names))
    elif kind == 'CMI5':
        raise ValueError('SPL-PACKAGE-MANIFEST: cmi5 manifest missing')
    elif kind == 'HACP':
        if scorm_manifest_name(names) is not None:
            raise ValueError('SPL-PACKAGE-FORMAT: SCORM manifest conflicts with selected AICC format')
        check_aicc_launches(archive, names)
    else:
        manifest_name = scorm_manifest_name(names)
        if manifest_name is None:
            raise ValueError('SPL-PACKAGE-MANIFEST: SCORM manifest missing')
        actual, _ = scorm or scorm_manifest_format(archive.read(manifest_name))
        if actual != kind:
            raise ValueError('SPL-PACKAGE-FORMAT: SCORM manifest edition differs from selected format')


def _check_package_local(data, selected):
    kind = selected['format']
    # ZIP validation reads directory/manifest only, never the full large archive.
    if isinstance(data, Path):
        with data.open('rb') as stream:
            header = stream.read(12)
    else:
        header = data[:12]
    if kind == 'PDF' and not header.startswith(b'%PDF-'):
        raise ValueError('SPL-BINARY: PDF signature missing')
    if kind == 'MP4' and (len(header) < 12 or header[4:8] != b'ftyp'):
        raise ValueError('SPL-BINARY: MP4 file type box missing')
    if kind in ('PPTX', 'PPSX', 'SCORM 1.2', 'SCORM 2004', 'HACP', 'CMI5'):
        try:
            from self_paced_package_inspection import ManifestArchive
            with ManifestArchive(data) as archive:
                _check_archive(archive, kind)
        except (zipfile.BadZipFile, ElementTree.ParseError, expat.ExpatError, UnicodeDecodeError) as exc:
            raise ValueError('SPL-PACKAGE-MANIFEST: invalid ZIP or package XML/text') from exc


def staging_roots():
    """Allow the platform temp directory and Unix /tmp, including their aliases."""
    roots = {Path(tempfile.gettempdir()), Path('/tmp')}
    return roots | {root.resolve() for root in roots}


def is_staged_path(path):
    path = Path(path).resolve()
    repository = Path(__file__).resolve().parents[5]
    return repository not in path.parents and any(root.resolve() in path.parents for root in staging_roots())


def intent(request):
    if (request.get('task') != 'manage-self-paced-learning' or request.get('operation') != 'create'
            or request.get('execution_route', 'data_loader') != 'data_loader'):
        raise ValueError('SPL-BINARY: only Data Loader create is supported')
    inputs = request.get('inputs', {})
    if not isinstance(inputs, dict) or any(inputs.get(k) for k in ('children', 'child', 'content_url', 'sourceLaunchURL')):
        raise ValueError('SPL-BINARY: one uploaded content child required')
    child = inputs.get('content', [{}])
    if not isinstance(child, list) or len(child) != 1 or not isinstance(child[0], dict):
        raise ValueError('SPL-BINARY: exactly one content child required')
    child = child[0]
    if set(child) - {'type', *CONTENT_OPTIONS}:
        raise ValueError('SPL-BINARY: unsupported content attributes')
    fmt = _safe(inputs.get('content_format_intent', inputs.get('content_format')), 'format').upper()
    if fmt not in capability('File')['formats'] or fmt not in FORMATS:
        raise ValueError('SPL-BINARY: select PDF, MP4, PPTX, PPSX, SCORM 1.2, SCORM 2004, HACP or CMI5')
    extension, mime, typ, parent_type, ess_type = FORMATS[fmt]
    # Current Video LOV uses ORA_SS_VIDEO; retain the older code for targets
    # whose independently resolved, enabled parent lookup still returns it.
    parent_codes = {parent_type, 'ORA_SS_VIDEO'} if fmt == 'MP4' else {parent_type}
    if inputs.get('learningItemType') not in parent_codes:
        raise ValueError('SPL-BINARY: parent learningItemType differs from selected format')
    if 'type' in child and child['type'] != typ:
        raise ValueError('SPL-BINARY: child content type differs from selected format')
    if _safe(inputs.get('binary_mime'), 'MIME') != mime:
        raise ValueError('SPL-BINARY: media type differs from selected format')
    raw_path = _safe(inputs.get('binary_reference'), 'private source path')
    path = Path(raw_path)
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError('SPL-BINARY: a regular absolute private source file is required')
    path = path.resolve(strict=True)
    if not is_staged_path(path):
        raise ValueError('SPL-BINARY: stage source outside the repository under the system temporary directory')
    if path.suffix.lower() != extension:
        raise ValueError('SPL-BINARY: source extension differs from selected format')
    length = path.stat().st_size
    if length <= 0 or type(inputs.get('binary_length')) is not int or inputs['binary_length'] != length:
        raise ValueError('SPL-BINARY: exact positive raw byte length required')
    sha = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            sha.update(chunk)
    if not isinstance(inputs.get('binary_sha256'), str) or inputs['binary_sha256'].lower() != sha.hexdigest():
        raise ValueError('SPL-BINARY: exact source SHA-256 required')
    name = _safe(path.name, 'filename')
    number = None if create_linkage.generated(request) else _safe(inputs.get('learningItemNumber'), 'item number')
    correlation = inputs.get(create_linkage.KEY) if create_linkage.generated(request) else number
    import_key = inputs.get('SelfPacedContentImportKey') or ('SPLCONTENT' + hashlib.sha256((correlation + ':' + sha.hexdigest()).encode()).hexdigest()[:24].upper())
    import_key = _safe(import_key, 'content import key')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', import_key):
        raise ValueError('SPL-BINARY: unsupported content import key')
    options = {}
    for name_key in CONTENT_OPTIONS:
        values = [obj[name_key] for obj in (inputs, child) if name_key in obj]
        if values:
            if len(set(values)) != 1:
                raise ValueError('SPL-BINARY: conflicting ' + name_key)
            options[name_key] = _safe(values[0], name_key)
    if options.get('autoLaunchOnPageOpen', 'N') not in ('Y', 'N'):
        raise ValueError('SPL-BINARY: auto launch must be Y or N')
    default_providers = False
    if fmt == 'PDF':
        from self_paced_pdf_choices import BEHAVIOR, uses_defaults
        default_providers = uses_defaults(request)
        expected_options = set(BEHAVIOR if default_providers else CONTENT_OPTIONS)
        if set(options) != expected_options:
            raise ValueError('SPL-BINARY: PDF options differ from the bound provider policy')
    category = inputs.get('CategoryName', 'MISC')
    if category != 'MISC':
        raise ValueError('SPL-BINARY: only the observed MISC attachment category is qualified')
    selected = {'format': fmt, 'path': str(path), 'length': length, 'sha256': sha.hexdigest(),
                'mime': mime, 'filename': path.name, 'number': number, 'content_type': typ,
                'parent_type': parent_type, 'ess_content_type': ess_type, 'import_key': import_key,
                'category': category, 'options': options,
                'parent_import_key': inputs[create_linkage.KEY] if create_linkage.selected(request) else None}
    if default_providers:
        selected['provider_mode'] = 'fusion_default'
    _check_package(path, selected)
    selected.update(deferred.selected(request, selected))
    return selected


def collect_observation(envelope, schema, published, describe, reads, request):
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': PROVIDER, 'source': SOURCE}
    try:
        selected = intent(request)
        from self_paced_pdf_choices import validate_preparation
        from datetime import datetime
        validate_preparation(request, reads=reads, now=datetime.fromisoformat(envelope['checked_at'].replace('Z', '+00:00')))
        fact['registration_contract'] = registration.contract(
            schema, published, binaries=True, describe=describe, request=request,
            qualification=envelope.get('foundations', {}).get('registration_qualification'))
        root = resource(describe, ROOT)
        child = root.get('children', {}).get('content', {})
        binary = child.get('children', {}).get('contentBinaries', {})
        if selected.get('provider_mode') == 'fusion_default':
            # No mandatory-field exception: omission is allowed only when the
            # current loader and REST contracts permit server defaulting.
            from self_paced_pdf_choices import PAIR
            from self_paced_workbook import core_metadata
            metadata = core_metadata()
            for name in PAIR:
                registered = [a for a in schema.attributes['content'] if a.get('AttributeName') == name]
                attr = attributes(child).get(name)
                if (len(registered) != 1 or registered[0].get('MandatoryStatusCode') != 'ORA_N'
                        or metadata.is_mandatory(registered[0]) or metadata.is_required_for_create(registered[0])
                        or not attr or any(flag in attr and attr[flag] is not False
                                           for flag in ('mandatory', 'inputRequired'))):
                    raise ValueError('SPL-PDF-DEFAULTS: target metadata does not permit omitted ' + name)
        if selected.get('upload_mode') in deferred.MODES:
            for name in deferred.FIELDS:
                attr = attributes(binary).get(name, {})
                if (name not in schema.sections_by_discriminator['contentBinaries'].attribute_names
                        or sum(a.get('AttributeName') == name for a in schema.attributes['contentBinaries']) != 1
                        or attr.get('creatable', attr.get('updatable')) is not True
                        or attr.get('allowChanges') not in ('always', 'inCreate')):
                    raise ValueError('SPL-DEFERRED: registered create-writable field required: ' + name)
        if schema.discriminator != ROOT or schema.schema_source != 'UCM_TEMPLATE':
            raise ValueError('SPL-BINARY: exact live UCM template required')
        for node in (root, child, binary):
            if not any(a.get('name') == 'create' and a.get('method') == 'POST'
                       for a in node.get('collection', {}).get('actions', [])):
                raise ValueError('SPL-BINARY: parent, content and binary Create actions required')
        required = {ROOT: ('learningItemNumber', 'learningItemTitle', 'learningItemType', 'learningItemStatus',
                           'learningItemVisibility', 'learningItemSupportedLanguages', 'RestAction'),
                    'content': ('learningItemNumber', 'SelfPacedContentImportKey', 'type', 'RestAction'),
                    'contentBinaries': ('SelfPacedContentImportKey',
                        *(tuple(n for n in BINARY_FIELDS if n != 'FileContents') + deferred.FIELDS
                          if selected.get('upload_mode') in deferred.MODES else BINARY_FIELDS), 'RestAction')}
        for section, names in required.items():
            columns = schema.sections_by_discriminator[section].attribute_names
            attrs = [a.get('AttributeName') for a in schema.attributes[section]]
            if any(columns.count(name) != 1 or (name != 'RestAction' and attrs.count(name) != 1)
                   for name in names):
                raise ValueError('SPL-BINARY: missing or ambiguous registered ' + section + ' fields')
        for key in ('type', *selected['options']):
            attr = attributes(child).get(key, {})
            if (attr.get('type') != 'string' or attr.get('creatable', attr.get('updatable')) is not True
                    or attr.get('allowChanges') not in ('always', 'inCreate')):
                raise ValueError('SPL-BINARY: content field is not create-writable: ' + key)
            if key not in schema.sections_by_discriminator['content'].attribute_names:
                raise ValueError('SPL-BINARY: content option not registered: ' + key)
        import self_paced_content_contract as content
        path, query = content.lookup_route(child, reads.host)
        candidates = [r for r in reads.pages(path, query) if r.get('LookupCode') == selected['content_type']]
        if len(candidates) != 1:
            raise ValueError('SPL-BINARY: exact content type lookup missing')
        candidate = deepcopy(candidates[0])
        lookup_type = query['finder'].split('=', 1)[1]
        if candidate.get('EnabledFlag') is None:
            setup = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{lookup_type}/child/lookupCodes')
            matches = [r for r in setup if r.get('LookupCode') == selected['content_type']]
            if len(matches) != 1:
                raise ValueError('SPL-BINARY: content type setup missing')
            candidate.update({k: matches[0][k] for k in ('EnabledFlag', 'StartDateActive', 'EndDateActive') if k in matches[0]})
        resolve_lookup([candidate], expected=selected['content_type'])
        fact.update(status='upload_required' if selected.get('upload_required') else 'satisfied', selected={k: v for k, v in selected.items() if k != 'path'},
                    lookup_type=lookup_type,
                    checks=['exact_registration', 'three_create_actions', 'three_template_sections',
                            'content_fields_writable', 'enabled_content_type', 'private_source_digest'])
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        fact.update(status='unverified', reason=str(exc))
    return fact


def assess(request, fact, now=None):
    try:
        selected = intent(request)
        from self_paced_pdf_choices import validate_preparation
        validate_preparation(request, now=now)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        return {'status': 'unsupported', 'reason': str(exc)}
    if selected.get('upload_required'):
        return {'status': 'upload_required', 'reason': 'SPL-DEFERRED: file exceeds 20 MB; complete verified Core REST upload before DAT preparation'}
    if (not validate_envelope(request, fact, now) or fact.get('provider') != PROVIDER
            or fact.get('source') != SOURCE or fact.get('status') != 'satisfied'):
        return {'status': 'unverified', 'reason': (fact or {}).get('reason', 'Collect fresh binary owner evidence')}
    retained = {k: v for k, v in selected.items() if k != 'path'}
    if fact.get('selected') != retained or set(fact.get('checks', [])) != {
            'exact_registration', 'three_create_actions', 'three_template_sections',
            'content_fields_writable', 'enabled_content_type', 'private_source_digest'}:
        return {'status': 'unverified', 'reason': 'Binary source or current metadata evidence changed'}
    return {'status': 'satisfied', 'reason': 'Single uploaded-file child is ready for final Data Loader validation', **selected}


def child_rows(selected):
    if (selected.get('upload_required') or selected['length'] > deferred.INLINE_LIMIT
            and selected.get('upload_mode') not in deferred.MODES):
        raise ValueError('SPL-DEFERRED: verified REST upload required above 20 MB; no inline fallback')
    parent_route = {} if selected['number'] is None else {'learningItemNumber': selected['number']}
    if selected.get('parent_import_key'):
        parent_route[create_linkage.KEY] = selected['parent_import_key']
    child = {**parent_route, 'SelfPacedContentImportKey': selected['import_key'],
             'type': selected['content_type'], **selected['options'], 'RestAction': 'POST'}
    binary = {'SelfPacedContentImportKey': selected['import_key'], 'DatatypeCode': 'FILE',
              'FileName': selected['filename'], 'UploadedFileContentType': selected['mime'],
              'CategoryName': selected['category'], 'UploadedFileLength': str(selected['length']),
              'RestAction': 'POST'}
    if selected.get('upload_mode') in deferred.MODES:
        binary.update(deferred.attachment_fields(selected))
    else:
        binary['FileContents'] = base64.b64encode(source_bytes(selected)).decode('ascii')
    return child, binary


def validate_artifact(request, fact, artifact, now=None):
    try:
        import self_paced_content_contract as content
        decision = content.assess(request, fact, now)
        if decision['status'] != 'satisfied':
            return [decision['reason']]
        if hashlib.sha256(artifact).hexdigest() != request.get('artifact_sha256'):
            return ['SPL-BINARY: immutable archive fingerprint differs']
        rows = content.artifact_rows(artifact)
        sections = [ROOT, 'content', 'contentBinaries']
        if 'evaluation' in request.get('inputs', {}):
            sections.append('learnerFeedback')
        if [section for _, section, _ in rows] != sections:
            return ['SPL-BINARY: exact ordered parent, content, binary and optional feedback rows required']
        if 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import row as evaluation_row
            if rows[-1][2] != evaluation_row(request, fact.get('evaluation'), now):
                return ['SPL-BINARY: evaluation differs from qualified intent']
        if any(action != 'MERGE' or row.get('RestAction') != 'POST' for action, _, row in rows):
            return ['SPL-BINARY: only approved create rows are supported']
        parent_route = {} if decision['number'] is None else {'learningItemNumber': decision['number']}
        if decision.get('parent_import_key'):
            parent_route[create_linkage.KEY] = decision['parent_import_key']
        expected_content = {**parent_route,
            'SelfPacedContentImportKey': decision['import_key'], 'type': decision['content_type'],
            **decision['options'], 'RestAction': 'POST'}
        expected_binary = {'SelfPacedContentImportKey': decision['import_key'], 'DatatypeCode': 'FILE',
            'FileName': decision['filename'], 'UploadedFileContentType': decision['mime'],
            'CategoryName': decision['category'], 'UploadedFileLength': str(decision['length']),
            'RestAction': 'POST'}
        actual_binary = dict(rows[2][2])
        if decision.get('upload_mode') in deferred.MODES:
            expected_content, expected_binary = child_rows(decision)
            if rows[1][2] != expected_content or actual_binary != expected_binary:
                return ['SPL-DEFERRED: captured tracker or attachment metadata differs']
            return []
        encoded = actual_binary.pop('FileContents', None)
        if not isinstance(encoded, str):
            return ['SPL-BINARY: Base64 FileContents missing']
        decoded = base64.b64decode(encoded, validate=True)
        if (rows[1][2] != expected_content or actual_binary != expected_binary
                or len(decoded) != decision['length']
                or hashlib.sha256(decoded).hexdigest() != decision['sha256']):
            return ['SPL-BINARY: content, correlation key or attachment bytes differ from selected source']
        return []
    except (ValueError, KeyError, TypeError, AttributeError, OSError, UnicodeError,
            binascii.Error,
            RuntimeError, csv.Error, zipfile.BadZipFile):
        return ['SPL-BINARY: final artifact cannot be validated']
