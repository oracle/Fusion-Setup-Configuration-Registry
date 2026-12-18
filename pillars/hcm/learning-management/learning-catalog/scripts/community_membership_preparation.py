"""Offline membership DAT/ZIP preparation seam. No live approval or submission.

Mappings are synthetic owner fixtures until deployed evidence can be captured.
This module deliberately cannot produce an upload-ready approval artifact.
"""
import csv
import hashlib
import io
from pathlib import Path
import tempfile
from copy import deepcopy

import community_membership_contract as C
from community_create_resolver import module
from community_parent_proposal import require, fingerprint

OPERATIONS = {
    'add_member': ('membershipCriteria', 'POST'),
    'add_manager': ('userAccess', 'POST'),
    'change_member_type': ('userAccess', 'PATCH'),
    'remove_member': ('userAccess', 'PATCH'),
    'remove_manager': ('userAccess', 'PATCH'),
}
TYPES = {'required': 'ORA_CMNTY_REQUIRED_MEMBER', 'voluntary': 'ORA_CMNTY_REGULAR_MEMBER'}


def cell(value):
    require(isinstance(value, str) and value and value == value.strip() and
            all(ord(c) >= 32 and ord(c) != 127 and c != '|' for c in value), 'Unsafe or empty DAT cell.')
    return value


def values(row, baseline):
    action = row['operation']
    require(action in OPERATIONS, 'Operation lacks an enabled offline preparation contract.')
    if action in ('add_member', 'change_member_type'):
        require(row.get('member_type') in TYPES, 'Unsupported member type.')
    result = {'parent': cell(baseline['parent']['number']), 'action': OPERATIONS[action][1]}
    if action == 'add_member':
        result.update(person=row['person_id'], method='ORA_DEST_INDIVIDUAL',
                      type='ORA_REQUIRE_ASSIGNMENT' if row['member_type'] == 'required' else 'ORA_JOIN_ASSIGNMENT')
    elif action == 'add_manager':
        result.update(person=row['person_id'], type='ORA_CMNTY_MANAGER')
    elif action == 'change_member_type':
        result.update(local=row['role_key'], type=TYPES[row['member_type']])
    elif action in ('remove_member', 'remove_manager'):
        roles=baseline.get('roles',[])
        require(isinstance(roles,list),'Current userAccess baseline is missing.')
        def is_manager(role):
            return role.get('role')=='manager' or role.get('userAccessType')=='ORA_CMNTY_MANAGER'
        def is_active(role):
            return role.get('status')=='active' or role.get('userAccessStatus')=='ORA_ASSN_REC_ACTIVE'
        def role_key(role):
            return role.get('key') or role.get('userAccessNumber')
        def person_id(role):
            return role.get('person_id') or role.get('userAccessPersonId')
        def parent_id(role):
            return role.get('parent_id') or role.get('parentId') or role.get('learningItemId')
        parent=baseline.get('parent',{})
        selected=[r for r in roles if str(role_key(r))==str(row.get('role_key'))
                  and str(person_id(r))==str(row.get('person_id'))
                  and (is_manager(r) == (action == 'remove_manager')) and is_active(r)
                  and (parent_id(r) is None or str(parent_id(r))==str(row.get('parent_id') or parent.get('id') or parent.get('learningItemId')))]
        active=[r for r in roles if is_manager(r) and is_active(r)
                and (parent_id(r) is None or str(parent_id(r))==str(row.get('parent_id') or parent.get('id') or parent.get('learningItemId')))]
        require(len(selected)==1,'Role key does not identify one active assignment for this person under this community.')
        if action == 'remove_manager':
            require(len(active)>1,'Cannot remove the last active manager; add and verify a replacement first.')
        if action == 'remove_member':
            require(selected[0].get('userAccessType') in TYPES.values() or selected[0].get('role') in ('required','voluntary'),
                    'The selected assignment is not a Required or Voluntary member role.')
        result.update(local=str(row['role_key']), status='ORA_ASSN_REC_WITHDRAWN',
                      status_change_type='ORA_WITHDRAW_SPEC')
    return result


def mapped_values(row, baseline, mapping):
    semantic = values(row, baseline)
    component, method = OPERATIONS[row['operation']]
    require(isinstance(mapping, dict) and mapping.get('component') == component and
            mapping.get('method') == method and mapping.get('parent') == 'learningCommunities', 'Wrong operation mapping.')
    columns = mapping.get('columns')
    require(isinstance(columns, dict) and set(columns) == set(semantic), 'Incomplete or unexpected semantic mapping.')
    require(all(isinstance(c, str) for c in columns.values()) and
            len(set(columns.values())) == len(columns), 'Aliased or malformed transport columns.')
    expected = {'action':'RestAction', 'method':'membershipCriteriaType',
                'person':'membershipCriteriaTypeId' if component == 'membershipCriteria' else 'userAccessPersonId',
                'type':'membershipType' if component == 'membershipCriteria' else 'userAccessType',
                'status':'userAccessStatus', 'status_change_type':'userAccessStatusChangeType'}
    require(all(columns[k] == expected[k] for k in semantic if k in expected), 'Contradicted source field mapping.')
    registered = mapping.get('registered_fields')
    require(isinstance(registered, list) and all(isinstance(c, str) for c in registered) and
            len(set(registered)) == len(registered), 'Malformed registered fields.')
    require(all(cell(c) in registered for c in columns.values()), 'Unregistered transport column.')
    constants = mapping.get('constants', {})
    require(isinstance(constants, dict) and not set(constants).intersection(columns.values()) and
            all(cell(k) in registered for k in constants), 'Invalid mapped constants.')
    # Header constants such as effectiveOf must be supplied by reviewed metadata,
    # never borrowed from association deletion.
    require(set(constants) <= {'effectiveOf'}, 'Unsupported membership transport constant.')
    if row['operation'] in ('remove_member', 'remove_manager'):
        require(constants == {'effectiveOf': 'RangeMode=UPDATE'},
                'Removal requires effectiveOf=RangeMode=UPDATE from the registered header mapping.')
    data = {columns[k]: cell(v) for k, v in semantic.items()}
    data.update({k: cell(v) for k, v in constants.items()})
    required = mapping.get('required_fields')
    require(isinstance(required, list) and all(isinstance(k, str) and k in data for k in required), 'Missing mandatory fields.')
    limits = mapping.get('lengths', {})
    require(isinstance(limits, dict), 'Malformed field limits.')
    for key, limit in limits.items():
        require(key in registered and type(limit) is int and limit > 0, 'Invalid explicit field limit.')
        require(key not in data or len(data[key]) <= limit, 'Explicit field length exceeded.')
    return component, data


def serialize(row, baseline, mapping):
    component, data = mapped_values(row, baseline, mapping)
    loader = module('membership_core_archive', 'core/data-loader/scripts/upload_and_initiate.py')
    stream = io.StringIO(newline=''); writer = csv.writer(stream)
    writer.writerow(data); writer.writerow(data.values())
    return loader._csv_to_dat(Path(component+'.csv'), stream.getvalue().encode(), discriminator=component)


def prepare_offline(resolution, mappings):
    """Return in-memory test artifacts only; caller must not persist real person data.

Reassesses business state rather than trusting caller-supplied assessment flags.
Each row has its own archive to keep approval and partial outcomes independent.
"""
    require(isinstance(resolution, dict) and isinstance(mappings, dict), 'Invalid preparation inputs.')
    baseline = resolution['baseline']; rows = deepcopy(resolution['rows'])
    assessments = C.assess_batch(rows, baseline['roles'], complete=baseline.get('complete'),
                                visibility=baseline['parent']['visibility'], parent_id=baseline['parent']['id'])
    artifacts, preview = [], []
    for row, assessment in zip(rows, assessments):
        item = {'row_id': row['row_id'], 'operation': row['operation'], 'status': assessment['status']}
        if item['status'] == 'no_op':
            preview.append(item); continue
        mapping = mappings.get(row['operation'])
        if row['operation'] not in OPERATIONS or mapping is None:
            item.update(status='blocked', reason='Reviewed operation mapping unavailable')
            preview.append(item); continue
        dat = serialize(row, baseline, mapping)
        loader = module('membership_core_archive', 'core/data-loader/scripts/upload_and_initiate.py')
        with tempfile.TemporaryDirectory(prefix='membership-fixture-') as folder:
            path = Path(folder)/'learningCommunities.dat'
            path.write_bytes(dat); path.chmod(0o600)
            archive = loader.prepare_archive(path)
        digest = hashlib.sha256(archive.content).hexdigest()
        artifacts.append({'row_id': row['row_id'], 'dat': dat, 'zip': archive.content, 'sha256': digest})
        item.update(status='offline_prepared', archive_sha256=digest,
                    mapping_fingerprint=fingerprint(mapping))
        preview.append(item)
    report = {'status':'offline_only', 'rows':preview, 'write_eligible':False,
              'approval_ready':False, 'route':'core.data-loader',
              'pending_gates':['deployed_mapping', 'environment_and_runbook', 'operation_privileges',
                               'fresh_resolution', 'core_preflight', 'membership_task_hook', 'exact_approval']}
    report['fingerprint'] = fingerprint(report)
    return {'preview':report, 'artifacts':artifacts}
