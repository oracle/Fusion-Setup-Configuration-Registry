"""Plan private profile creates around criterion and learning-item constraints.

No transport, approval, serialization, deduplication or audience conversion.
Every requested profile is retained. A batch is a separate Core load/session;
the host must capture, approve, monitor and reconcile each one independently.
Keep returned populations and criterion/source keys in active memory only.
"""
from collections import Counter
from copy import deepcopy
from collections.abc import Mapping
import json
import math
from datetime import datetime

import assignment_policy as policy
import profile_loader_keys as loader_keys
import analysis_reports as reports
import profile_values as numeric

ROOT = 'learningAssignmentProfiles'
CHILD = 'learningAssignmentProfileCriteria'
ATTACHMENT = 'personAttachment'
SECTIONS = frozenset({ROOT, CHILD, ATTACHMENT})


def _present(value):
    return value is not None and str(value).strip() != ''


def _item_binding(root, item):
    # The host supplies its actual independent catalog-owner result. Comparing
    # only source strings misses ID/number aliases for the same learning item.
    if (not isinstance(item, Mapping) or not policy.positive_id(item.get('learningItemId'))
            or not isinstance(item.get('learningItemNumber'), str) or not item['learningItemNumber'].strip()
            or not any(_present(root.get(f)) for f in ('learningItemId', 'learningItemNumber'))
            or (_present(root.get('learningItemId')) and
                (not policy.positive_id(root['learningItemId']) or
                 str(int(root['learningItemId'])) != str(int(item['learningItemId']))))
            or (_present(root.get('learningItemNumber')) and
                root['learningItemNumber'] != item['learningItemNumber'])):
        raise ValueError('PROFILE_BATCH_ITEM_BINDING_REQUIRED')
    return {'learningItemId': str(int(item['learningItemId'])),
            'learningItemNumber': item['learningItemNumber']}


def _inspect(population, schema, catalog_item):
    if (not isinstance(population, Mapping) or set(population)-SECTIONS
            or schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
            or len(population.get(ROOT, [])) != 1 or not population.get(CHILD)):
        raise ValueError('PROFILE_BATCH_SCOPE_REQUIRED')
    root = population[ROOT][0]
    item = _item_binding(root, catalog_item)
    key = root.get('AssignmentProfileImportKey')
    if not isinstance(key, str) or not key.strip() or root.get('RestAction') != 'POST':
        raise ValueError('PROFILE_BATCH_CREATE_KEY_REQUIRED')
    criteria = population[CHILD]
    if policy.validate_execution_scope('create', root, criteria):
        raise ValueError('PROFILE_BATCH_UNQUALIFIED_SCOPE')
    identities = set()
    for criterion in criteria:
        if (criterion.get('RestAction') != 'POST'
                or criterion.get('AssignmentProfileImportKey') != key):
            raise ValueError('PROFILE_BATCH_PARENT_LINK_REQUIRED')
        typ = criterion.get('assignmentProfileCriteriaType')
        if typ == 'ORA_DEST_PERSON_FILE':
            if _present(criterion.get('assignmentProfileCriteriaTypeId')):
                raise ValueError('PROFILE_BATCH_FILE_DESTINATION_GENERATED')
            # The product assigns a new destination ID before its duplicate check.
            continue
        if typ == reports.TYPE:
            if reports.validate_criterion(criterion):
                raise ValueError('PROFILE_BATCH_ANALYSIS_REFERENCE_REQUIRED')
            identity = (typ, reports.report_name(criterion['reportName']))
            if identity in identities:
                raise ValueError('PROFILE_BATCH_DUPLICATE_RECIPIENT_WITHIN_PROFILE')
            identities.add(identity)
            continue
        value = criterion.get('assignmentProfileCriteriaTypeId')
        if not policy.positive_id(value):
            raise ValueError('PROFILE_BATCH_CRITERION_ID_REQUIRED')
        identity = (typ, str(int(value)))
        if identity in identities:
            raise ValueError('PROFILE_BATCH_DUPLICATE_RECIPIENT_WITHIN_PROFILE')
        identities.add(identity)
    local_keys = set()
    for section, rows in population.items():
        allowed = set(schema.sections_by_discriminator[section].attribute_names)
        local_fields = {a['AttributeName'] for a in schema.attributes.get(section, ())
                        if a.get('AttributeMapKeyReferenceType') == 'LOCAL'}
        for row in rows:
            if not isinstance(row, Mapping) or set(row)-allowed:
                raise ValueError('PROFILE_BATCH_CURRENT_SCHEMA_REQUIRED')
            for field in local_fields:
                if not _present(row.get(field)):
                    continue
                value = row[field]
                identity = (section, field, loader_keys.local_identity(section, field, value))
                if identity in local_keys:
                    raise ValueError('PROFILE_BATCH_DUPLICATE_LOCAL_KEY')
                local_keys.add(identity)
    return key, identities, local_keys, item


def plan_creates(rows, *, schema):
    """First-fit groups with disjoint criterion, item and native LOCAL keys.

    rows: [{profile_reference, population, catalog_item}]. Each population comes from an
    existing qualified source builder. Metadata and ownership still belong to
    their declared readers. This function never invents source/server IDs.
    """
    if not isinstance(rows, (list, tuple)) or not rows or len(rows) > 1000:
        raise ValueError('PROFILE_BATCH_ROWS_REQUIRED')
    batches = []
    references, imports = set(), set()
    for row in rows:
        ref = row.get('profile_reference')
        if not isinstance(ref, str) or not ref.strip() or ref in references:
            raise ValueError('PROFILE_BATCH_UNIQUE_REFERENCE_REQUIRED')
        key, identities, locals_, item = _inspect(row['population'], schema, row.get('catalog_item'))
        if key in imports:
            raise ValueError('PROFILE_BATCH_UNIQUE_IMPORT_KEY_REQUIRED')
        references.add(ref); imports.add(key)
        batch = next((b for b in batches if not identities & b['criterion_keys']
                      and not locals_ & b['local_keys']
                      and item['learningItemId'] not in b['learning_item_ids']), None)
        if batch is None:
            batch = {'profile_references': [], 'population': {},
                     'criterion_keys': set(), 'local_keys': set(),
                     'learning_item_ids': set(), 'catalog_bindings': {}}
            batches.append(batch)
        batch['profile_references'].append(ref)
        batch['criterion_keys'].update(identities)
        batch['local_keys'].update(locals_)
        batch['learning_item_ids'].add(item['learningItemId'])
        batch['catalog_bindings'][key] = item
        for section, values in row['population'].items():
            batch['population'].setdefault(section, []).extend(deepcopy(values))
    # Sets are private planning state; expose stable tuples without business loss.
    prior_items = {}
    for batch in batches:
        # Separate uploads can still overlap in asynchronous item processing.
        # This is a dependency, never permission to restart an existing job.
        batch['processing_dependencies'] = [ref for item_id in sorted(batch['learning_item_ids'])
                                            for ref in prior_items.get(item_id, ())]
        batch['processing_dependency_items'] = {ref: item_id for item_id in batch['learning_item_ids']
                                                for ref in prior_items.get(item_id, ())}
        for ref, root in zip(batch['profile_references'], batch['population'][ROOT]):
            item_id = batch['catalog_bindings'][root['AssignmentProfileImportKey']]['learningItemId']
            prior_items.setdefault(item_id, []).append(ref)
        batch['criterion_keys'] = tuple(sorted(batch['criterion_keys']))
        batch['local_keys'] = tuple(sorted(batch['local_keys']))
        batch['learning_item_ids'] = tuple(sorted(batch['learning_item_ids']))
    return {'batches': batches, 'profile_count': len(rows),
            'requires_separate_core_sessions': True,
            'requires_current_capture_and_approval': True,
            'requires_same_item_processing_barriers': any(b['processing_dependencies'] for b in batches)}


def local_preparation_requirements(batch):
    """Describe local checks and deferred execution gates without waiving them.

    Only source preparation/capture and Test use this result. Live preview and
    dispatch still require validate_processing_barrier with current observations.
    This function does not certify input, capture, processing or approval.
    """
    dependencies = batch['processing_dependencies']
    items = batch['processing_dependency_items']
    refs = batch['profile_references']
    if (not isinstance(dependencies, (list, tuple)) or not isinstance(items, Mapping)
            or not isinstance(refs, (list, tuple)) or not refs
            or any(not isinstance(ref, str) or not ref.strip() for ref in [*refs, *dependencies])
            or len(set(dependencies)) != len(dependencies) or set(items) != set(dependencies)
            or set(dependencies) & set(refs)
            or any(not policy.positive_id(value) or value not in batch['learning_item_ids'] for value in items.values())):
        raise ValueError('PROFILE_BATCH_INVALID_DEPENDENCIES')
    return {'local_preparation_allowed': True, 'execution_ready': False,
            'requires_capture_and_task_rules': True,
            'execution_prerequisites': ([{'code': 'PROFILE_BATCH_WAIT_FOR_ITEM_PROCESSING',
                'profile_references': list(dependencies), 'checked_before': 'live_preview_and_dispatch'}]
                if dependencies else []),
            'requires_fresh_execution_capture_and_approval': True}


def validate_processing_barrier(batch, previous_results, *, context, now, max_age_seconds=300):
    """Check trusted current Core observations before a same-item later batch.

    The active host must correlate every result to the actual earlier profile,
    receipt and job; user-supplied completion flags are not evidence. This local
    check neither reads a job nor authorizes submission, recovery or a retry.
    """
    try:
        dependencies=batch['processing_dependencies'];items=batch['processing_dependency_items']
        if len(set(dependencies))!=len(dependencies) or set(items)!=set(dependencies):raise ValueError()
        if not dependencies:return []
        if (not isinstance(now,datetime) or now.utcoffset() is None or not isinstance(context,Mapping)
                or not context or type(max_age_seconds) not in (int,float)
                or not math.isfinite(max_age_seconds) or not 0<=max_age_seconds<=1800):raise ValueError()
        def fresh(value):
            stamp=datetime.fromisoformat(value.replace('Z','+00:00'))
            return stamp.utcoffset() is not None and 0<=(now-stamp).total_seconds()<=max_age_seconds
        for ref in dependencies:
            result=previous_results[ref];readback=result['assignment_readback']
            expected=readback['expected_people']
            if (not policy.positive_id(items[ref]) or items[ref] not in batch['learning_item_ids']
                    or result['context']!=context or result['learning_item_id']!=items[ref]
                    or not policy.positive_id(result['profile_id'])
                    or not policy.positive_id(result['processing_request_id'])
                    or result['job_definition']!='JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ProcessLearningRecordsJob'
                    or result['load_succeeded'] is not True or result['processing_state']!='SUCCEEDED'
                    or result['processing_cause']!='PROCESS_SUCCESS' or not fresh(result['observed_at'])
                    or result['item_jobs_complete'] is not True or result['item_jobs_learning_item_id']!=items[ref]
                    or not fresh(result['item_jobs_observed_at'])
                    or not isinstance(result['active_same_item_request_ids'],(list,tuple))
                    or result['active_same_item_request_ids']
                    or readback['complete'] is not True or readback['status']!='VERIFIED'
                    or readback['verification_status']!='verified' or readback['business_status']!='succeeded'
                    or type(expected) is not int or expected<1 or readback['verified_assignment_count']!=expected
                    or any(readback[k]!=0 for k in ('assignment_error_count','pending_records','missing_people',
                                                   'unexpected_records','duplicate_records','invalid_records'))):
                raise ValueError()
    except (KeyError,TypeError,ValueError,AttributeError):
        return [{'code':'PROFILE_BATCH_WAIT_FOR_ITEM_PROCESSING','field':'batch'}]
    return []


def _canonical(population):
    return {section: Counter(json.dumps({k: (numeric.canonical_number(v)
                                        if section == ROOT and k in numeric.NUMBERS else str(v)) for k, v in row.items()
                                        if _present(v)}, sort_keys=True)
                             for row in values)
            for section, values in population.items() if values}


def validate_capture(batch, records):
    """Compare an exact planned group with actual Core captured records.

    All sections and rows, including repeated people on different profiles in
    the overall proposal, remain represented. Do not pass a disk reread here.
    """
    try:
        population = {}
        for record in records:
            for section in record['sections']:
                headers = section['headers']
                if len(set(headers)) != len(headers):
                    raise ValueError()
                for row in section['rows']:
                    if len(row) != len(headers):
                        raise ValueError()
                    population.setdefault(section['discriminator'], []).append(dict(zip(headers, row)))
        if _canonical(population) != _canonical(batch['population']):
            raise ValueError()
        roots = population.get(ROOT, [])
        keys = [r.get('AssignmentProfileImportKey') for r in roots]
        if not keys or any(not _present(k) for k in keys) or len(set(keys)) != len(keys):
            raise ValueError()
        bindings = batch['catalog_bindings']
        if set(bindings) != set(keys):
            raise ValueError()
        item_ids = [_item_binding(root, bindings[root['AssignmentProfileImportKey']])['learningItemId']
                    for root in roots]
        if len(set(item_ids)) != len(item_ids):
            raise ValueError()
        # Check the actual request even if a caller supplies a malformed plan
        # whose content happens to match the captured source exactly.
        seen = set()
        for criterion in population.get(CHILD, []):
            if criterion.get('AssignmentProfileImportKey') not in keys:
                raise ValueError()
            typ = criterion.get('assignmentProfileCriteriaType')
            value = criterion.get('assignmentProfileCriteriaTypeId')
            if typ == 'ORA_DEST_PERSON_FILE':
                if _present(value):
                    raise ValueError()
                continue
            if typ == reports.TYPE:
                if reports.validate_criterion(criterion):raise ValueError()
                identity = (typ, reports.report_name(criterion['reportName']))
            else:
                if not policy.positive_id(value):raise ValueError()
                identity = (typ, str(int(value)))
            if identity in seen:
                raise ValueError()
            seen.add(identity)
    except (KeyError, TypeError, ValueError, AttributeError):
        return [{'code': 'PROFILE_BATCH_CAPTURE_MISMATCH', 'field': 'batch'}]
    return []
