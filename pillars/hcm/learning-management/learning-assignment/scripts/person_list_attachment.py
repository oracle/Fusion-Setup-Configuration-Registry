#!/usr/bin/env python3
"""Prepare a Learning person-file audience from captured bytes, in memory.

No Fusion transport, source persistence, submission or approval lives here.
The resolver callback must be the workflow-selected Learning Audience reader.
Returned attachment content and identities are private; print only summary().
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
from person_file_content import prepare_inline_file, decode_inline_file
import profile_loader_keys as loader_keys


KINDS = frozenset({'person_id', 'person_number'})
OWNER_FAILURE_CLASSES = {'auth_authz': 'auth_authz', 'transport_environment': 'transport_environment',
                         'process_timeout': 'process_timeout', 'partial': 'input_validation',
                         'fusion_api': 'fusion_api', 'no_match': 'input_validation',
                         'ambiguous': 'input_validation', 'stale_selection': 'input_validation'}
# A local resource guard, not a Fusion upload-limit claim.
LOCAL_MAX_BYTES = 1024 * 1024
NUMBER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.#+-]*', re.ASCII)


class PersonListError(ValueError):
    def __init__(self, code, message, *, positions=()):
        self.issue = {'code': code, 'field': 'personAttachment', 'message': message}
        if positions:
            self.issue['positions'] = list(positions)
        super().__init__(message)


def _fail(code, message, **kwargs):
    raise PersonListError(code, message, **kwargs)


def _id(value):
    return (not isinstance(value, bool) and isinstance(value, (str, int))
            and str(value).isascii() and str(value).isdecimal()
            and len(str(value)) <= 18 and int(value) > 0)


def parse_person_list(content, identifier_kind, *, max_bytes=LOCAL_MAX_BYTES):
    """Accept one comma-separated row or one identifier per line, without headers.

    Preserve order, duplicates and leading zeroes. Reject a two-dimensional CSV
    rather than reproduce the server parser's cross-line concatenation behavior.
    No identifier value appears in an exception.
    """
    if identifier_kind not in KINDS:
        _fail('PERSON_LIST_IDENTIFIER_KIND', 'Select person_id or person_number explicitly.')
    if (not isinstance(content, bytes) or not content
            or type(max_bytes) is not int or max_bytes <= 0 or len(content) > max_bytes):
        _fail('PERSON_LIST_SIZE', 'Supply nonempty captured bytes within the local preparation limit.')
    try:
        text = content.decode('utf-8-sig')
    except UnicodeDecodeError:
        _fail('PERSON_LIST_ENCODING', 'Use UTF-8 text; spreadsheet and binary files are not person lists.')
    if (not text.isascii() or '"' in text or '\x00' in text
            or any(ord(c) < 32 and c not in '\r\n\t' for c in text)):
        _fail('PERSON_LIST_FORMAT', 'Use unquoted ASCII identifiers without headers or control characters.')
    lines = text.splitlines()
    if len(lines) > 1 and any(',' in line for line in lines):
        _fail('PERSON_LIST_FORMAT', 'Use one comma-separated row or one identifier per line, not a multi-column multi-line CSV.')
    values = [v.strip() for v in (lines[0].split(',') if len(lines) == 1 else lines)]
    invalid = [i for i, value in enumerate(values, 1)
               if not value or (not _id(value) if identifier_kind == 'person_id'
                                else not NUMBER.fullmatch(value))
               or value.lower() in {'personid', 'person_id', 'personnumber', 'person_number', 'learnernumber'}]
    if not values or invalid:
        _fail('PERSON_LIST_IDENTIFIER', 'Each position must contain a valid identifier of the selected kind; headers and empty entries are unsupported.', positions=invalid)
    return tuple(values)


def summary(content, identifier_kind):
    values = parse_person_list(content, identifier_kind)
    return {'status': 'parsed', 'identifier_kind': identifier_kind, 'entries': len(values),
            'unique_identifiers': len(set(values)), 'duplicate_entries': len(values) - len(set(values)),
            'source_bytes': len(content)}


def prepare_person_attachment(content, *, identifier_kind, resolve_person,
                              filename='person-list.txt', max_bytes=LOCAL_MAX_BYTES):
    """Resolve every source entry and return base64 FILE fields for Core capture.

    resolve_person receives {kind, value}, and returns the unchanged person_lookup
    result {status: resolved, person: {PersonId, PersonNumber, ...}}. Person-number
    inputs get the owner's fresh ID validation as well. Never fall back from a
    denied ID to a number search. Conversion stays within the file audience.
    """
    values = parse_person_list(content, identifier_kind, max_bytes=max_bytes)
    if (not isinstance(filename, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,199}', filename)
            or filename in {'.', '..'}):
        _fail('PERSON_LIST_FILENAME', 'Use a plain ASCII attachment basename without a path.')
    people, cache, errors, failure_classes = [], {}, [], {}
    for position, value in enumerate(values, 1):
        if value not in cache:
            try:
                result = resolve_person({'kind': identifier_kind, 'value': value})
                person = result['person']
                if (result.get('status') != 'resolved' or not _id(person.get('PersonId'))
                        or not isinstance(person.get('PersonNumber'), str)
                        or not NUMBER.fullmatch(person['PersonNumber'])):
                    raise ValueError()
                if identifier_kind == 'person_id':
                    if int(person['PersonId']) != int(value):
                        raise ValueError()
                else:
                    if person['PersonNumber'] != value:
                        raise ValueError()
                    fresh = resolve_person({'kind': 'person_id', 'value': str(person['PersonId'])})
                    if (fresh.get('status') != 'resolved'
                            or str(fresh['person']['PersonId']) != str(person['PersonId'])
                            or fresh['person'].get('PersonNumber') != value):
                        raise ValueError()
                cache[value] = (str(int(person['PersonId'])), person['PersonNumber'])
            except Exception as error:
                # Owner diagnostics remain private. A failed read never becomes
                # an absent learner, an alternate lookup or a partial upload.
                cache[value] = None
                failure_classes[value] = OWNER_FAILURE_CLASSES.get(getattr(error, 'code', None), 'input_validation')
        if cache[value] is None:
            errors.append(position)
        else:
            people.append(cache[value])
    if errors:
        error = PersonListError('PERSON_LIST_RESOLUTION', 'Resolve all positions uniquely in the selected Learning assignee scope; inspect owner diagnostics privately. No partial attachment was prepared.', positions=errors)
        error.issue['failures'] = [{'position': position, 'failure_class': failure_classes[values[position - 1]]}
                                   for position in errors]
        raise error
    number_to_id, id_to_number = {}, {}
    for person_id, number in people:
        if (number_to_id.get(number, person_id) != person_id
                or id_to_number.get(person_id, number) != number):
            _fail('PERSON_LIST_AMBIGUOUS', 'Person IDs and person numbers must have a consistent one-to-one mapping.')
        number_to_id[number], id_to_number[person_id] = person_id, number
    normalized = ('\n'.join(number for _, number in people) + '\n').encode('ascii')
    if len(normalized) > max_bytes:
        _fail('PERSON_LIST_SIZE', 'The prepared attachment exceeds the local preparation limit.')
    return {'attachment': prepare_inline_file(normalized, filename, max_bytes=max_bytes),
            'source_sha256': hashlib.sha256(content).hexdigest(),
            'content_sha256': hashlib.sha256(normalized).hexdigest(),
            'expected_people': tuple(people), 'conversion_required': normalized != content,
            'summary': {'identifier_kind': identifier_kind, 'entries': len(values),
                        'unique_people': len(id_to_number), 'duplicate_entries': len(values) - len(id_to_number),
                        'source_bytes': len(content), 'prepared_bytes': len(normalized)}}


def validate_create_key_mappings(schema, key_mappings):
    """Check optional qualified registration corroboration against current IDs.

    The selected workflow must establish source provenance and freshness. Core's
    public attribute projection does not expose INCLUDE_IN_PAYLOAD. Match raw
    mapping rows to the current component/attribute identities before accepting
    staging keys that must never become Learning entity IDs in a nested POST.
    profile_file_registration can normalize freshly observed exclusions onto
    current IDs under a retained, version-bound user deployment statement.
    Keep that explicit provenance; it is not independent API flag verification.
    Ordinary creates use validate_file_staging_key without requiring these rows.
    This pure check does not select a registration reader or authorize a change.
    """
    expected = (
        ('learningAssignmentProfileCriteria', 'assignmentProfileCriteriaId', 'LOCAL'),
        ('personAttachment', 'assignmentProfileCriteriaId', 'PARENT'),
    )
    required = {'VO_MAPPING_ID', 'VO_ATTRIBUTE_MAPPING_ID', 'VO_ATTRIBUTE_NAME',
                'REF_TYPE', 'INCLUDE_IN_PAYLOAD'}
    try:
        if (schema.discriminator != 'learningAssignmentProfiles'
                or schema.object_type != 'ADF_REST'
                or not isinstance(key_mappings, (list, tuple)) or not key_mappings
                or any(not isinstance(row, dict) or not required <= row.keys()
                       for row in key_mappings)):
            raise ValueError()
        identities = set()
        for section, name, reference_type in expected:
            component = schema.components[section]
            mapping_id = component['VoMappingId']
            attributes = [a for a in schema.attributes[section] if a['AttributeName'] == name]
            if (not _id(mapping_id) or len(attributes) != 1
                    or not _id(attributes[0]['AttrMapId'])
                    or attributes[0]['AttributeMapKeyReferenceType'] != reference_type):
                raise ValueError()
            attr_id = attributes[0]['AttrMapId']
            matches = [r for r in key_mappings
                       if str(r['VO_MAPPING_ID']) == str(mapping_id)
                       and r['VO_ATTRIBUTE_NAME'] == name]
            if (len(matches) != 1
                    or str(matches[0]['VO_ATTRIBUTE_MAPPING_ID']) != str(attr_id)
                    or matches[0]['REF_TYPE'] != reference_type
                    or matches[0]['INCLUDE_IN_PAYLOAD'] != 'N'
                    or str(attr_id) in identities):
                raise ValueError()
            identities.add(str(attr_id))
        if (str(schema.components[expected[0][0]]['VoMappingId'])
                == str(schema.components[expected[1][0]]['VoMappingId'])):
            raise ValueError()
    except (KeyError, AttributeError, TypeError, ValueError):
        _fail('LAP-PERSON-LIST-PAYLOAD-KEYS',
              'Require current target-matched registration rows proving both criterion linking fields '
              'have INCLUDE_IN_PAYLOAD=N. LOCAL/PARENT alone does not replace supplied IDs. '
              'Keep staging linkage and stop before upload until the registration contract is qualified.')
    return []


def validate_file_staging_key(schema, source_key, key_mappings=None):
    """Protect new FILE creates without machine-local success/deployment proof.

    Both links must be current text mappings. Never accept a numeric import ID,
    even with exclusion evidence: a stale deployment must fail rather than save
    that ID. Optional supplied flag evidence is checked, never silently ignored.
    """
    if not loader_keys.is_file_source_key(source_key):
        _fail('LAP-PERSON-LIST-STAGING-KEY',
              'Use a new nonnumeric FILE staging token; numeric source keys can collide with saved Learning IDs.')
    try:
        loader_keys.file_source_contract(schema)
    except ValueError as error:
        _fail('LAP-PERSON-LIST-PAYLOAD-KEYS' if str(error) == 'FILE_SOURCE_PAYLOAD_EXCLUSION_CONFLICT'
              else 'LAP-PERSON-LIST-LINKAGE',
              'Require current text LOCAL/PARENT FILE mappings of at least 17 characters and no included linking IDs.')
    if key_mappings is not None:
        validate_create_key_mappings(schema, key_mappings)
    return []


def reuse_create_key_mappings(schema, *, environment, origin, current_root,
                             registration, mapping_evidence, verification):
    """Reuse attributable mapping evidence from a successful FILE create.

    Inputs are actual retained project records plus a fresh Core schema/root
    read, not caller assertions about readiness. Public metadata omits the
    payload flags; that omission does not invalidate previously supplied rows
    corroborated by generated IDs and complete business readback. This only
    qualifies linkage, never the new business settings or execution approval.
    The workflow owns artifact provenance and read freshness; no I/O occurs here.
    """
    try:
        def timestamp(value):
            parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if parsed.utcoffset() is None:
                raise ValueError()
            return parsed

        if (not isinstance(environment, str) or not environment
                or not isinstance(origin, str) or not origin.startswith('https://')
                or any(record['environment'] != environment for record in
                       (registration, mapping_evidence, verification))
                or verification['origin'].rstrip('/') != origin.rstrip('/')
                or str(registration['business_object_id']) != str(schema.business_object_id)
                or str(current_root['BusinessObjectId']) != str(schema.business_object_id)
                or registration['object_type'] != schema.object_type
                or current_root['ObjectType'] != schema.object_type
                or current_root['BusObjFileDiscriminator'] != schema.discriminator
                or not schema.ucm_content_id
                or registration['template_id'] != schema.ucm_content_id
                or current_root['UcmContentId'] != schema.ucm_content_id
                or set(registration['sections']) != {s.discriminator for s in schema.sections}
                or not isinstance(mapping_evidence['provenance'], str)
                or not mapping_evidence['provenance'].strip()):
            raise ValueError()
        # A later deployment needs new evidence. The read timestamp alone is
        # not a deployment version, and a newer template is not a flag value.
        if not (timestamp(current_root['LastUpdateDate'])
                <= timestamp(registration['observed_at'])
                <= timestamp(mapping_evidence['received_at'])
                <= timestamp(verification['observed_at'])):
            raise ValueError()
        if schema.discriminator in schema.attributes:
            import profile_loader_keys
            contract = profile_loader_keys.profile_key_contract(schema)
            # Legacy FILE evidence did not bind the profile key. After a root
            # rekey, matching FILE mapping IDs alone cannot establish that the
            # old create/readback evidence covers the new parent contract.
            if (contract['root']['AttributeName'] == 'assignmentProfileNumber'
                    or registration.get('profile_key_contract') is not None):
                if any(record.get('profile_key_contract') != contract for record in
                       (registration, mapping_evidence, verification)):
                    raise ValueError()
        rows = mapping_evidence['rows']
        validate_create_key_mappings(schema, rows)
        for section, reference_type in (
                ('learningAssignmentProfileCriteria', 'LOCAL'),
                ('personAttachment', 'PARENT')):
            baseline = [r for r in registration['rows'] if r['component'] == section]
            current = schema.components[section]
            if (len(baseline) != 1
                    or baseline[0]['parent'] != current['ParentBusObjFileDiscriminator']):
                raise ValueError()
            bound = [r for r in rows if str(r['VO_MAPPING_ID']) == str(current['VoMappingId'])
                     and r['REF_TYPE'] == reference_type]
            if (len(bound) != 1 or any(str(baseline[0][key]) != str(bound[0][key])
                    for key in ('VO_MAPPING_ID', 'VO_ATTRIBUTE_MAPPING_ID',
                                'VO_ATTRIBUTE_NAME', 'REF_TYPE'))):
                raise ValueError()
            # Prefer any newly exposed flag over historical evidence.
            attribute = next(a for a in schema.attributes[section]
                             if a['AttributeName'] == 'assignmentProfileCriteriaId')
            for name in ('INCLUDE_IN_PAYLOAD', 'IncludeInPayload'):
                if name in attribute and attribute[name] != 'N':
                    raise ValueError()
        criterion, attachment = verification['criterion'], verification['attachment']
        staging_key = criterion.get('staging_key')
        # Compatibility with the existing verified-run report format. The
        # actual ID comparison remains mandatory; the boolean alone cannot pass.
        if staging_key is None and criterion.get('generated_id_differs_from_staging_key_1') is True:
            staging_key = '1'
        loader, learners = verification['loader'], verification['learners']
        if (not _id(verification['receipt']['RequestId'])
                or not verification['receipt']['ContentId']
                or not _id(verification['profile']['id'])
                or not _id(staging_key) or not _id(criterion['id'])
                or int(criterion['id']) == int(staging_key)
                or criterion['type'] != 'ORA_DEST_PERSON_FILE'
                or not _id(attachment['id']) or attachment['datatype'] != 'FILE'
                or attachment['parent_link_verified'] is not True
                or attachment['errors'] != 0
                or loader['status'] != 'succeeded' or loader['failed'] != 0
                or loader['loaded'] < 1 or loader['error_count'] != 0
                or learners['status'] != 'VERIFIED' or learners['complete'] is not True
                or learners['result_code'] != 0 or learners['errors']
                or learners['expected_people'] < 1
                or learners['verified_assignment_count'] != learners['expected_people']
                or learners['observed_records'] != learners['expected_people']
                or any(learners[key] != 0 for key in
                       ('missing_people', 'unexpected_records', 'duplicate_records', 'invalid_records'))):
            raise ValueError()
    except (KeyError, AttributeError, TypeError, ValueError, StopIteration):
        _fail('LAP-PERSON-LIST-QUALIFICATION',
              'Prior FILE evidence is incomplete, mismatched or superseded. Use current '
              'registration evidence; do not ask the assignment user to confirm technical flags.')
    return deepcopy(rows)


def validate_captured_attachment(criteria, attachments, prepared, *, schema=None, key_mappings=None):
    """Check actual Core-captured native rows against the reviewed preparation.

    This checks business content, not Core capture authenticity or authorization.
    Require current Core text mappings and nonnumeric source tokens. Optional
    supplied payload-key evidence is checked as well. The task runner passes
    exact session rows, never rereads disk.
    """
    if criteria.get('assignmentProfileCriteriaType') != 'ORA_DEST_PERSON_FILE':
        _fail('PERSON_LIST_TYPE', 'A file attachment requires ORA_DEST_PERSON_FILE.')
    if any(criteria.get(k) not in (None, '') for k in
           ('assignmentProfileCriteriaTypeId', 'assignmentProfileCriteriaTypeNumber', 'reportName')):
        _fail('PERSON_LIST_DESTINATION', 'The service generates the file destination; do not supply a person, report or destination identity.')
    if not isinstance(attachments, (list, tuple)) or len(attachments) != 1 or not isinstance(attachments[0], dict):
        _fail('PERSON_LIST_ATTACHMENT_COUNT', 'Bind exactly one captured attachment row to this file criterion.')
    row = attachments[0]
    if row.get('AttachedDocumentId') not in (None, ''):
        _fail('PERSON_LIST_GENERATED_ATTACHMENT_ID', 'Omit AttachedDocumentId on create; Fusion generates the attachment identity.')
    if criteria.get('RestAction') != 'POST' or row.get('RestAction') != 'POST':
        _fail('PERSON_LIST_CREATE_OPERATION', 'This person-file source prepares new criteria and attachments with POST; updates and deletion require separate qualification.')
    if (not loader_keys.is_file_source_key(criteria.get('assignmentProfileCriteriaId'))
            or str(row.get('assignmentProfileCriteriaId')) != str(criteria['assignmentProfileCriteriaId'])):
        _fail('LAP-PERSON-LIST-LINKAGE', 'The captured attachment parent must match the selected criterion source key exactly.')
    if not isinstance(prepared, dict) or not isinstance(prepared.get('attachment'), dict):
        _fail('PERSON_LIST_PREPARATION_REQUIRED', 'Retain the in-memory preparation and exact Core-captured attachment row.')
    try:
        content = decode_inline_file(row['FileContents'])
        expected = prepared['attachment']
        people = prepared['expected_people']
        if (row.get('DatatypeCode') != 'FILE' or not content
                or any(row.get(k) != expected.get(k) for k in ('DatatypeCode', 'FileName', 'FileContents'))
                or hashlib.sha256(content).hexdigest() != prepared.get('content_sha256')
                or parse_person_list(content, 'person_number') != tuple(p[1] for p in people)):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        _fail('PERSON_LIST_CAPTURE_MISMATCH', 'Captured FILE content must match the reviewed resolved person-number list exactly.')
    forbidden = {'Url', 'Uri', 'FileUrl', 'DmDocumentId', 'DmVersionNumber', 'AsyncTrackerId',
                 'UploadedText', 'UploadedFileName', 'UploadedFileLength', 'UploadedFileContentType'}
    if any(row.get(k) not in (None, '') for k in forbidden):
        _fail('PERSON_LIST_ATTACHMENT_FIELDS', 'Do not mix file bytes with remote references, trackers or response-only upload fields.')
    validate_file_staging_key(schema, criteria['assignmentProfileCriteriaId'], key_mappings)
    return []


def build_create_population(profile, prepared, *, schema, username, criteria_source_key=None,
                            key_mappings=None, attachment_source_key=None):
    """Build native sections with staging-only LOCAL/PARENT linkage.

    These are source keys, never generated server IDs or the file-destination ID.
    Use a nonnumeric staging token with the current text mappings. If registration
    mistakenly includes it in Learning's numeric ID field, creation fails instead
    of saving a caller-allocated identity. Obtain schema through Core's declared
    metadata step. Return data only; Core owns
    workbook generation, capture, approval and execution.
    """
    root, child, attachment = ('learningAssignmentProfiles', 'learningAssignmentProfileCriteria', 'personAttachment')
    try:
        sections = schema.sections_by_discriminator
        attrs = {name: {a['AttributeName']: a for a in schema.attributes[name]}
                 for name in (child, attachment)}
        if (schema.discriminator != root or schema.object_type != 'ADF_REST'
                or schema.components[child]['ParentBusObjFileDiscriminator'] != root
                or schema.components[attachment]['ParentBusObjFileDiscriminator'] != child
                or attrs[child]['assignmentProfileCriteriaId']['AttributeMapKeyReferenceType'] != 'LOCAL'
                or attrs[attachment]['AttachedDocumentId']['AttributeMapKeyReferenceType'] != 'LOCAL'
                or attrs[attachment]['assignmentProfileCriteriaId']['AttributeMapKeyReferenceType'] != 'PARENT'):
            raise ValueError()
        if root in schema.attributes:
            import profile_loader_keys
            profile_loader_keys.parent_key(schema, child)
        if attachment_source_key not in (None, ''):
            _fail('PERSON_LIST_GENERATED_ATTACHMENT_ID', 'Do not allocate an attachment source ID for this leaf create; omit it and let Fusion generate AttachedDocumentId.')
        if criteria_source_key is None:
            criteria_source_key = loader_keys.new_file_source_key(schema)
        validate_file_staging_key(schema, criteria_source_key, key_mappings)
        if (not isinstance(username, str) or not username.strip()
                or any(c in username for c in '\r\n\x00')):
            _fail('PERSON_LIST_SOURCE_KEYS', 'Supply valid local staging keys and the selected current principal username.')
        if (not isinstance(profile, dict) or not isinstance(profile.get('AssignmentProfileImportKey'), str)
                or not profile['AssignmentProfileImportKey'].strip()
                or profile.get('RestAction', 'POST') != 'POST'):
            _fail('PERSON_LIST_PROFILE_CREATE', 'Supply one new profile with its exact current import key and POST operation.')
        population = {
            root: [dict(profile, RestAction='POST')],
            child: [{'RestAction': 'POST', 'AssignmentProfileImportKey': profile['AssignmentProfileImportKey'],
                     'assignmentProfileCriteriaId': str(criteria_source_key),
                     'assignmentProfileCriteriaType': 'ORA_DEST_PERSON_FILE'}],
            attachment: [dict(prepared['attachment'], RestAction='POST',
                              assignmentProfileCriteriaId=str(criteria_source_key), UserName=username)]}
        for name, rows in population.items():
            if not set(rows[0]).issubset(sections[name].attribute_names):
                raise ValueError()
        validate_captured_attachment(population[child][0], population[attachment], prepared,
                                     schema=schema, key_mappings=key_mappings)
        return population
    except PersonListError:
        raise
    except (KeyError, AttributeError, TypeError, ValueError):
        _fail('LAP-PERSON-LIST-LINKAGE', 'Current Core schema must expose exact native sections, fields and LOCAL/PARENT create keys; no substitute keys or root-only source was prepared.')


def reconcile_assignments(prepared, records, *, profile_id, learning_item_id,
                          assignment_type, complete):
    """Reconcile a fully paged profile-record collection without exposing people.

    The caller first verifies the profile, file criterion, attachment linkage and
    current processing/business-completion evidence separately. Loader success
    alone does not call this, and a missing job ID is not an invented receipt.
    """
    expected = {person_id for person_id, _ in prepared['expected_people']}
    if (complete is not True or not _id(profile_id) or not _id(learning_item_id)
            or assignment_type not in {'ORA_REQUIRE_ASSIGNMENT', 'ORA_JOIN_ASSIGNMENT'}
            or not isinstance(records, (list, tuple))):
        _fail('PERSON_LIST_READBACK', 'Require complete current readback and exact profile, item and assignment type.')
    seen, record_ids, rejected, unexpected, duplicates = set(), set(), 0, 0, 0
    succeeded, failed, pending, errors = 0, 0, 0, []
    for row in records:
        if not isinstance(row, dict) or not _id(row.get('assignedToId')):
            _fail('PERSON_LIST_READBACK', 'Assignment readback contains an invalid learner identity.')
        person_id = str(int(row['assignedToId']))
        record_id = str(row.get('assignmentRecordId'))
        if person_id in seen or record_id in record_ids:
            duplicates += 1
        record_ids.add(record_id)
        if person_id not in expected:
            unexpected += 1
        else:
            seen.add(person_id)
        identity_matches = (str(row.get('assignmentProfileId')) == str(profile_id)
                            and str(row.get('learningItemId')) == str(learning_item_id)
                            and _id(row.get('assignmentRecordId')) and person_id in expected)
        is_error = (row.get('assignmentStatus') == 'ORA_ASSN_REC_ERRORED'
                    and row.get('assignmentProcessingStatus') == 'ORA_ERROR')
        if not identity_matches or row.get('assignmentType') not in (
                (None, '', assignment_type, 'ORA_ERROR_ASSIGNMENT') if is_error else (assignment_type,)):
            rejected += 1
        elif is_error:
            failed += 1
            duplicate = row.get('reasonCodeMeaning') == 'Duplicate assignment'
            errors.append({'code': 'ASSIGNMENT_DUPLICATE' if duplicate else 'ASSIGNMENT_PROCESSING_ERROR',
                           'message': 'Duplicate assignment' if duplicate else 'Fusion reported an assignment processing error; inspect the reason privately.',
                           'source_positions': [i for i, (key, _) in enumerate(prepared['expected_people'], 1)
                                                if key == person_id]})
        elif (row.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE'
              and row.get('assignmentProcessingStatus') == 'ORA_CREATED'):
            try:
                if assignment_type == 'ORA_REQUIRE_ASSIGNMENT':
                    due = str(row.get('assignmentDueDate'))
                    date.fromisoformat(due) if len(due) == 10 else datetime.fromisoformat(due.replace('Z', '+00:00'))
                succeeded += 1
            except ValueError:
                rejected += 1
        else:
            pending += 1
    missing = len(expected - seen)
    verified = bool(expected) and not (missing or rejected or unexpected or duplicates or pending)
    status = ('PARTIAL_SUCCESS' if succeeded else 'FAILED') if verified and failed else 'VERIFIED' if verified else 'UNVERIFIED'
    return {'status': status, 'verification_status': 'verified' if verified else 'unverified',
            'business_status': 'partial_success' if status == 'PARTIAL_SUCCESS' else 'failed' if status == 'FAILED' else 'succeeded' if status == 'VERIFIED' else 'unverified',
            'complete': complete, 'verified_assignment_count': succeeded,
            'future_processing_verified': False,
            'assignment_error_count': failed, 'pending_records': pending, 'errors': errors,
            'result_code': 0 if status == 'VERIFIED' else 1,
            'expected_people': len(expected),
            'observed_records': len(records), 'missing_people': missing,
            'unexpected_records': unexpected, 'duplicate_records': duplicates,
            'invalid_records': rejected}


class CapturedPersonFile:
    """Private in-memory audience baseline spanning capture, load and readback.

    Keep this object in the attached host until business readback finishes, not
    just until load initiation. It has no serializer and performs no file reads.
    """
    def __init__(self, prepared):
        self._prepared = deepcopy(prepared)
        self._captured = False

    def bind_capture(self, criteria, attachments, *, schema=None, key_mappings=None):
        if self._prepared is None:
            _fail('PERSON_LIST_CONTEXT_CLOSED', 'A released audience context cannot be reused.')
        self._captured = False
        validate_captured_attachment(criteria, attachments, self._prepared,
                                     schema=schema, key_mappings=key_mappings)
        self._captured = True

    def reconcile(self, records, **scope):
        if self._prepared is None or not self._captured:
            _fail('PERSON_LIST_CAPTURE_REQUIRED', 'Retain and bind the original preparation to Core capture before readback.')
        return reconcile_assignments(self._prepared, records, **scope)

    def close(self):
        self._prepared = None
        self._captured = False


def main():
    parser = argparse.ArgumentParser(description='Inspect a Learning person list locally; print counts only. Never submits or prints identifiers.')
    parser.add_argument('source', type=Path)
    parser.add_argument('--identifier-kind', required=True, choices=sorted(KINDS))
    parser.add_argument('--dry-run', action='store_true', help='Explicit local-only inspection (also the default).')
    args = parser.parse_args()
    try:
        if args.source.is_symlink() or not args.source.is_file():
            _fail('PERSON_LIST_SOURCE', 'Supply a regular, non-symlink source file.')
        with args.source.open('rb') as stream:
            content = stream.read(LOCAL_MAX_BYTES + 1)
        print(json.dumps(summary(content, args.identifier_kind)))
        return 0
    except PersonListError as error:
        print(json.dumps({'status': 'blocked', 'errors': [error.issue]}))
        return 2
    except OSError:
        print(json.dumps({'status': 'blocked', 'errors': [{'code': 'PERSON_LIST_SOURCE', 'message': 'Source is unavailable; no data was prepared.'}]}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
