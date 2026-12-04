#!/usr/bin/env python3
"""Prepare a task-owned original FSM input; never submits or authenticates."""
import argparse
from contextlib import contextmanager
import os
import stat
import csv
import datetime as dt
import io
import importlib.util
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

_controlled_spec = importlib.util.spec_from_file_location(
    'rbs_controlled_result', Path(__file__).with_name('inspect_controlled_result.py'))
_controlled = importlib.util.module_from_spec(_controlled_spec)
_controlled_spec.loader.exec_module(_controlled)
validate_candidate_parent = _controlled.validate_candidate_parent

TASK = 'PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES'
ROOT = Path(__file__).resolve().parents[6]
PREFIX = 'ORA_PJF_RBS_'
MEMBERS = [PREFIX + x + '.csv' for x in ('HEADER', 'VERSION', 'ELEMENT', 'FORMAT', 'HEADER_TRANSLATION', 'VERSION_TRANSLATION')]
META = 'ASM_SETUP_CSV_METADATA.xml'
CLASSES = {'PEOPLE': '1', 'EQUIPMENT': '2', 'MATERIAL_ITEMS': '3', 'FINANCIAL_ELEMENTS': '4'}
LABELS = {'PEOPLE': 'Labor', 'EQUIPMENT': 'Equipment', 'MATERIAL_ITEMS': 'Material Items', 'FINANCIAL_ELEMENTS': 'Financial Resources'}
REQUIRED = {
    MEMBERS[0]: {'Name', 'Description', 'StartDateActive', 'EndDateActive', 'RbsType', 'CentrallyControlFlag', 'AutoAddResFlag', 'LaborDisabledFlag', 'EquipmentDisabledFlag', 'MaterialDisabledFlag', 'UseForAllocFlag', 'UseForCmtCtrlFlag', 'UseForIcBillingFlag'},
    MEMBERS[1]: {'ORA_PJF_RBS_HEADER.Name', 'VersionNumber', 'CurrentReportingFlag', 'Description', 'EndDateActive', 'Name', 'StartDateActive', 'StatusCode', 'SetCode'},
    MEMBERS[2]: {'RbsHeaderName', 'VersionNumber', 'Alias', 'OrderNumber', 'OutlineNumber', 'ResourceTypeId', 'ResourceClassId', 'ResourceClassCode', 'ExpenditureCategoryName', 'ExpenditureTypeName', 'NlrName', 'Name5', 'ClassificationCode1', 'EmailAddress', 'JobCode', 'SetCode', 'EnabledFlag', 'RuleFlag', 'RbsLevel', 'LeafNodeFlag', 'UserCreatedFlag'},
    MEMBERS[3]: {'ORA_PJF_RBS_HEADER.Name', 'ORA_PJF_RBS_VERSION.VersionNumber', 'ResFormatId'},
    MEMBERS[4]: {'ORA_PJF_RBS_HEADER.Name', 'Description', 'Language', 'Name', 'SourceLang'},
    MEMBERS[5]: {'ORA_PJF_RBS_HEADER.Name', 'ORA_PJF_RBS_VERSION.VersionNumber', 'Description', 'Language', 'Name', 'SourceLang'},
}

@contextmanager
def original_output(path):
    """Pin every parent of a new task-owned original artifact before writing."""
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('unsafe original artifact path')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptors, bindings = [], []
    fd = None
    try:
        parent = os.open(path.anchor, flags)
        descriptors.append(parent)
        for name in path.parts[1:-1]:
            child = os.open(name, flags, dir_fd=parent)
            descriptors.append(child)
            bindings.append((parent, name, child))
            parent = child
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        for ancestor, name, child in bindings:
            linked, pinned = os.stat(name, dir_fd=ancestor, follow_symlinks=False), os.fstat(child)
            if not stat.S_ISDIR(linked.st_mode) or (linked.st_dev, linked.st_ino) != (pinned.st_dev, pinned.st_ino):
                raise ValueError('original artifact directory changed during creation')
        with os.fdopen(fd, 'wb') as stream:
            fd = None
            yield stream
    finally:
        if fd is not None:
            os.close(fd)
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def fail(message):
    raise ValueError(message)

def read_zip(path, target, require_reporting_scope=False):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(MEMBERS + [META]):
            fail('unsafe or unexpected ZIP members')
        if any(i.file_size > 100_000_000 for i in z.infolist()): fail('oversized ZIP member')
        metadata = z.read(META)
        xml = ET.fromstring(metadata)
        def value(tag):
            vals = [e.text or '' for e in xml.iter(tag)]
            if len(vals) != 1: fail('ambiguous metadata ' + tag)
            return vals[0]
        if value('ObjectShortName') != TASK or value('ObjectType') != 'TASK' or value('ProcessEnv').casefold() != target.casefold() or value('ProcessStatus') != 'COMPLETED':
            fail('metadata task, environment or completion mismatch')
        types = [e.text for e in xml.iter('ProcessType')]
        if types != ['EXPORT']: fail('metadata process is not export')
        if require_reporting_scope:
            scope = {}
            for item in xml.iter('MigrationProcessScopeValueCSVMetadataVORow'):
                obj = item.findtext('BusinessObjectShortName')
                if item.findtext('ScopeValueBoAttributeId') == 'RbsType':
                    scope.setdefault(obj, []).append((item.findtext('ScopeValueBoAttributeValue'), item.findtext('ScopeValueBoAttributeValueCode')))
            for obj in ('ORA_PJF_RBS_HEADER', 'ORA_PJF_RBS_FORMAT', 'ORA_PJF_RBS_ELEMENT'):
                if scope.get(obj) != [('REPORTING', 'REPORTING')]: fail('missing or conflicting REPORTING task scope')
        headers, rows = {}, {}
        for member in MEMBERS:
            reader = csv.DictReader(io.StringIO(z.read(member).decode('utf-8-sig'), newline=''))
            header = reader.fieldnames
            if not header or len(header) != len(set(header)) or not REQUIRED[member] <= set(header): fail('invalid native schema: ' + member)
            data = list(reader)
            if any(None in row or any(v is None for v in row.values()) for row in data): fail('malformed CSV: ' + member)
            headers[member], rows[member] = header, data
        return headers, rows, metadata

def read_category_catalog(path, target):
    names_expected = {'PJF_EXPEND_CATEGORY.csv', 'PJF_EXPEND_CATEGORY_TRANSLATION.csv', META}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != names_expected or any(i.file_size > 100_000_000 for i in z.infolist()): fail('unsafe category catalog ZIP')
        xml = ET.fromstring(z.read(META))
        def value(tag):
            vals = [e.text or '' for e in xml.iter(tag)]
            if len(vals) != 1: fail('ambiguous category metadata ' + tag)
            return vals[0]
        if (value('ObjectShortName') != 'PJF_MANAGE_EXPENDITURE_CATEGORIES' or value('ObjectType') != 'TASK' or
                value('ProcessEnv').casefold() != target.casefold() or value('ProcessStatus') != 'COMPLETED' or value('ProcessType') != 'EXPORT'):
            fail('category catalog identity, target or completion mismatch')
        reader = csv.DictReader(io.StringIO(z.read('PJF_EXPEND_CATEGORY.csv').decode('utf-8-sig'), newline=''))
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)) or 'ExpenditureCategoryName' not in reader.fieldnames: fail('invalid category catalog schema')
        rows = list(reader)
        if any(None in r or any(v is None for v in r.values()) for r in rows): fail('malformed category catalog')
        values = [r['ExpenditureCategoryName'] for r in rows]
        if any(not v for v in values) or len(values) != len(set(values)): fail('ambiguous category catalog identities')
        return set(values)

def validate_joins(rows):
    headers = [r['Name'] for r in rows[MEMBERS[0]]]
    if any(not x for x in headers) or len(headers) != len(set(headers)): fail('ambiguous header identities')
    versions = [(r['ORA_PJF_RBS_HEADER.Name'], r['VersionNumber']) for r in rows[MEMBERS[1]]]
    if any(not n or not v or n not in headers for n, v in versions) or len(versions) != len(set(versions)): fail('invalid version parent or identity')
    for r in rows[MEMBERS[2]]:
        if (r['RbsHeaderName'], r['VersionNumber']) not in versions: fail('invalid element parent')
    for r in rows[MEMBERS[3]] + rows[MEMBERS[5]]:
        if (r['ORA_PJF_RBS_HEADER.Name'], r['ORA_PJF_RBS_VERSION.VersionNumber']) not in versions: fail('invalid version child parent')
    if any(r['ORA_PJF_RBS_HEADER.Name'] not in headers for r in rows[MEMBERS[4]]): fail('invalid translation parent')

def base_translations(rows, name, version, description):
    for member in MEMBERS[4:]:
        selected = [r for r in rows[member] if r['ORA_PJF_RBS_HEADER.Name'] == name]
        if not selected: return False
        languages = [r['Language'] for r in selected]
        sources = {r['SourceLang'] for r in selected}
        if (not all(languages) or len(languages) != len(set(languages)) or len(sources) != 1 or
                not next(iter(sources)) or next(iter(sources)) not in languages): return False
        for r in selected:
            if r['Name'] != name or r['Description'] != description: return False
            if member == MEMBERS[5] and r['ORA_PJF_RBS_VERSION.VersionNumber'] != version: return False
    return True

def checked_text(value, field, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum: fail('invalid ' + field)
    return value

def date(value, field):
    try:
        if not isinstance(value, str) or len(value) != 10: raise ValueError()
        parsed = dt.date.fromisoformat(value)
        if parsed.isoformat() != value: raise ValueError()
        return value.replace('-', '/')
    except ValueError:
        fail('invalid ' + field)

def resource_tree(resources):
    """Normalize nested children or a flat explicit-outline list, preserving paths.

    Native parents resolve from inherited resource combinations, not fabricated
    ParentElementIds. Repeated resource dimensions in a path cannot be encoded
    by these physical columns and are held. Root plus descendants is at most ten
    levels; no planning-RBS three-level restriction is applied.
    """
    if not isinstance(resources, list): fail('resources must be an array')
    if any(isinstance(item, dict) and '.' in str(item.get('OutlineNumber', '')) for item in resources):
        by_outline = {}
        roots = []
        for item in resources:
            if not isinstance(item, dict) or 'children' in item: fail('do not mix flat outlines and nested children')
            outline = item.get('OutlineNumber')
            if not isinstance(outline, str) or not re.fullmatch(r'[1-9][0-9]*(\.[1-9][0-9]*)*', outline) or outline in by_outline:
                fail('invalid or duplicate outline')
            by_outline[outline] = dict(item, children=[])
        for outline, item in by_outline.items():
            if '.' in outline:
                parent = by_outline.get(outline.rsplit('.', 1)[0])
                if parent is None: fail('outline parent missing')
                parent['children'].append(item)
            else: roots.append(item)
        resources = roots
    flattened = []
    def visit(items, parent, ancestors):
        if not isinstance(items, list): fail('children must be an array')
        seen = set()
        last_sibling = 0
        for position, item in enumerate(items, 1):
            if not isinstance(item, dict): fail('invalid resource')
            outline = item.get('OutlineNumber', (parent + '.' if parent else '') + str(position))
            if not isinstance(outline, str) or not re.fullmatch(r'[1-9][0-9]*(\.[1-9][0-9]*)*', outline): fail('invalid outline')
            actual_parent = outline.rsplit('.', 1)[0] if '.' in outline else ''
            if actual_parent != parent or outline in seen: fail('conflicting outline parent or duplicate sibling')
            sibling = int(outline.rsplit('.', 1)[-1])
            if sibling <= last_sibling: fail('outline sibling order conflicts with request order')
            last_sibling = sibling
            seen.add(outline)
            kind = item.get('type', 'category')
            if kind in ancestors or len(ancestors) >= 9: fail('repeated resource dimension or hierarchy exceeds ten levels')
            children = item.get('children', [])
            if not isinstance(children, list): fail('children must be an array')
            business = {k:v for k,v in item.items() if k not in {'children', 'OutlineNumber'}}
            flattened.append((business, outline, parent, bool(children)))
            visit(children, outline, ancestors + (kind,))
    visit(resources, '', ())
    return flattened

def prepare(request, template, baseline, target, reference_baseline=None, category_catalog=None, reference_evidence=()):
    if not isinstance(request, dict) or request.get('TargetEnvironment', '').casefold() != target.casefold(): fail('request target mismatch')
    if request.get('operation') == 'bulk':
        if set(request) - {'operation', 'TargetEnvironment', 'requests', 'followup_updates'} or not isinstance(request.get('requests'), list) or not request['requests']: fail('invalid bulk request')
        names = [x.get('Name') for x in request['requests'] if isinstance(x, dict)]
        if len(names) != len(request['requests']) or len(names) != len(set(names)): fail('duplicate or invalid bulk identities')
        followups = request.get('followup_updates', [])
        if not isinstance(followups, list): fail('invalid followup updates')
        follow_names = []
        for item in followups:
            if not isinstance(item, dict) or item.get('operation') not in ('update', 'update_job_set') or item.get('TargetEnvironment') != target or item.get('Name') not in names: fail('invalid followup target or identity')
            allowed_follow = {'operation', 'TargetEnvironment', 'Name', 'Description', 'JobSetName'}
            if set(item) - allowed_follow or not ({'Description', 'JobSetName'} & set(item)) or (item['operation'] == 'update_job_set' and set(item) != {'operation', 'TargetEnvironment', 'Name', 'JobSetName'}): fail('invalid followup fields')
            for key in ('Description', 'JobSetName'):
                if key in item: checked_text(item[key], key, 2000 if key == 'Description' else 240)
            follow_names.append(item['Name'])
            original = next(x for x in request['requests'] if x['Name'] == item['Name'])
            if original.get('operation') == 'create' and original.get('JobSetName') and item.get('JobSetName', original['JobSetName']) != original['JobSetName']: fail('conflicting followup JobSetName')
        if len(follow_names) != len(set(follow_names)): fail('duplicate followup identity')
        combined, headers, metadata, pending = {m: [] for m in MEMBERS}, None, None, False
        for child in request['requests']:
            if child.get('operation') not in ('create', 'update', 'update_job_set') or child.get('TargetEnvironment') != target: fail('invalid bulk operation or target')
            status, ch, rows, cm = prepare(child, template, baseline, target, reference_baseline, category_catalog, reference_evidence)
            headers, metadata = ch, cm
            pending |= status == 'PREPARED_CREATE_PENDING_JOB_SET'
            for m in MEMBERS: combined[m].extend(rows[m])
        if not any(combined.values()):
            if followups: fail('FOLLOWUP_REQUIRES_SEPARATE_REQUEST: first stage is already configured; evaluate follow-up against fresh state')
            return 'ALREADY_CONFIGURED', headers, combined, metadata
        return ('PREPARED_BULK_PENDING_JOB_SET' if pending else 'PREPARED_BULK_PENDING_FOLLOWUP' if followups else 'PREPARED_BULK_UNVERIFIED'), headers, combined, metadata
    th, _, metadata = read_zip(template, target, require_reporting_scope=True)
    bh, rows, _ = read_zip(baseline, target)
    if th != bh: fail('template/baseline schema mismatch')
    validate_joins(rows)
    refrows = rows
    if reference_baseline:
        rh, refrows, _ = read_zip(reference_baseline, target)
        if th != rh: fail('reference schema mismatch')
        validate_joins(refrows)
    categories = read_category_catalog(category_catalog, target) if category_catalog else set()
    evidence = []
    for path in reference_evidence:
        item = json.loads(Path(path).read_text(encoding='utf-8'))
        if (not isinstance(item, dict) or item.get('schema_version') != 1 or item.get('stage') != 'original_reference_before_loader_capture' or item.get('task') != TASK or str(item.get('target', '')).casefold() != target.casefold() or not isinstance(item.get('business_choice'), dict) or not isinstance(item.get('match'), dict)):
            fail('invalid reference evidence binding')
        evidence.append(item)
    name = checked_text(request.get('Name'), 'Name', 240)
    op = request.get('operation')
    if op not in ('create', 'validate', 'update', 'update_job_set'): fail('unsupported operation')
    existing = [r for r in rows[MEMBERS[0]] if r['Name'] == name]
    if len(existing) > 1 or (existing and existing[0]['RbsType'] != 'REPORTING'): fail('ambiguous or nonreporting name')
    out = {m: [] for m in MEMBERS}
    if op == 'update' and 'JobSetName' in request:
        if set(request) - {'operation', 'TargetEnvironment', 'Name', 'Description', 'JobSetName'}: fail('unsupported update fields')
        set_request = {k: request[k] for k in ('TargetEnvironment', 'Name', 'JobSetName')}; set_request['operation'] = 'update_job_set'
        set_status, _, set_out, _ = prepare(set_request, template, baseline, target, reference_baseline, category_catalog, reference_evidence)
        if 'Description' not in request: return set_status, th, set_out, metadata
        desc_request = {k:request[k] for k in ('TargetEnvironment', 'Name', 'Description')}; desc_request['operation'] = 'update'
        desc_status, _, desc_out, _ = prepare(desc_request, template, baseline, target, reference_baseline, category_catalog, reference_evidence)
        if set_status == desc_status == 'ALREADY_CONFIGURED': return 'ALREADY_CONFIGURED', th, out, metadata
        out = set_out if set_status != 'ALREADY_CONFIGURED' else desc_out
        if desc_status != 'ALREADY_CONFIGURED': out[MEMBERS[0]] = desc_out[MEMBERS[0]]; out[MEMBERS[4]] = desc_out[MEMBERS[4]]
        return 'PREPARED_UPDATE_UNVERIFIED', th, out, metadata
    if op == 'update_job_set':
        if set(request) != {'operation', 'TargetEnvironment', 'Name', 'JobSetName'} or len(existing) != 1: fail('job set update requires exact existing reporting name and JobSetName only')
        set_name = checked_text(request['JobSetName'], 'JobSetName', 240)
        matches = [x for x in evidence if x.get('endpoint') == '/hcmRestApi/resources/11.13.18.05/hcmSetsLOV' and x['business_choice'] == {'type':'job_set', 'name':set_name, 'set_name':None}]
        if len(matches) != 1: fail('missing or ambiguous original job set reference evidence')
        set_code = checked_text(matches[0]['match'].get('set_code'), 'set_code', 500)
        versions = [r for r in rows[MEMBERS[1]] if r['ORA_PJF_RBS_HEADER.Name'] == name]
        if len(versions) != 1 or versions[0]['VersionNumber'] != '1' or versions[0]['StatusCode'] != 'WORKING': fail('job set update requires exactly one working version 1')
        version = versions[0]
        if any(r['RbsHeaderName'] == name and r['VersionNumber'] == '1' and r['ResourceTypeId'] == '9' and r['SetCode'] != set_code for r in rows[MEMBERS[2]]): fail('existing job child has a different set code')
        for member, parent in ((MEMBERS[4], existing[0]), (MEMBERS[5], version)):
            selected = [r for r in rows[member] if r['ORA_PJF_RBS_HEADER.Name'] == name]
            langs = [r['Language'] for r in selected]; sources = {r['SourceLang'] for r in selected}
            if (not selected or not all(langs) or len(langs) != len(set(langs)) or len(sources) != 1 or '' in sources or next(iter(sources)) not in langs or
                    any(r['Name'] != parent['Name'] or r['Description'] != parent['Description'] for r in selected)):
                fail('custom or ambiguous translations block job set update')
        if version['SetCode'] == set_code: return 'ALREADY_CONFIGURED', th, out, metadata
        out[MEMBERS[0]] = [existing[0].copy()]
        updated = version.copy(); updated['SetCode'] = set_code; out[MEMBERS[1]] = [updated]
        return 'PREPARED_UPDATE_JOB_SET_UNVERIFIED', th, out, metadata
    if op == 'update':
        if set(request) != {'operation', 'TargetEnvironment', 'Name', 'Description'} or len(existing) != 1: fail('update requires existing name and description only')
        description = checked_text(request['Description'], 'Description', 2000)
        translations = [r for r in rows[MEMBERS[4]] if r['ORA_PJF_RBS_HEADER.Name'] == name]
        source_languages = {r['SourceLang'] for r in translations}
        if not translations or '' in source_languages or len(source_languages) != 1 or any(not r['Language'] for r in translations) or len({r['Language'] for r in translations}) != len(translations): fail('ambiguous header translations')
        source = next(iter(source_languages))
        source_rows = [r for r in translations if r['Language'] == source]
        if len(source_rows) != 1: fail('missing source-language translation')
        if any(r['Name'] != name or r['Description'] != existing[0]['Description'] for r in translations): fail('custom or inconsistent translations')
        if existing[0]['Description'] == description: return 'ALREADY_CONFIGURED', th, out, metadata
        header = existing[0].copy(); header['Description'] = description
        changed = [r.copy() for r in translations]
        for translation in changed: translation['Description'] = description
        out[MEMBERS[0]] = [header]; out[MEMBERS[4]] = changed
        return 'PREPARED_UPDATE_UNVERIFIED', th, out, metadata
    allowed = {'operation', 'TargetEnvironment', 'Name', 'StartDateActive', 'EndDateActive', 'Description', 'resources', 'categories', 'JobSetName'}
    if set(request) - allowed or ('resources' in request and 'categories' in request): fail('unsupported create fields')
    start = date(request.get('StartDateActive'), 'StartDateActive')
    end = date(request['EndDateActive'], 'EndDateActive') if 'EndDateActive' in request and request['EndDateActive'] != '' else ''
    if end and end < start: fail('end date precedes start date')
    description = checked_text(request['Description'], 'Description', 2000) if 'Description' in request and request['Description'] != '' else ''
    children = request.get('resources', request.get('categories', []))
    if not isinstance(children, list): fail('resources must be an array')
    flattened = resource_tree(children)
    hierarchy_requested = any(parent for _, _, parent, _ in flattened)
    blank = lambda m: dict.fromkeys(th[m], '')
    header = blank(MEMBERS[0]); header.update(Name=name, Description=description, StartDateActive=start, EndDateActive=end, RbsType='REPORTING', CentrallyControlFlag='N')
    for key in ('AutoAddResFlag', 'LaborDisabledFlag', 'EquipmentDisabledFlag', 'MaterialDisabledFlag', 'UseForAllocFlag', 'UseForCmtCtrlFlag', 'UseForIcBillingFlag'): header[key] = 'N'
    version = blank(MEMBERS[1]); version.update({'ORA_PJF_RBS_HEADER.Name': name, 'VersionNumber':'1', 'Name':name, 'Description':description, 'StartDateActive':start, 'EndDateActive':end, 'StatusCode':'WORKING'})
    job_set_name = request.get('JobSetName')
    if 'JobSetName' in request:
        checked_text(job_set_name, 'JobSetName', 240)
        matches = [x for x in evidence if x.get('endpoint') == '/hcmRestApi/resources/11.13.18.05/hcmSetsLOV' and x['business_choice'] == {'type':'job_set', 'name':job_set_name, 'set_name':None}]
        if len(matches) != 1: fail('missing or ambiguous original job set reference evidence')
        version['SetCode'] = checked_text(matches[0]['match'].get('set_code'), 'set_code', 500)
    def element(alias, kind, order, leaf):
        row = blank(MEMBERS[2]); row.update(RbsHeaderName=name, VersionNumber='1', Alias=alias, ResourceTypeId=kind, OrderNumber=str(order), OutlineNumber=str(order), EnabledFlag='Y', RuleFlag='N', RbsLevel='1' if kind == '-1' else '2', LeafNodeFlag=leaf, UserCreatedFlag='Y'); return row
    out[MEMBERS[0]] = [header]; out[MEMBERS[1]] = [version]; out[MEMBERS[2]] = [element(name, '-1', 0, 'N' if children else 'Y')]
    aliases, identities, person_numbers = {name}, set(), {}
    baseline_elements = refrows[MEMBERS[2]]
    prepared_by_outline = {}
    for child, outline, parent_outline, has_children in flattened:
        if not isinstance(child, dict): fail('invalid resource')
        kind = child.get('type', 'category')
        if kind == 'category':
            if set(child) - {'type', 'ExpenditureCategoryName', 'ResourceClassCode', 'Alias'}: fail('unsupported category fields')
            reference = checked_text(child.get('ExpenditureCategoryName'), 'category', 240)
            if reference not in categories and not any(r['ResourceTypeId'] == '5' and r['ExpenditureCategoryName'] == reference for r in baseline_elements): fail('category unresolved')
            cls = child.get('ResourceClassCode')
        elif kind == 'resource_class':
            if set(child) - {'type', 'ResourceClassCode', 'Alias'}: fail('unsupported resource class fields')
            cls = child.get('ResourceClassCode'); reference = cls
        elif kind in ('expenditure_type', 'nonlabor', 'organization', 'person', 'job'):
            if kind == 'job' and not job_set_name: fail('job requires independently resolved JobSetName')
            permitted = {'type', 'Name', 'Alias'} | ({'SetName'} if kind == 'job' else {'PersonNumber', 'PrimaryEmailAddress'} if kind == 'person' else set())
            if set(child) - permitted: fail('unsupported resource fields')
            reference = checked_text(child.get('Name'), 'resource name', 240)
            cls = None
        else: fail('unsupported resource type')
        if cls is not None:
            if cls not in CLASSES: fail('invalid resource class')
            ids = {r['ResourceClassId'] for r in baseline_elements if r['ResourceClassCode'] == cls and r['ResourceClassId']}
            if ids != {CLASSES[cls]}: fail('ambiguous or unresolved resource class')
        elif kind == 'resource_class' or 'ResourceClassCode' in child: fail('resource class required')
        alias = checked_text(child.get('Alias', LABELS[cls] if kind == 'resource_class' else reference), 'Alias', 240)
        identity = (parent_outline, kind, reference, child.get('SetName', job_set_name if kind == 'job' else None))
        if alias in aliases or identity in identities: fail('duplicate alias or resource')
        aliases.add(alias); identities.add(identity)
        type_ids = {'category':'5', 'resource_class':'13', 'expenditure_type':'6', 'nonlabor':'12', 'organization':'10', 'job':'9', 'person':'3'}
        row = element(alias, type_ids[kind], outline.rsplit('.', 1)[-1], 'N' if has_children else 'Y')
        row['OutlineNumber'] = outline
        row['RbsLevel'] = str(len(outline.split('.')) + 1)
        if parent_outline:
            parent = prepared_by_outline[parent_outline]
            inherited = ('ResourceClassId', 'ResourceClassCode', 'ExpenditureCategoryName',
                         'ExpenditureTypeName', 'NlrName', 'Name5', 'ClassificationCode1',
                         'EmailAddress', 'JobCode', 'SetCode')
            for field in inherited:
                row[field] = parent[field]
            if parent['ResourceClassId']:
                inherited_class = next((code for code, value in CLASSES.items() if value == parent['ResourceClassId']), None)
                if inherited_class is None or (cls is not None and cls != inherited_class): fail('conflicting inherited resource class')
                row['ResourceClassCode'] = inherited_class
            if parent['Alias'] in person_numbers:
                person_numbers[alias] = person_numbers[parent['Alias']]
        if kind == 'category':
            row['ExpenditureCategoryName'] = reference
            if cls is not None: row['ResourceClassCode'], row['ResourceClassId'] = cls, CLASSES[cls]
        elif kind == 'resource_class': row['ResourceClassId'] = CLASSES[cls]
        elif kind in ('expenditure_type', 'nonlabor', 'organization'):
            field = {'expenditure_type':'ExpenditureTypeName', 'nonlabor':'NlrName', 'organization':'Name5'}[kind]
            matches = [r for r in baseline_elements if r['ResourceTypeId'] == type_ids[kind] and r[field] == reference]
            if kind == 'organization':
                classifications = {r['ClassificationCode1'] for r in matches}
                if len(classifications) != 1 or '' in classifications: fail('ambiguous organization reference')
                row['ClassificationCode1'] = next(iter(classifications))
            elif not matches: fail('resource reference unresolved')
            row[field] = reference
        elif kind == 'person':
            choice = {'type':'person', 'name':reference, 'set_name':None,
                      'person_number':child.get('PersonNumber'), 'primary_email_address':child.get('PrimaryEmailAddress')}
            matches = [x for x in evidence if x.get('endpoint') == '/hcmRestApi/resources/11.13.18.05/publicWorkers' and x['business_choice'] == choice
                       and x.get('status') == 'PERSON_IDENTITY_AND_PRIMARY_EMAIL_RESOLVED' and x.get('primary_email_status') == 'WORKER_PRIMARY_VERIFIED' and x.get('native_mapping_ready') is True]
            if len(matches) != 1: fail('PRIMARY_EMAIL_IDENTITY_UNVERIFIED')
            match = matches[0]['match']
            number = checked_text(match.get('person_number'), 'person_number', 500)
            pid = match.get('person_id')
            if not isinstance(pid, str) or not re.fullmatch(r'[0-9]+', pid) or int(pid) <= 0: fail('invalid person identity')
            if child.get('PersonNumber') is not None and child['PersonNumber'] != number: fail('person number mismatch')
            email = checked_text(match.get('primary_email_address'), 'primary_email_address', 500)
            if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or (child.get('PrimaryEmailAddress') is not None and child['PrimaryEmailAddress'] != email): fail('primary email mismatch')
            row['EmailAddress'] = email
            person_numbers[alias] = number
        else:
            set_name = child.get('SetName', job_set_name if kind == 'job' else None)
            if kind == 'job' and set_name != job_set_name: fail('job set name must match requested JobSetName')
            if set_name is not None: checked_text(set_name, 'SetName', 240)
            endpoint = {'person':'/hcmRestApi/resources/11.13.18.05/publicWorkers', 'job':'/hcmRestApi/resources/11.13.18.05/jobsLov'}[kind]
            matches = [x for x in evidence if x.get('endpoint') == endpoint and x['business_choice'] == {'type':kind, 'name':reference, 'set_name':set_name}]
            if len(matches) != 1: fail('missing or ambiguous original reference evidence')
            match = matches[0]['match']
            row['JobCode'] = checked_text(match.get('job_code'), 'job_code', 500)
            row['SetCode'] = checked_text(match.get('set_code'), 'set_code', 500)
            if row['SetCode'] != version['SetCode']: fail('job set code does not match version job set')
        out[MEMBERS[2]].append(row)
        prepared_by_outline[outline] = row
    validate_candidate_parent(name, '1', out[MEMBERS[2]])
    if existing:
        versions = [r for r in rows[MEMBERS[1]] if r['ORA_PJF_RBS_HEADER.Name'] == name]
        elements = [r for r in rows[MEMBERS[2]] if r['RbsHeaderName'] == name]
        formats = [r for r in rows[MEMBERS[3]] if r['ORA_PJF_RBS_HEADER.Name'] == name]
        def comparable_pair(actual, expected):
            ignored = set() if hierarchy_requested else {'OutlineNumber', 'OrderNumber'}
            if expected['EmailAddress']:
                person_fields = {'PersonNumber', 'EmailAddress', 'EffectiveStartDate', 'EffectiveEndDate', 'Name6', 'EffectiveStartDate7', 'EffectiveEndDate7'}
                if not person_fields <= actual.keys() or actual['PersonNumber'] != person_numbers.get(expected['Alias']): return False
                ignored |= person_fields
            if expected['Name5']:
                org_fields = {'EffectiveStartDate4', 'EffectiveEndDate4', 'Name4', 'EffectiveStartDate5', 'EffectiveEndDate5'}
                if not org_fields <= actual.keys() or (actual['Name5'], actual['ClassificationCode1']) != (expected['Name5'], expected['ClassificationCode1']): return False
                ignored |= org_fields
            if expected['JobCode']:
                job_fields = {'EffectiveStartDate1', 'EffectiveEndDate1'}
                if not job_fields <= actual.keys() or (actual['JobCode'], actual['SetCode']) != (expected['JobCode'], expected['SetCode']): return False
                ignored |= job_fields
            return {k:v for k,v in actual.items() if k not in ignored} == {k:v for k,v in expected.items() if k not in ignored}
        try:
            ordered = sorted(elements, key=lambda r: tuple(int(n) for n in r['OutlineNumber'].split('.')))
        except ValueError: fail('ambiguous element order')
        if len({r['OutlineNumber'] for r in ordered}) != len(ordered): fail('ambiguous element order')
        # Conservative exact equality: unsupported or system-populated fields cannot
        # be silently ignored. A conflict can be reconciled by the owning workflow.
        if (existing == out[MEMBERS[0]] and versions == out[MEMBERS[1]] and
                len(ordered) == len(out[MEMBERS[2]]) and all(comparable_pair(a, b) for a, b in zip(ordered, out[MEMBERS[2]])) and
                not formats and base_translations(rows, name, '1', description)):
            return 'ALREADY_CONFIGURED', th, {m: [] for m in MEMBERS}, metadata
        fail('existing graph differs or cannot be compared exactly')
    # Fusion creates the initial version from the header. An explicit version
    # row triggers a different date-validation path for same-day validity.
    # Keep the expected version above for exact existing-state comparison, but
    # supply only the native header in the original create input.
    out[MEMBERS[1]] = []
    return ('VALIDATED' if op == 'validate' else 'PREPARED_CREATE_PENDING_JOB_SET' if job_set_name else 'PREPARED_CREATE_UNVERIFIED'), th, out, metadata

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', required=True, help='Normalized business JSON')
    parser.add_argument('--template', required=True); parser.add_argument('--baseline', required=True)
    parser.add_argument('--target', required=True); parser.add_argument('--output', help='New task-owned original input ZIP')
    parser.add_argument('--project-root', required=True, help='Active project workspace root')
    parser.add_argument('--reference-baseline', help='Independent completed pre-run reference export')
    parser.add_argument('--category-catalog', help='Completed owning expenditure categories task export')
    parser.add_argument('--reference-evidence', action='append', default=[], help='Original resolver evidence for a person or job; repeat as needed')
    parser.add_argument('--followup-request-output', help='New business-only staged Job Set request JSON under project artifacts')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        root = Path(args.project_root).resolve(strict=True)
        if root.parent != (ROOT / 'project').resolve() or root.name == '_template': fail('project must be an active direct project workspace')
        for folder in ('artifacts', 'exports'):
            if (root / folder).resolve(strict=True).parent != root: fail('project artifact or export directory escapes workspace')
        def beneath(path, parent):
            return Path(path).resolve().is_relative_to(parent.resolve())
        for source in [args.template, args.baseline] + ([args.reference_baseline] if args.reference_baseline else []) + ([args.category_catalog] if args.category_catalog else []):
            if not beneath(source, root / 'exports'): fail('source must be under project exports')
        if args.output and not beneath(args.output, root / 'artifacts'): fail('output must be under project artifacts')
        if args.followup_request_output and not beneath(args.followup_request_output, root / 'artifacts'): fail('followup must be under project artifacts')
        if any(not beneath(path, root / 'artifacts') for path in args.reference_evidence): fail('reference evidence must be under project artifacts')
        request = json.loads(Path(args.request).read_text(encoding='utf-8'))
        status, headers, rows, metadata = prepare(request, args.template, args.baseline, args.target, args.reference_baseline, args.category_catalog, args.reference_evidence)
        if not args.dry_run and status.startswith('PREPARED_'):
            if not args.output: fail('output required')
            target = Path(args.output)
            if target.exists() or target.is_symlink(): fail('output already exists')
            followup = None
            if status.endswith(('PENDING_JOB_SET', 'PENDING_FOLLOWUP')):
                if not args.followup_request_output: fail('pending followup requires followup request output')
                followup = Path(args.followup_request_output)
                if followup == target or followup.exists() or followup.is_symlink(): fail('followup output already exists or aliases output')
                children = request['requests'] if request['operation'] == 'bulk' else [request]
                emitted = {r['Name'] for r in rows[MEMBERS[0]]}
                pending = [{'operation':'update_job_set', 'TargetEnvironment':x['TargetEnvironment'], 'Name':x['Name'], 'JobSetName':x['JobSetName']} for x in children if x.get('operation') == 'create' and x.get('JobSetName') and x['Name'] in emitted]
                for item in request.get('followup_updates', []):
                    existing_item = next ( (x for x in pending if x['Name'] == item['Name']), None)
                    if existing_item:
                        if 'Description' in item: existing_item['Description'] = item['Description']; existing_item['operation'] = 'update'
                    else: pending.append(dict(item))
                followup_request = pending[0] if len(pending) == 1 else {'operation':'bulk', 'TargetEnvironment':args.target, 'requests':pending}
            # Exclusive creation prevents replacing a previous approved original input.
            import os
            if followup:
                with original_output(followup) as f: f.write(json.dumps(followup_request, indent=2).encode('utf-8'))
            with original_output(target) as raw, zipfile.ZipFile(raw, 'w', zipfile.ZIP_DEFLATED) as z:
                for m in MEMBERS:
                    buf = io.StringIO(newline=''); writer = csv.DictWriter(buf, fieldnames=headers[m], lineterminator='\n'); writer.writeheader(); writer.writerows(rows[m]); z.writestr(m, buf.getvalue().encode('utf-8'))
                z.writestr(META, metadata)
        print(json.dumps({'status': status, 'target': args.target, 'output': args.output if not args.dry_run and status.startswith('PREPARED_') else None, 'business_completion': False}))
    except (ValueError, OSError, KeyError, zipfile.BadZipFile, ET.ParseError, json.JSONDecodeError) as exc:
        parser.exit(2, 'Preparation blocked: ' + str(exc) + '\n')

if __name__ == '__main__': main()
