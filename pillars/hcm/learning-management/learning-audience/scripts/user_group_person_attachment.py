"""Native participant list preparation using live Core metadata; no I/O or writes.

The existing Audience resolver owns identity validation. Local criterion keys
link rules to files; Fusion generates attachment identities on creation.
"""
import base64
import copy
import hashlib

TYPES = {'ORA_PERSON_LIST': 'person_number', 'ORA_PERSON_EMAIL_LIST': 'email'}


def attachment_section(schema):
    if schema.discriminator != 'learningOrganizations':
        raise ValueError('Require the current learningOrganizations Core schema.')
    candidates = [name for name, c in schema.components.items()
                  if isinstance(c, dict) and name in schema.sections_by_discriminator
                  and c.get('ParentBusObjFileDiscriminator') == 'participantCriteria'
                  and {'AttachedDocumentId', 'criteriaId', 'DatatypeCode', 'FileName',
                       'FileContents', 'RestAction'}.issubset(
                           schema.sections_by_discriminator[name].attribute_names)]
    if len(candidates) != 1:
        raise ValueError('Require exactly one enabled participant person-list attachment component in the live template.')
    name = candidates[0]
    for section, field, reference in [('participantCriteria', 'criteriaId', 'LOCAL'),
                                      (name, 'AttachedDocumentId', 'LOCAL'),
                                      (name, 'criteriaId', 'PARENT')]:
        attrs = [a for a in schema.attributes.get(section, []) if a.get('AttributeName') == field]
        if len(attrs) != 1 or attrs[0].get('AttributeMapKeyReferenceType') != reference:
            raise ValueError('Native person attachments require current LOCAL/PARENT criterion and attachment source-key mappings.')
    for section in ('participantCriteria', name):
        if schema.components.get(section, {}).get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
            raise ValueError('The live template does not enable criterion/attachment create.')
    return name


def prepare_children(intake, resolved_members, *, target, schema, username=None):
    """Preserve one native list rule/file per original list row after resolution.

    Works for new criteria on new or existing groups, retaining group ownership.
    TXT/CSV/XLSX inputs are normalized to headerless UTF-8 text, one value per
    line. Both inline and file inputs follow this same path. Missing deployment
    metadata blocks; there is no silent conversion to individual Person rules.
    """
    from user_group_validation import prepare_intake_children
    checked = prepare_intake_children(intake, resolved_members, target=target)
    lists = {}
    for member in intake['members']:
        provenance = member.get('provenance', {})
        code = provenance.get('list_source_type')
        if code not in TYPES:
            continue
        if member['role'] != 'participantCriteria' or member['person'].get('kind') != TYPES[code]:
            raise ValueError('Person-list selection and entry identity kind must agree.')
        key = (member['parent_ref'], provenance.get('workbook_sha256'),
               provenance.get('sheet'), provenance.get('row'))
        if not key[1] or not key[2] or type(key[3]) is not int:
            raise ValueError('Retain the exact workbook/sheet/row identity for each list.')
        lists.setdefault(key, []).append(member)
    if not lists:
        return checked
    section = attachment_section(schema)
    # Retain the optional argument for existing callers; UserName is service-owned
    # and must never be serialized, even when present/mandatory in a template.
    replaced = {m['row_ref'] for entries in lists.values() for m in entries}
    children = [copy.deepcopy(c) for c in checked['children'] if c['row_ref'] not in replaced]
    summaries = []
    for index, (key, entries) in enumerate(lists.items(), 1):
        entries.sort(key=lambda m: m['provenance']['entry_index'])
        if [m['provenance']['entry_index'] for m in entries] != list(range(1, len(entries) + 1)):
            raise ValueError('List positions must be complete, unique and contiguous.')
        codes = {m['provenance']['list_source_type'] for m in entries}
        if len(codes) != 1:
            raise ValueError('One source row must select exactly one list method.')
        code = codes.pop()
        content = ('\n'.join(m['person']['value'] for m in entries) + '\n').encode('utf-8')
        criterion_key = str(index)
        ref = entries[0]['row_ref'] + '-native-list'
        children.append({'row_ref': ref, 'parent_ref': key[0], 'section': 'participantCriteria',
                         'values': {'RestAction': 'POST', 'sourceType': code, 'criteriaId': criterion_key}})
        values = {'RestAction': 'POST', 'criteriaId': criterion_key, 'DatatypeCode': 'FILE',
                  'FileName': f'participant-list-{index:04d}.txt',
                  'FileContents': base64.b64encode(content).decode('ascii')}
        children.append({'row_ref': ref + '-attachment', 'parent_ref': key[0],
                         'section': section, 'values': values})
        summaries.append({'row_ref': ref, 'parent_ref': key[0], 'sourceType': code,
                          'entries': len(entries), 'content_sha256': hashlib.sha256(content).hexdigest(),
                          'source_refs': [m['row_ref'] for m in entries]})
    validate_children(children, schema)
    return {**checked, 'children': children, 'person_list_attachments': summaries,
            'criterion_count': sum(c['section'] in ('managerCriteria', 'participantCriteria') for c in children),
            'attachment_count': len(lists)}


def validate_children(children, schema, *, deferred_bindings=None, target=None):
    """Reject orphan/cross-group/extra attachments and unbound native list rules."""
    criteria = [c for c in children if c['section'] == 'participantCriteria'
                and c['values'].get('sourceType') in TYPES]
    extras = [c for c in children if c['section'] not in ('managerCriteria', 'participantCriteria')]
    if not criteria and not extras:
        return set()
    section = attachment_section(schema)
    if any(c['section'] != section for c in extras) or len(extras) != len(criteria):
        raise ValueError('Bind exactly one person attachment to each native participant list rule.')
    used = set()
    for criterion in criteria:
        row = criterion['values']
        key = row.get('criteriaId')
        identity = (criterion['parent_ref'], key)
        if (not isinstance(key, str) or not key.isdecimal() or not 0 < int(key) < 10**18
                or identity in used or row.get('RestAction') != 'POST'
                or any(row.get(f) not in (None, '') for f in ('sourceId', 'reportName'))):
            raise ValueError('New list criteria require distinct local keys, POST and no fabricated sourceId/reportName.')
        used.add(identity)
        matches = [c for c in extras if c['parent_ref'] == criterion['parent_ref']
                   and c['values'].get('criteriaId') == key]
        if len(matches) != 1:
            raise ValueError('Attachment must reference its exact owning participant criterion and group.')
        a = matches[0]['values']
        if (a.get('RestAction') != 'POST' or a.get('DatatypeCode') != 'FILE'
                or a.get('AttachedDocumentId') not in (None, '')
                or set(a) - {'RestAction', 'AttachedDocumentId', 'criteriaId', 'DatatypeCode', 'FileName', 'FileContents', 'AsyncTrackerId'}):
            raise ValueError('Use only native FILE create fields; omit Fusion-generated AttachedDocumentId.')
        filename = a.get('FileName')
        if not isinstance(filename, str) or not filename.endswith('.txt') or '/' in filename or '\\' in filename:
            raise ValueError('Require a plain prepared TXT attachment basename.')
        if a.get('AsyncTrackerId'):
            from user_group_deferred_attachment import verify_binding
            binding = (deferred_bindings or {}).get(matches[0]['row_ref'])
            if (not binding or not target or a.get('FileContents')
                    or verify_binding(binding, target=target) != a['AsyncTrackerId']
                    or binding['file']['filename'] != filename):
                raise ValueError('Require the exact verified receipt for this tracker-only attachment.')
        else:
            try:
                content = base64.b64decode(a['FileContents'], validate=True)
                if not content or len(content) > 10 * 1024 * 1024:
                    raise ValueError()
                lines = content.decode('utf-8').splitlines()
                from person_resolution import normalize_reference
                if not lines or len(lines) > 10000:
                    raise ValueError()
                for line in lines:
                    if normalize_reference({'kind': TYPES[row['sourceType']], 'value': line})['value'] != line:
                        raise ValueError()
            except (ValueError, KeyError, TypeError, UnicodeError) as error:
                raise ValueError('Prepared attachment must contain only valid headerless values for its selected list method.') from error
        for c in (criterion, matches[0]):
            if set(c['values']) - set(schema.sections_by_discriminator[c['section']].attribute_names):
                raise ValueError('Prepared fields are absent from the current Core template.')
    expected_bindings = {c['row_ref'] for c in extras if c['values'].get('AsyncTrackerId')}
    if set(deferred_bindings or {}) != expected_bindings:
        raise ValueError('Deferred receipts must cover exactly the tracker-only attachments.')
    return {section}


def validate_capture(prepared, captured_sections, schema):
    """Compare actual Core-captured list/FILE rows with retained private preparation.

    Core owns capture authenticity and approval; this compares business content.
    Root/import-key and title enrichment is checked by the existing group owner.
    """
    section = attachment_section(schema)
    expected = [c for c in prepared['children'] if c['section'] == section
                or c['section'] == 'participantCriteria' and c['values'].get('sourceType') in TYPES]
    captured = []
    for name in ('participantCriteria', section):
        rows = captured_sections.get(name, [])
        if not isinstance(rows, (list, tuple)):
            raise ValueError('Require the exact in-memory Core capture rows.')
        for row in rows:
            if name == section or row.get('sourceType') in TYPES:
                captured.append((name, row))
    if len(captured) != len(expected):
        raise ValueError('Captured native rule/attachment counts differ from the reviewed proposal.')
    remaining = list(captured)
    for child in expected:
        matches = [(i, row) for i, (name, row) in enumerate(remaining)
                   if name == child['section'] and all(row.get(k) == v for k, v in child['values'].items())]
        if len(matches) != 1:
            raise ValueError('Captured list selection, source linkage or file bytes differ from preparation.')
        i, row = matches[0]
        if child['section'] == section and row.get('AttachedDocumentId') not in (None, ''):
            raise ValueError('Captured new attachment must omit Fusion-generated AttachedDocumentId.')
        if (child['values'].get('AsyncTrackerId') and row.get('FileContents')
                or child['values'].get('FileContents') and row.get('AsyncTrackerId')):
            raise ValueError('Do not mix inline bytes and a verified deferred tracker.')
        if any(row.get(k) not in (None, '') for k in ('sourceId', 'reportName', 'UserName', 'Url', 'Uri', 'FileUrl', 'DmDocumentId')):
            raise ValueError('Captured native list contains a foreign destination or remote file reference.')
        remaining.pop(i)
    return {'status': 'capture_matched', 'native_list_count': len(expected) // 2,
            'submission_approved': False}
