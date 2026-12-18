#!/usr/bin/env python3
"""Plan complete mappings and prepare one native package from owner exports.

This task-local helper performs no network, authentication, approval or loading.
The caller establishes snapshot authority and freshness through the skill workflow.
"""
import argparse
import csv
import hashlib
import io
import json
import os
from contextlib import ExitStack
from datetime import date, datetime
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

TASK = 'PJF_MANAGE_JOB_MAPPINGS'
MEMBER = 'PJF_JOB_MAPPING.csv'
METADATA = 'ASM_SETUP_CSV_METADATA.xml'
HEADER = ('JobCode', 'SetCode3', 'EffectiveStartDate', 'EffectiveEndDate', 'SetCode',
          'JobCode1', 'EffectiveStartDate1', 'EffectiveEndDate1', 'SetCode4', 'SetCode1',
          'JobCode2', 'EffectiveStartDate2', 'EffectiveEndDate2', 'SetCode5', 'SetCode2',
          'SysEffectiveDate')
FIELDS = ('from_job_set', 'intermediate_job_set', 'to_job_set',
          'from_job', 'intermediate_job', 'to_job')
ROLES = ('from', 'intermediate', 'to')
KEY = ('JobCode', 'SetCode', 'SetCode2', 'SetCode1')
IDENTITY = ('JobId', 'JobCode', 'SetId', 'SetCode')
DIRECTORY_BOUND_OUTPUT = (all(hasattr(os, flag) for flag in ('O_DIRECTORY', 'O_NOFOLLOW'))
                          and os.open in os.supports_dir_fd
                          and os.stat in os.supports_dir_fd
                          and os.stat in os.supports_follow_symlinks)


class ContractError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class NativeMetadataBuilder(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ContractError('NATIVE_SHAPE', 'Unsupported metadata declaration.')


def day(value):
    if not isinstance(value, str):
        raise ValueError('A calendar date is required')
    result = date.fromisoformat(value.replace('/', '-'))
    if value not in (result.isoformat(), result.strftime('%Y/%m/%d')):
        raise ValueError('Use YYYY-MM-DD or native YYYY/MM/DD')
    return result


def native_day(value):
    return day(value).strftime('%Y/%m/%d')


def key(row):
    return tuple(row[field] for field in KEY)


def normalized(row):
    return {field: row[field] for field in HEADER if field != 'SysEffectiveDate'}


def resolve_jobs(record, jobs, as_of, issue):
    resolved = {}
    for role in ROLES:
        chosen_set = record[role + '_job_set'].strip()
        chosen_job = record[role + '_job'].strip()
        try:
            candidates = [j for j in jobs if chosen_set in (j['SetCode'], j['SetName'])]
            exact_codes = [j for j in candidates if j['JobCode'] == chosen_job]
            candidates = exact_codes or [j for j in candidates if j['JobName'] == chosen_job]
            for candidate in candidates:
                if any(candidate[field] is None or candidate[field] == '' for field in IDENTITY):
                    raise ContractError('LOOKUP_INCOMPLETE', 'A matched job identity is incomplete.')
                if day(candidate['EffectiveStartDate']) > day(candidate['EffectiveEndDate']):
                    raise ContractError('LOOKUP_INCOMPLETE', 'A matched job version has contradictory dates.')
            versions = [j for j in candidates if day(j['EffectiveStartDate']) <= as_of <= day(j['EffectiveEndDate'])]
            distinct = {tuple(j[field] for field in IDENTITY): j for j in versions}
            for identity in distinct:
                values = {json.dumps(j, sort_keys=True) for j in versions if tuple(j[f] for f in IDENTITY) == identity}
                if len(values) != 1:
                    raise ContractError('LOOKUP_INCOMPLETE', 'Current versions of the same job contradict each other.')
        except (KeyError, TypeError, ValueError) as error:
            issue(getattr(error, 'code', 'LOOKUP_INCOMPLETE'), 'The job identity, status or effective dates are incomplete or contradictory.', [role + '_job'])
            continue
        if not candidates:
            issue('REFERENCE_NOT_FOUND', 'No exact job and set match was found in the verified scope.', [role + '_job', role + '_job_set'])
        elif not distinct:
            issue('REFERENCE_INELIGIBLE', 'The matched job has no version in the verified current effective context.', [role + '_job'])
        elif len(distinct) != 1:
            issue('REFERENCE_AMBIGUOUS', 'More than one distinct current job matches the selected job and set.', [role + '_job', role + '_job_set'])
        else:
            job = next(iter(distinct.values()))
            if job.get('ActiveStatus') not in ('A', 'I'):
                issue('VERIFICATION_UNAVAILABLE', 'The matched job active status is unverified.', [role + '_job'])
            elif job['ActiveStatus'] != 'A':
                issue('REFERENCE_INELIGIBLE', 'The matched job is inactive.', [role + '_job'])
            else:
                resolved[role] = job
    return resolved


def plan_one(request, snapshot):
    if not isinstance(request, dict) or not isinstance(snapshot, dict):
        raise ContractError('INPUT_FORMAT', 'The request and current evidence must be JSON objects.')
    result = {'task_code': TASK, 'environment': request.get('environment'),
              'status': 'BLOCKED', 'execution_status': 'NOT_SUBMITTED',
              'payload_prepared': False, 'errors': [], 'not_assessed': []}

    def issue(code, message, fields=(), owner='Implementation owner'):
        result['errors'].append({'code': 'MJM.' + code, 'message': message,
                                 'fields': list(fields), 'owner': owner})

    if set(request) - {'environment', 'operation', 'records'}:
        issue('SCOPE_HELD', 'The request contains fields outside the complete create/update contract.')
    operation = request.get('operation')
    updating = operation == 'update'
    if operation not in ('create', 'update'):
        issue('SCOPE_HELD', 'Only explicit create or immutable-key update is supported.')
    records = request.get('records')
    if not isinstance(records, list) or len(records) != 1 or not isinstance(records[0], dict):
        issue('SCOPE_HELD', 'Provide exactly one mapping; the selected request is held as a whole.')
        return result
    record = records[0]
    choices = record
    identity_fields = ('from_job_set', 'intermediate_job_set', 'to_job_set', 'from_job')
    if updating:
        if set(record) - set(identity_fields) - {'expected_current', 'changes'}:
            issue('SCOPE_HELD', 'Update identity is immutable; provide only identity, expected_current and changes.')
        for group in ('expected_current', 'changes'):
            values = record.get(group)
            pair = {'intermediate_job', 'to_job'}
            if isinstance(values, dict) and set(values) - pair:
                issue('SCOPE_HELD', 'Only Intermediate and To choices belong in ' + group + '; identity and additional attributes are unsupported.', [group])
            if not isinstance(values, dict) or pair - set(values):
                issue('MISSING_BUSINESS_INPUT', 'Supply both Intermediate and To choices in ' + group + '; blank clearing and identity changes are unsupported.', [group], 'Requester')
            elif any(not isinstance(values[f], str) or not values[f].strip() for f in pair):
                issue('MISSING_BUSINESS_INPUT', 'Supply nonblank Intermediate and To choices in ' + group + '.', [group], 'Requester')
        if isinstance(record.get('changes'), dict):
            choices = {**record, **record['changes']}
    elif set(record) - set(FIELDS):
        issue('SCOPE_HELD', 'Additional mapping attributes are outside the reviewed contract.')
    required = identity_fields if updating else FIELDS
    missing = [field for field in required if not isinstance(record.get(field), str) or not record[field].strip()]
    if missing:
        issue('MISSING_BUSINESS_INPUT', 'Provide the missing job or job set.', missing, 'Requester')
    if not request.get('environment') or request['environment'] != snapshot.get('environment'):
        issue('CONTEXT_MISMATCH', 'The request and current evidence must identify the same target.')
    if snapshot.get('task_code') != TASK:
        issue('CONTEXT_MISMATCH', 'Current evidence belongs to a different setup task.')
    state = snapshot.get('reference_status')
    if state != 'verified':
        issue('LOOKUP_UNAVAILABLE' if state == 'unavailable' else 'LOOKUP_INCOMPLETE',
              'The current job reference read is unavailable or incomplete.', FIELDS)
        result['not_assessed'].extend(['job_identity', 'job_eligibility', 'mapping_match', 'target_consistency'])
    if snapshot.get('mapping_status') != 'verified':
        issue('LOOKUP_UNAVAILABLE' if snapshot.get('mapping_status') == 'unavailable' else 'LOOKUP_INCOMPLETE',
              'The complete current mapping export is unavailable or incomplete.', FIELDS)
        result['not_assessed'].extend(['mapping_match', 'target_consistency', 'preservation'])
    if result['errors']:
        result['not_assessed'] = sorted(set(result['not_assessed']))
        return result
    try:
        as_of = day(snapshot['as_of_date'])
    except (ValueError, KeyError, TypeError):
        issue('VERIFICATION_UNAVAILABLE', 'The current target job effective context is not established.', FIELDS)
        return result
    resolved = {}
    jobs = snapshot.get('jobs')
    if not isinstance(jobs, list) or not isinstance(snapshot.get('mappings'), list):
        issue('LOOKUP_INCOMPLETE', 'The authoritative reference or mapping collection is missing.', FIELDS)
        return result
    resolved = resolve_jobs(choices, jobs, as_of, issue)
    if result['errors']:
        result['not_assessed'] = ['mapping_match', 'target_consistency']
        return result
    if len({resolved[role]['SetId'] for role in ROLES}) != 3:
        issue('DISTINCT_SETS', 'Select three distinct job sets.', [role + '_job_set' for role in ROLES])
        return result
    baseline = snapshot['mappings']
    try:
        if any(set(row) != set(HEADER) or any(not isinstance(row[f], str) or not row[f] for f in HEADER) for row in baseline):
            raise ValueError('Incomplete native row')
        for row in baseline:
            if (row['SetCode3'], row['SetCode4'], row['SetCode5']) != (row['SetCode'], row['SetCode1'], row['SetCode2']):
                raise ValueError('Conflicting job and mapping sets')
        if len({key(row) for row in baseline}) != len(baseline):
            raise ValueError('Duplicate key')
    except (KeyError, TypeError, ValueError):
        issue('LOOKUP_INCOMPLETE', 'The complete mapping baseline contains incomplete, inconsistent or duplicate keys.')
        return result
    source, intermediate, target = (resolved[role] for role in ROLES)
    mapping_key = (source['JobCode'], source['SetCode'], intermediate['SetCode'], target['SetCode'])
    matches = [row for row in baseline if key(row) == mapping_key]
    original = matches[0] if matches else None
    if updating:
        if original is None:
            issue('UPDATE_TARGET_NOT_FOUND', 'An update requires exactly one existing mapping; it cannot create a missing key.')
            return result
        def expected_issue(code, message, fields=(), owner='Implementation owner'):
            issue(code, message, ['expected_current.' + f for f in fields], owner)
        expected = resolve_jobs({**choices, **record['expected_current']}, jobs, as_of, expected_issue)
        if result['errors']:
            return result
        if (expected['intermediate']['JobCode'], expected['to']['JobCode']) != (original['JobCode2'], original['JobCode1']):
            issue('STALE_UPDATE', 'The current saved mapping differs from expected_current; refresh and review the edit before preparing.')
            return result
    if original:
        if original['JobCode2'] == intermediate['JobCode'] and original['JobCode1'] == target['JobCode']:
            result.update(status='ALREADY_MATCHES', resolved=resolved)
            if updating:
                result['original_native_row'] = dict(original)
            return result
        if not updating:
            issue('EXISTING_KEY_HELD', 'This From Job and set combination already has a different saved mapping.')
            return result
    shared = [row for row in baseline if (row['SetCode'], row['SetCode2'], row['SetCode1'], row['JobCode2']) ==
              (source['SetCode'], intermediate['SetCode'], target['SetCode'], intermediate['JobCode'])]
    # Native import checks the saved destination before applying any batch row.
    # Exclude only this same existing key, never other requested update rows.
    peers = [row for row in shared if not updating or key(row) != mapping_key]
    if any(row['JobCode1'] != target['JobCode'] for row in peers):
        issue('SHARED_TARGET_CONFLICT', 'The selected Intermediate Job already uses a different To Job in this set combination.', ['to_job'])
    if any((row['JobCode'], row['SetCode'], row['SetCode1']) ==
           (source['JobCode'], source['SetCode'], target['SetCode'])
           and row['SetCode2'] != intermediate['SetCode']
           and row['JobCode1'] != target['JobCode'] for row in baseline):
        issue('CROSS_TRIPLE_HELD', 'Another Intermediate Job Set already maps this From Job to a different To Job in the selected To Job Set.')
    context = snapshot.get('native_context') or {}
    if not isinstance(context, dict):
        context = {}
    if context.get('verified') is not True or not isinstance(context.get('sys_effective_date'), str):
        issue('NATIVE_CONTEXT_UNVERIFIED', 'The native package date context has not been established; creation is held.')
    else:
        try:
            native_day(context['sys_effective_date'])
        except ValueError:
            issue('NATIVE_CONTEXT_UNVERIFIED', 'The native package date context is not a valid calendar date.')
    if result['errors']:
        return result
    row = dict(zip(HEADER, (
        source['JobCode'], source['SetCode'], native_day(source['EffectiveStartDate']), native_day(source['EffectiveEndDate']), source['SetCode'],
        target['JobCode'], native_day(target['EffectiveStartDate']), native_day(target['EffectiveEndDate']), target['SetCode'], target['SetCode'],
        intermediate['JobCode'], native_day(intermediate['EffectiveStartDate']), native_day(intermediate['EffectiveEndDate']), intermediate['SetCode'], intermediate['SetCode'],
        native_day(context['sys_effective_date']))))
    if updating:
        mutable = {'JobCode1', 'EffectiveStartDate1', 'EffectiveEndDate1',
                   'JobCode2', 'EffectiveStartDate2', 'EffectiveEndDate2'}
        unchanged = set(HEADER) - mutable - {'SysEffectiveDate'}
        for code, dates in (('JobCode1', ('EffectiveStartDate1', 'EffectiveEndDate1')),
                            ('JobCode2', ('EffectiveStartDate2', 'EffectiveEndDate2'))):
            if row[code] == original[code]:
                unchanged.update(dates)
        if any(row[f] != original[f] for f in unchanged):
            issue('UPDATE_VERSION_HELD', 'The edit would change an unrequested identity or retained source-job version; preserve it and requalify the current references.')
            return result
        result.update(status='VALIDATED_UPDATE_MAPPING', resolved=resolved,
                      native_row=row, original_native_row=dict(original))
    else:
        result.update(status='VALIDATED_NEW_MAPPING', resolved=resolved, native_row=row)
    return result


def plan(request, snapshot):
    """Validate the whole request, including relationships between its records.

    Each record is first checked against the same authoritative saved baseline.
    Cross-record checks then run on all resolved candidates, so input order never
    determines whether a shared target or duplicate key is accepted. No subset
    is exposed as loadable when any record fails.
    """
    if not isinstance(request, dict) or not isinstance(snapshot, dict):
        raise ContractError('INPUT_FORMAT', 'The request and current evidence must be JSON objects.')
    records = request.get('records')
    result = {'task_code': TASK, 'environment': request.get('environment'),
              'status': 'BLOCKED', 'execution_status': 'NOT_SUBMITTED',
              'payload_prepared': False, 'errors': [], 'not_assessed': [],
              'record_results': []}
    if not isinstance(records, list) or not records or any(not isinstance(r, dict) for r in records):
        result['errors'] = [{'code': 'MJM.SCOPE_HELD',
            'message': 'Provide a nonempty list of complete mapping objects; the request is held as a whole.',
            'fields': [], 'owner': 'Implementation owner'}]
        return result

    def add_issue(error, indices):
        # Preserve the single-record error contract; batch errors identify every
        # affected record while consolidating one shared established cause.
        signature = {k: v for k, v in error.items() if k != 'record_indices'}
        for current in result['errors']:
            if {k: v for k, v in current.items() if k != 'record_indices'} == signature:
                if len(records) > 1:
                    current['record_indices'] = sorted(set(current['record_indices'] + indices))
                return
        value = dict(signature)
        if len(records) > 1:
            value['record_indices'] = list(indices)
        result['errors'].append(value)

    for index, record in enumerate(records, 1):
        single = dict(request, records=[record])
        row_result = plan_one(single, snapshot)
        result['record_results'].append(dict(row_result, record_index=index))
        for error in row_result['errors']:
            add_issue(error, [index])
        result['not_assessed'].extend(row_result['not_assessed'])

    # Resolved new and exact-match records both participate in request identity
    # and consistency checks. Invalid records retain their own original cause.
    by_key, by_shared_target, by_source_target_set = {}, {}, {}
    for row_result in result['record_results']:
        if row_result['status'] not in ('VALIDATED_NEW_MAPPING', 'VALIDATED_UPDATE_MAPPING', 'ALREADY_MATCHES'):
            continue
        resolved = row_result['resolved']
        source, intermediate, target = (resolved[role] for role in ROLES)
        mapping_key = (source['JobCode'], source['SetCode'], intermediate['SetCode'], target['SetCode'])
        index = row_result['record_index']
        by_key.setdefault(mapping_key, []).append(index)
        shared_key = (*mapping_key[1:], intermediate['JobCode'])
        by_shared_target.setdefault(shared_key, {}).setdefault(target['JobCode'], []).append(index)
        pair = (source['JobCode'], source['SetCode'], target['SetCode'])
        triple_targets = by_source_target_set.setdefault(pair, {})
        triple_targets.setdefault(intermediate['SetCode'], {}).setdefault(target['JobCode'], []).append(index)
    for indices in by_key.values():
        if len(indices) > 1:
            add_issue({'code': 'MJM.DUPLICATE_REQUEST_KEY',
                'message': 'The request repeats a resolved From Job and three-set mapping key.',
                'fields': list(FIELDS), 'owner': 'Implementation owner'}, indices)
    for targets in by_shared_target.values():
        if len(targets) > 1:
            add_issue({'code': 'MJM.SHARED_TARGET_CONFLICT',
                'message': 'Requested mappings assign different To Jobs to the same Intermediate Job and set combination.',
                'fields': ['to_job'], 'owner': 'Implementation owner'},
                sorted(i for indices in targets.values() for i in indices))
    for sets in by_source_target_set.values():
        if len(sets) > 1 and len({target for targets in sets.values() for target in targets}) > 1:
            add_issue({'code': 'MJM.CROSS_TRIPLE_HELD',
                'message': 'Requested mappings assign different To Jobs to the same From Job and To Job Set through different Intermediate Job Sets.',
                'fields': ['from_job', 'intermediate_job_set', 'to_job_set', 'to_job'],
                'owner': 'Implementation owner'},
                sorted(i for targets in sets.values() for indices in targets.values() for i in indices))
    result['not_assessed'] = sorted(set(result['not_assessed']))
    result['requested_mapping_count'] = len(records)
    if result['errors']:
        return result
    new = [r for r in result['record_results'] if r['status'] == 'VALIDATED_NEW_MAPPING']
    updated = [r for r in result['record_results'] if r['status'] == 'VALIDATED_UPDATE_MAPPING']
    changed = [r for r in result['record_results'] if r['status'] in ('VALIDATED_NEW_MAPPING', 'VALIDATED_UPDATE_MAPPING')]
    prefix = 'VALIDATED_UPDATE_MAPPING' if request.get('operation') == 'update' else 'VALIDATED_NEW_MAPPING'
    result.update(status=(prefix if len(records) == 1 else prefix + 'S') if changed else 'ALREADY_MATCHES',
                  operation=request.get('operation'), new_mapping_count=len(new),
                  updated_mapping_count=len(updated), already_matches_count=len(records) - len(changed),
                  native_rows=[r['native_row'] for r in changed])
    if updated:
        result['original_native_rows'] = [r['original_native_row'] for r in updated]
    if len(records) == 1:
        # Existing integrations may still consume these single-record fields.
        result['resolved'] = result['record_results'][0]['resolved']
        if changed:
            result['native_row'] = changed[0]['native_row']
    return result


def read_native(path, environment):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted((MEMBER, METADATA)):
            raise ContractError('NATIVE_SHAPE', 'The original ZIP must contain exactly the native mapping CSV and metadata.')
        if any(info.file_size > 20_000_000 or info.flag_bits & 1 for info in archive.infolist()):
            raise ContractError('NATIVE_SHAPE', 'The original ZIP is encrypted or exceeds the task inspection limit.')
        metadata = archive.read(METADATA)
        root = ET.fromstring(metadata, parser=ET.XMLParser(target=NativeMetadataBuilder()))
        def value(name):
            values = {node.text for node in root.iter(name) if node.text}
            if len(values) != 1:
                raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The original export context is incomplete or ambiguous.')
            return next(iter(values))
        if value('ObjectShortName') != TASK or value('ObjectType') != 'TASK' or value('ProcessStatus') != 'COMPLETED':
            raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The original export does not establish the completed exact-task context.')
        if value('ProcessEnv').casefold() != environment.casefold():
            raise ContractError('CONTEXT_MISMATCH', 'The original export belongs to another target.')
        if value('BusinessObjectShortName') != 'PJF_JOB_MAPPING':
            raise ContractError('NATIVE_SHAPE', 'Unexpected mapping business object.')
        if any(list(node) or (node.text and node.text.strip())
               for node in root.iter('MigrationProcessScopeValueCSVMetadata')):
            raise ContractError('LOOKUP_INCOMPLETE', 'A filtered native export cannot establish the complete mapping baseline.')
        attributes = value('XmlAttributeList').split(',')
        kinds = value('XmlAttributeTypeList').split(',')
        types = dict(zip(attributes, kinds))
        if len(attributes) != len(set(attributes)) or len(attributes) != len(kinds) or set(attributes) != set(HEADER):
            raise ContractError('NATIVE_SHAPE', 'Unexpected native metadata attributes.')
        if any(types[field] != ('date' if 'Date' in field else 'string') for field in HEADER):
            raise ContractError('NATIVE_SHAPE', 'Unexpected native metadata attribute types.')
        raw = archive.read(MEMBER)
        text = raw.decode('utf-8-sig')
        rows = list(csv.reader(io.StringIO(text, newline='')))
        if not rows or tuple(rows[0]) != HEADER or any(len(row) != len(HEADER) for row in rows[1:]):
            raise ContractError('NATIVE_SHAPE', 'The native CSV header or row width has changed.')
        try:
            for row in rows[1:]:
                for field, cell in zip(HEADER, row):
                    if 'Date' in field and (not cell or native_day(cell) != cell):
                        raise ValueError('Unexpected native date representation')
        except ValueError as error:
            raise ContractError('NATIVE_SHAPE', 'The original CSV date representation is incomplete or differs from YYYY/MM/DD.') from error
        processes = root.findall('MigrationProcessCSVMetadataVORow')
        process = processes[0] if len(processes) == 1 else ET.Element('UnqualifiedProcess')
        return {'rows': [dict(zip(HEADER, row)) for row in rows[1:]], 'metadata': metadata,
                'process_dates': [node.text for node in process.findall('ProcessDate')],
                'process_types': [node.text for node in process.findall('ProcessType')],
                'release': value('ProcessRelease'), 'bom': raw.startswith(b'\xef\xbb\xbf'),
                'newline': '\r\n' if '\r\n' in text else '\n'}


def empty_export_date(baseline):
    """Use the owning FSM export's server date only for a complete empty baseline."""
    dates = baseline['process_dates']
    if baseline['rows'] or baseline['process_types'] != ['EXPORT'] or len(dates) != 1:
        raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The empty baseline needs one completed FSM data-export ProcessDate.')
    stamp = dates[0]
    try:
        if not isinstance(stamp, str) or len(stamp) < 19 or stamp[10] not in (' ', 'T'):
            raise ValueError('A full server timestamp is required')
        return datetime.fromisoformat(stamp).date().strftime('%Y/%m/%d')
    except ValueError as error:
        raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The empty baseline FSM ProcessDate is invalid.') from error


def bound_originals(request, snapshot, template_path, baseline_path):
    context = snapshot['native_context']
    for name, path in (('template_sha256', template_path), ('baseline_sha256', baseline_path)):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != context.get(name):
            raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The current original export hash binding does not match.')
    template = read_native(template_path, request['environment'])
    baseline = read_native(baseline_path, request['environment'])
    if template['release'] != baseline['release']:
        raise ContractError('CONTEXT_MISMATCH', 'The original template and baseline releases differ.')
    if baseline['rows'] != snapshot['mappings']:
        raise ContractError('LOOKUP_INCOMPLETE', 'The mapping snapshot does not equal the complete original export.')
    return template, baseline


def prepare(request, snapshot, template_path, baseline_path, output_path, project_root):
    originals = None
    if (isinstance(request, dict) and request.get('operation') == 'create'
            and isinstance(snapshot, dict) and snapshot.get('mappings') == []
            and request.get('environment') and request.get('environment') == snapshot.get('environment')
            and snapshot.get('task_code') == TASK
            and snapshot.get('reference_status') == snapshot.get('mapping_status') == 'verified'
            and isinstance(snapshot.get('native_context'), dict)
            and snapshot['native_context'].get('verified') is True):
        originals = bound_originals(request, snapshot, template_path, baseline_path)
        export_day = empty_export_date(originals[1])
        supplied = snapshot['native_context'].get('sys_effective_date')
        if supplied is not None and supplied != export_day:
            raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The supplied date differs from the empty baseline FSM ProcessDate.')
        snapshot = {**snapshot, 'native_context': {**snapshot['native_context'], 'sys_effective_date': export_day}}
    result = plan(request, snapshot)
    if result['status'] not in ('VALIDATED_NEW_MAPPING', 'VALIDATED_NEW_MAPPINGS', 'VALIDATED_UPDATE_MAPPING', 'VALIDATED_UPDATE_MAPPINGS'):
        return result
    project = Path(project_root).resolve(strict=True)
    exports = project / 'exports'
    destination = Path(output_path).resolve()
    if (not (project / 'state/project-state.json').is_file() or not exports.is_dir()
            or exports.is_symlink() or not destination.is_relative_to(exports)):
        raise ContractError('INPUT_FORMAT', 'Choose a new native ZIP inside the existing selected project exports directory.')
    context = snapshot['native_context']
    template, baseline = originals or bound_originals(request, snapshot, template_path, baseline_path)
    observed = {row['SysEffectiveDate'] for row in baseline['rows']}
    if not baseline['rows']:
        observed = {empty_export_date(baseline)}
    if observed != {row['SysEffectiveDate'] for row in result['native_rows']}:
        raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'The prepared date context is not established by the current original export.')
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer, quoting=csv.QUOTE_ALL, lineterminator=template['newline'])
    writer.writerow(HEADER)
    for row in result['native_rows']:
        writer.writerow([row[field] for field in HEADER])
    data = (b'\xef\xbb\xbf' if template['bom'] else b'') + buffer.getvalue().encode('utf-8')
    if not DIRECTORY_BOUND_OUTPUT:
        raise ContractError('INPUT_FORMAT', 'Native preparation requires no-follow directory-relative file operations on this platform.')
    # Bind the complete directory chain before creation; do not reopen output by path.
    with ExitStack() as handles:
        chain = []

        def open_directory(name, parent=None):
            try:
                descriptor = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            except OSError as error:
                raise ContractError('INPUT_FORMAT', 'The selected output directory is unavailable or changed.') from error
            handles.callback(os.close, descriptor)
            if parent is not None:
                chain.append((parent, name, descriptor))
            return descriptor

        def verify_directories():
            for parent, name, descriptor in chain:
                current = os.stat(name, dir_fd=parent, follow_symlinks=False)
                opened = os.fstat(descriptor)
                if (current.st_dev, current.st_ino) != (opened.st_dev, opened.st_ino):
                    raise ContractError('INPUT_FORMAT', 'The selected output directory changed during preparation.')

        directory = open_directory(project.anchor)
        for part in project.parts[1:]:
            directory = open_directory(part, directory)
        relative = destination.relative_to(project)
        for part in relative.parts[:-1]:
            directory = open_directory(part, directory)
        verify_directories()
        descriptor = os.open(relative.name, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=directory)
        with os.fdopen(descriptor, 'w+b') as output:
            with ZipFile(output, 'w') as archive:
                archive.writestr(MEMBER, data)
                archive.writestr(METADATA, template['metadata'])
            output.flush()
            output.seek(0)
            digest = hashlib.sha256()
            for chunk in iter(lambda: output.read(1024 * 1024), b''):
                digest.update(chunk)
            verify_directories()
            current = os.stat(relative.name, dir_fd=directory, follow_symlinks=False)
            created = os.fstat(output.fileno())
            if (current.st_dev, current.st_ino) != (created.st_dev, created.st_ino):
                raise ContractError('INPUT_FORMAT', 'The prepared output file changed during preparation.')
    result.update(status='PREPARED_FOR_DATA_LOADER', payload_prepared=True,
                  artifact=str(destination),
                  original_baseline_sha256=context['baseline_sha256'],
                  original_template_sha256=context['template_sha256'],
                  native_release=template['release'],
                  sha256=digest.hexdigest())
    return result


def reconcile(before, after, proposal):
    expected = proposal.get('native_rows', [proposal.get('native_row')])
    if (not isinstance(expected, list) or not expected
            or any(not isinstance(row, dict) or set(row) != set(HEADER)
                   or any(not isinstance(row[f], str) or not row[f] for f in HEADER) for row in expected)):
        raise ContractError('VERIFICATION_UNAVAILABLE', 'Verified complete changed-row proposals are required for reconciliation.')
    original = {key(row): normalized(row) for row in before}
    if len(original) != len(before) or len({key(row) for row in after}) != len(after):
        return {'status': 'MISMATCH', 'original_rows_preserved': False, 'reason': 'Duplicate baseline or after key'}
    intended = {key(row): normalized(row) for row in expected}
    if len(intended) != len(expected):
        raise ContractError('VERIFICATION_UNAVAILABLE', 'Proposed keys must be unique.')
    updating = proposal.get('operation', 'create') == 'update'
    if updating:
        preimages = proposal.get('original_native_rows')
        if not isinstance(preimages, list) or len(preimages) != len(expected):
            raise ContractError('VERIFICATION_UNAVAILABLE', 'Update reconciliation requires every original selected row.')
        if {key(row) for row in preimages} != set(intended) or any(original.get(key(row)) != normalized(row) for row in preimages):
            raise ContractError('VERIFICATION_UNAVAILABLE', 'Original selected rows do not match the approved baseline.')
        mutable = {'JobCode1', 'EffectiveStartDate1', 'EffectiveEndDate1',
                   'JobCode2', 'EffectiveStartDate2', 'EffectiveEndDate2'}
        for mapping_key, row in intended.items():
            if mapping_key not in original:
                raise ContractError('VERIFICATION_UNAVAILABLE', 'Update keys must exist in the original baseline.')
            retained = set(row) - mutable
            for code, dates in (('JobCode1', ('EffectiveStartDate1', 'EffectiveEndDate1')),
                                ('JobCode2', ('EffectiveStartDate2', 'EffectiveEndDate2'))):
                if row[code] == original[mapping_key][code]:
                    retained.update(dates)
            if any(row[f] != original[mapping_key][f] for f in retained):
                raise ContractError('VERIFICATION_UNAVAILABLE', 'Updates must preserve immutable fields and unchanged job-version dates.')
    elif any(k in original for k in intended):
        raise ContractError('VERIFICATION_UNAVAILABLE', 'Proposed added keys must be absent from the original baseline.')
    actual = {key(row): normalized(row) for row in after}
    protected = {k: value for k, value in original.items() if not updating or k not in intended}
    preserved = all(actual.get(k) == value for k, value in protected.items())
    exact = actual == {**original, **intended}
    matches = [{'mapping_key': list(k), 'matches': actual.get(k) == row} for k, row in intended.items()]
    return {'status': 'VERIFIED' if exact else 'MISMATCH', 'original_rows_preserved': preserved,
            'requested_mapping_matches': all(row['matches'] for row in matches),
            'requested_mapping_count': len(expected), 'mapping_results': matches,
            'operation': 'update' if updating else 'create',
            'unselected_rows_preserved': preserved,
            'row_count_before': len(before), 'row_count_after': len(after),
            'missing_keys': [list(k) for k in intended if k not in actual],
            'unexpected_keys': [list(k) for k in actual if k not in original and k not in intended]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--request')
    mode.add_argument('--reconcile', help='Prepared proposal JSON for independent saved-state comparison')
    parser.add_argument('--snapshot')
    parser.add_argument('--template')
    parser.add_argument('--baseline')
    parser.add_argument('--package-output')
    parser.add_argument('--project-root')
    parser.add_argument('--after')
    parser.add_argument('--environment')
    args = parser.parse_args()
    try:
        if args.reconcile:
            if not all((args.baseline, args.after, args.environment)):
                raise ContractError('VERIFICATION_UNAVAILABLE', 'Verification requires the original baseline, independent after-export and exact target.')
            proposal = json.loads(Path(args.reconcile).read_text())
            if (proposal.get('environment') != args.environment or proposal.get('task_code') != TASK
                    or proposal.get('original_baseline_sha256') != hashlib.sha256(Path(args.baseline).read_bytes()).hexdigest()):
                raise ContractError('CONTEXT_MISMATCH', 'Verification does not match the prepared proposal and original baseline.')
            before = read_native(args.baseline, args.environment)
            after = read_native(args.after, args.environment)
            if before['release'] != after['release'] or before['release'] != proposal.get('native_release'):
                raise ContractError('CONTEXT_MISMATCH', 'Verification export release differs from the prepared proposal.')
            result = reconcile(before['rows'], after['rows'], proposal)
            result.update(task_code=TASK, environment=args.environment, execution_status='READ_ONLY_VERIFICATION')
            print(json.dumps(result, indent=2))
            return 0 if result['status'] == 'VERIFIED' else 2
        if not args.snapshot:
            raise ContractError('INPUT_FORMAT', 'A request needs its current authoritative evidence snapshot.')
        request = json.loads(Path(args.request).read_text())
        snapshot = json.loads(Path(args.snapshot).read_text())
        if any((args.template, args.baseline, args.package_output)):
            if not all((args.template, args.baseline, args.package_output, args.project_root)):
                raise ContractError('NATIVE_CONTEXT_UNVERIFIED', 'Native preparation needs template, baseline, selected project and a new output path.')
            result = prepare(request, snapshot, args.template, args.baseline, args.package_output, args.project_root)
        else:
            result = plan(request, snapshot)
        print(json.dumps(result, indent=2))
        return 2 if result['status'] == 'BLOCKED' else 0
    except (ContractError, OSError, ValueError, KeyError, TypeError, BadZipFile, ET.ParseError) as error:
        print(json.dumps({'status': 'BLOCKED', 'execution_status': 'NOT_SUBMITTED',
                          'code': 'MJM.' + getattr(error, 'code', 'INPUT_FORMAT'),
                          'message': str(error) if isinstance(error, ContractError) else 'The local input or output could not be processed.',
                          'next_action': 'Reconcile the local inputs and artifact stage before preparing again.'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
