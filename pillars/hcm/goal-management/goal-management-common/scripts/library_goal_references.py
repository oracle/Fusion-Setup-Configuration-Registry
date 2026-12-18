"""Shared Library Goal meaning/reference resolution. Core owns all HTTP/auth.

Create one reader per validation pass. No disk cache, global result cache, write
method, or executable callback from business input. Resource bindings are supplied
by the owning metadata workflow, never by a requirements document.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime, timezone, timedelta
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit

AREA = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location('gm_effective_lookup', AREA / 'goal-plan/worker-goal-setting-lookups/scripts/resolve_effective_lookup_code.py')
_lookup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_lookup)

CODE_LOOKUPS = {
    'PerfCategoryCode': 'HRG_PERF_GOAL_CATEGORY',
    'DevCategoryCode': 'HRG_DEV_GOAL_CATEGORY',
    'GoalSubTypeCode': 'HRG_SUB_TYPE_CODE',
    'LevelCode': 'HRG_GOAL_MEASUREMENT_LEVEL',
    'PriorityCode': 'HRG_PRIORITY',
    'TaskTypeCode': 'HRG_GOAL_TASK_TYPE',
    'UomCode': 'HRG_GOAL_QUANTITATIVE_UOM',
    'TypeCode': 'HRG_GOAL_TYPE',
}
SCOPE = {
    'BusinessUnitId': ('hcmBusinessUnitsLOV', ('BusinessUnitId',), ('BusinessUnitName', 'Name')),
    'DepartmentId': ('departmentsLov', ('OrganizationId', 'DepartmentId'), ('Name', 'DepartmentName')),
    'LegalEmployerId': ('legalEmployersLov', ('LegalEmployerId', 'OrganizationId'), ('Name', 'LegalEmployerName')),
    'JobFamilyId': ('jobFamiliesLov', ('JobFamilyId',), ('JobFamilyName', 'Name')),
    'JobId': ('jobsLov', ('JobId',), ('JobName', 'Name')),
    'PositionId': ('positionsLov', ('PositionId',), ('PositionName', 'Name')),
}
ALIASES = {field[:-2] + 'Name': field for field in SCOPE}
CHILDREN = {'libraryGoalTasks', 'libraryGoalMeasures', 'libGoalTargetOutcomes',
            'libraryGoalsDFF', 'libGoalTranslations', 'libGoalTaskTranslations'}
CONTRACT_FIELDS = {'RelationshipCode', 'Language', 'TargetTypeCode', 'TargetCriteriaCode',
                   'MeasurementTypeCode', 'ContentTypeId', 'ContentSupplierCode'}
FIXED_MEANINGS = {
    'StatusCode': {'I': 'Inactive', 'A': 'Active'},
    'Visible': {'ALL': 'HR specialist, manager, and worker'},
}


class ReferenceResolutionError(ValueError):
    pass


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def positive_id(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).isdigit() or int(value) < 1:
        raise ReferenceResolutionError('REFERENCE_ID_INVALID')
    return int(value)


def _normal(value):
    return ' '.join(str(value).strip().casefold().split())


def _active(row, today):
    for field in ('EnabledFlag', 'Status', 'ActiveStatus'):
        if field in row and row[field] not in (True, 'Y', 'A', 'ACTIVE'):
            return False
    for start, end in (('EffectiveStartDate', 'EffectiveEndDate'), ('StartDateActive', 'EndDateActive')):
        try:
            if row.get(start) and date.fromisoformat(str(row[start])[:10]) > today:
                return False
            if row.get(end) and date.fromisoformat(str(row[end])[:10]) < today:
                return False
        except ValueError as exc:
            raise ReferenceResolutionError('REFERENCE_EFFECTIVE_DATE_INVALID') from exc
    return True


def _select(rows, value, id_field, name_field, *, today, numeric=False):
    if value is None or isinstance(value, (bool, list, dict)) or not str(value).strip():
        raise ReferenceResolutionError('REFERENCE_INPUT_REQUIRED')
    exact = [row for row in rows if str(row.get(id_field)) == str(value)]
    matches = exact or [row for row in rows if _normal(row.get(name_field, '')) == _normal(value)]
    # Ambiguous names remain ambiguous even if only one of them is active.
    if len(matches) != 1:
        raise ReferenceResolutionError(f'REFERENCE_EXACT_MATCH_REQUIRED: {id_field}; matches={len(matches)}')
    selected = matches[0]
    if not _active(selected, today):
        raise ReferenceResolutionError(f'REFERENCE_NOT_ACTIVE: {id_field}')
    result = selected.get(id_field)
    if numeric:
        result = positive_id(result)
    elif not isinstance(result, str) or not result.strip():
        raise ReferenceResolutionError('LOOKUP_CODE_INVALID')
    return result, selected


def _attributes(resource):
    attrs = resource.get('attributes', [])
    if not isinstance(attrs, list) or any(not isinstance(a, dict) or not a.get('name') for a in attrs):
        raise ReferenceResolutionError('REFERENCE_METADATA_INVALID')
    return {a['name']: a for a in attrs}


class ReferenceReader:
    """GET-only reader using a caller-selected Core/provider read callback."""
    def __init__(self, get, *, environment, run_id, hcm_root='/hcmRestApi/resources/latest',
                 field_contracts=None):
        if not callable(get) or not environment or not run_id:
            raise ReferenceResolutionError('REFERENCE_RUN_BINDING_REQUIRED')
        # The owner must supply a fresh runtime root; stored snapshots are not valid roots.
        if not re.fullmatch(r'/hcmRestApi/(?:resources/(?:latest|\d+(?:\.\d+)*)|rest/rv:[A-Za-z0-9-]+/[A-Za-z_-]+/\d+(?:\.\d+)*:\d+)', hcm_root):
            raise ReferenceResolutionError('REFERENCE_ROOT_INVALID')
        self.get, self.environment, self.run_id = get, environment, run_id
        self.hcm_root = hcm_root
        self.contracts = deepcopy(field_contracts or {})
        self.today = datetime.now(timezone.utc).date()
        self.observations = []

    def read(self, path):
        parsed = urlsplit(path)
        if (parsed.scheme or parsed.netloc or parsed.fragment or not path.startswith(('/hcmRestApi/', '/fscmRestApi/'))
                or '/action/' in parsed.path or any(x in parsed.path for x in ('..', '\\', '%'))):
            raise ReferenceResolutionError('REFERENCE_READ_PATH_INVALID')
        result = self.get(path)
        if not isinstance(result, dict):
            raise ReferenceResolutionError('REFERENCE_RESPONSE_INVALID')
        return result

    def pages(self, path, query=None):
        rows, offset = [], 0
        for _ in range(1000):
            page = self.read(path + '?' + urlencode({**(query or {}), 'limit': 500, 'offset': offset}))
            items = page.get('items')
            if (not isinstance(items, list) or any(not isinstance(r, dict) for r in items)
                    or type(page.get('hasMore')) is not bool
                    or page.get('offset') != offset or isinstance(page.get('offset'), bool)
                    or ('count' in page and page['count'] != len(items))):
                raise ReferenceResolutionError('REFERENCE_PAGINATION_INVALID')
            rows.extend(items)
            if not page['hasMore']:
                return rows
            if not items:
                raise ReferenceResolutionError('REFERENCE_PAGINATION_INCOMPLETE')
            offset += len(items)
        raise ReferenceResolutionError('REFERENCE_PAGINATION_LIMIT')

    def describe(self, resource):
        path = self.hcm_root + '/' + resource
        metadata = self.read(path + '/describe').get('Resources', {}).get(resource)
        if not isinstance(metadata, dict):
            raise ReferenceResolutionError(f'REFERENCE_METADATA_REQUIRED: {resource}')
        if not any(a.get('method') == 'GET' for a in metadata.get('collection', {}).get('actions', [])):
            raise ReferenceResolutionError(f'REFERENCE_GET_UNSUPPORTED: {resource}')
        return path, metadata

    def proof(self, field, value, source, *, requested, selected=None):
        proof = {'source': source, 'environment': self.environment, 'runId': self.run_id,
                 'verifiedAt': datetime.now(timezone.utc).isoformat(), 'values': {field: value},
                 'requested': deepcopy(requested)}
        if selected is not None:
            proof['selectedDigest'] = digest({k: v for k, v in selected.items() if k not in ('links', '@context')})
        self.observations.append(proof)
        return proof

    def code(self, field, value, lookup_type):
        if not re.fullmatch(r'[A-Z][A-Z0-9_]*', lookup_type):
            raise ReferenceResolutionError('LOOKUP_TYPE_INVALID')
        path = '/fscmRestApi/resources/latest/commonLookups/' + lookup_type
        parent = self.read(path)
        if parent.get('LookupType') != lookup_type:
            raise ReferenceResolutionError('LOOKUP_TYPE_MISMATCH')
        rows = self.pages(path + '/child/lookupCodes')
        # Reuse the existing Apps Common effective-code rules, including malformed dates.
        normalized = [dict(r, EnabledFlag='Y') if r.get('EnabledFlag') is True else r for r in rows]
        candidates = _lookup.effective_codes({'lookupCodes': normalized}, self.today)
        supplied_code = [r for r in normalized if r.get('LookupCode') == value]
        exact = [r for r in candidates if r['code'] == value]
        if supplied_code and (len(supplied_code) != 1 or len(exact) != 1):
            raise ReferenceResolutionError('LOOKUP_CODE_NOT_ACTIVE_OR_UNIQUE: ' + field)
        if exact:
            if len(exact) != 1:
                raise ReferenceResolutionError('LOOKUP_AMBIGUOUS')
            selected = exact[0]
        else:
            try:
                selected = _lookup.select_code(candidates, code=None, meaning=str(value))
            except (ValueError, LookupError) as exc:
                raise ReferenceResolutionError(f'LOOKUP_MEANING_UNRESOLVED: {field}') from exc
        proof = self.proof(field, selected['code'], path, requested=value, selected=selected)
        return selected['code'], proof

    def lov(self, field, value, contract):
        resource = contract['resource']
        path, metadata = self.describe(resource)
        attrs = _attributes(metadata)
        def choose(candidates):
            found = [name for name in candidates if name in attrs]
            if not found:
                raise ReferenceResolutionError(f'REFERENCE_FIELD_METADATA_REQUIRED: {field}')
            return found[0]
        id_field, name_field = choose(contract['idFields']), choose(contract['nameFields'])
        # Complete collection reads avoid assuming a finder or query capability.
        rows = self.pages(path)
        value, selected = _select(rows, value, id_field, name_field, today=self.today,
                                  numeric=contract.get('numeric', True))
        return value, self.proof(field, value, path, requested=contract.get('requested', value), selected=selected)

    def field(self, field, value, *, variant, location):
        if value is None or isinstance(value, (bool, list, dict)) or not str(value).strip():
            raise ReferenceResolutionError('REFERENCE_INPUT_REQUIRED')
        if field == 'PerfCategoryCode' and variant != 'PERFORMANCE' or field == 'DevCategoryCode' and variant != 'DEVELOPMENT':
            raise ReferenceResolutionError('REFERENCE_VARIANT_MISMATCH')
        binding = self.contracts.get(location, self.contracts.get(field))
        if binding and field in CODE_LOOKUPS:
            raise ReferenceResolutionError('REFERENCE_DECLARED_LOOKUP_OVERRIDE_FORBIDDEN')
        if binding:
            if binding.get('kind') == 'lookup':
                return self.code(field, value, binding['lookupType'])
            if binding.get('kind') == 'lov':
                return self.lov(field, value, dict(binding, requested=value))
            if binding.get('kind') != 'enum':
                raise ReferenceResolutionError('REFERENCE_CONTRACT_INVALID')
            rows = [{'code': k, 'meaning': v} for k, v in binding.get('values', {}).items()]
            resolved, selected = _select(rows, value, 'code', 'meaning', today=self.today)
            return resolved, self.proof(field, resolved, 'current field metadata', requested=value, selected=selected)
        if field in CODE_LOOKUPS:
            if field == 'PerfCategoryCode' and variant != 'PERFORMANCE' or field == 'DevCategoryCode' and variant != 'DEVELOPMENT':
                raise ReferenceResolutionError('REFERENCE_VARIANT_MISMATCH')
            if field == 'GoalSubTypeCode' and variant != 'PERFORMANCE':
                raise ReferenceResolutionError('REFERENCE_CONTRACT_REQUIRED: development GoalSubTypeCode')
            code, proof = self.code(field, value, CODE_LOOKUPS[field])
            if field == 'TypeCode' and code != variant:
                raise ReferenceResolutionError('REFERENCE_VARIANT_MISMATCH')
            return code, proof
        if field in SCOPE:
            resource, ids, names = SCOPE[field]
            return self.lov(field, value, dict(resource=resource, idFields=ids, nameFields=names, requested=value))
        if field in FIXED_MEANINGS:
            meanings = FIXED_MEANINGS[field]
            if field == 'Visible' and _normal(value) == 'all employees':
                value = 'ALL'
            resolved, selected = _select([{'code': k, 'meaning': v} for k, v in meanings.items()],
                                         value, 'code', 'meaning', today=self.today)
            return resolved, self.proof(field, resolved, 'Goal Management declared lifecycle/audience contract', requested=value)
        raise ReferenceResolutionError(f'REFERENCE_CONTRACT_REQUIRED: {location}')

    def target_outcome(self, row, location):
        row = deepcopy(row)
        if 'TypeName' in row and 'TypeId' in row or 'TypeItemName' in row and 'TypeItemId' in row:
            raise ReferenceResolutionError('REFERENCE_DUPLICATE_SELECTOR')
        type_value = row.pop('TypeName', row.get('TypeId'))
        item_value = row.pop('TypeItemName', row.get('TypeItemId'))
        path, metadata = self.describe('targetOutcomeSubscriptionsLOV')
        finders = {f['name']: f for f in metadata.get('collection', {}).get('finders', [])}
        if 'FindBySourceId' not in finders:
            raise ReferenceResolutionError('TARGET_SUBSCRIPTION_FINDER_REQUIRED')
        subscriptions = self.pages(path, {'finder': 'FindBySourceId;SourceId=119'})
        type_id, subscription = _select(subscriptions, type_value, 'ContentTypeId', 'Name', today=self.today, numeric=True)
        value_set = subscription.get('ValueSetName')
        if not isinstance(value_set, str) or not value_set or any(c in value_set for c in ';,\r\n'):
            raise ReferenceResolutionError('TARGET_VALUE_SET_REQUIRED')
        path2, metadata2 = self.describe('contentItemsLov')
        if not any(f.get('name') == 'findByWord' for f in metadata2.get('collection', {}).get('finders', [])):
            raise ReferenceResolutionError('TARGET_CONTENT_FINDER_REQUIRED')
        items = self.pages(path2, {'finder': f'findByWord;ContentTypeId={type_id},ContentValueSetId={value_set}'})
        item_id, item = _select(items, item_value, 'ContentItemId', 'Name', today=self.today, numeric=True)
        row.update(TypeId=type_id, TypeItemId=item_id)
        proofs = {location + '.TypeId': self.proof('TypeId', type_id, path, requested=type_value, selected=subscription),
                  location + '.TypeItemId': self.proof('TypeItemId', item_id, path2, requested=item_value, selected=item)}
        return row, proofs


def resolve_rows(rows, *, reader, variant, operation='create'):
    if variant not in {'PERFORMANCE', 'DEVELOPMENT'} or operation not in {'create', 'update'}:
        raise ReferenceResolutionError('REFERENCE_OPERATION_INVALID')
    if not isinstance(rows, list) or not rows or any(not isinstance(r, dict) for r in rows):
        raise ReferenceResolutionError('REFERENCE_ROWS_REQUIRED')
    resolved, evidence = [], {}
    def walk(source, prefix):
        result, proof = {}, {}
        for supplied, value in source.items():
            field = ALIASES.get(supplied, supplied)
            if field in result or supplied in ALIASES and field in source:
                raise ReferenceResolutionError('REFERENCE_DUPLICATE_SELECTOR: ' + field)
            location = prefix + '.' + field
            if field in CHILDREN:
                if not isinstance(value, list) or any(not isinstance(x, dict) for x in value):
                    raise ReferenceResolutionError('REFERENCE_CHILD_ROWS_INVALID')
                children = []
                for i, child in enumerate(value):
                    child_prefix = location + f'[{i}]'
                    if field == 'libGoalTargetOutcomes':
                        child, child_proof = reader.target_outcome(child, child_prefix)
                        proof.update(child_proof)
                    child_result, child_proof = walk(child, child_prefix)
                    children.append(child_result); proof.update(child_proof)
                result[field] = children
            elif field in CODE_LOOKUPS or field in SCOPE or field in FIXED_MEANINGS or field in CONTRACT_FIELDS or field in reader.contracts or location in reader.contracts:
                result[field], proof[location] = reader.field(field, value, variant=variant, location=location)
            elif prefix.find('.libraryGoalsDFF[') >= 0 and field not in {'__FLEX_Context', '__FLEX_Context_DisplayValue'}:
                raise ReferenceResolutionError('REFERENCE_CONTRACT_REQUIRED: ' + location)
            else:
                result[field] = deepcopy(value)
        return result, proof
    for i, original in enumerate(rows):
        row = deepcopy(original)
        if operation == 'create':
            row.setdefault('PriorityCode', 'MEDIUM')
            row.setdefault('TypeCode', variant)
            row.setdefault('StatusCode', 'I')
            row.setdefault('Visible', 'ALL')
        result, proof = walk(row, str(i))
        resolved.append(result); evidence.update(proof)
    return {'version': 1, 'environment': reader.environment, 'runId': reader.run_id, 'variant': variant,
            'operation': operation, 'inputDigest': digest(rows), 'rows': resolved,
            'rowDigest': digest(resolved), 'evidence': evidence, 'referenceLocations': sorted(evidence),
            'verifiedAt': datetime.now(timezone.utc).isoformat()}


def validate_resolution(result, *, rows, environment, run_id, variant, max_age_seconds=300):
    if not isinstance(result, dict) or (result.get('environment'), result.get('runId'), result.get('variant')) != (environment, run_id, variant):
        raise ReferenceResolutionError('REFERENCE_RUN_MISMATCH')
    if result.get('rowDigest') != digest(rows) or result.get('rows') != rows:
        raise ReferenceResolutionError('REFERENCE_CAPTURE_CHANGED')
    now = datetime.now(timezone.utc)
    for proof in [result, *result.get('evidence', {}).values()]:
        if proof.get('environment') != environment or proof.get('runId') != run_id:
            raise ReferenceResolutionError('REFERENCE_RUN_MISMATCH')
        try:
            stamp = datetime.fromisoformat(proof['verifiedAt'].replace('Z', '+00:00'))
            if stamp.tzinfo is None or stamp > now + timedelta(seconds=30) or now - stamp > timedelta(seconds=max_age_seconds):
                raise ValueError()
        except (KeyError, ValueError, TypeError) as exc:
            raise ReferenceResolutionError('REFERENCE_EVIDENCE_STALE') from exc
    if set(result.get('referenceLocations', [])) != set(result.get('evidence', {})):
        raise ReferenceResolutionError('REFERENCE_EVIDENCE_REQUIRED')
    def check(row, prefix):
        for field, value in row.items():
            location = prefix + '.' + field
            if field in CHILDREN:
                for i, child in enumerate(value): check(child, location + f'[{i}]')
            elif field in CODE_LOOKUPS or field in SCOPE or field in FIXED_MEANINGS or field in CONTRACT_FIELDS or field in {'TypeId', 'TypeItemId'} or location in result.get('referenceLocations', []):
                proof = result.get('evidence', {}).get(location, {})
                if proof.get('values', {}).get(field) != value:
                    raise ReferenceResolutionError('REFERENCE_EVIDENCE_REQUIRED: ' + location)
    for i, row in enumerate(rows): check(row, str(i))
    # Observation times are verified above; exclude them from approval equality.
    stable = deepcopy(result)
    stable.pop('verifiedAt', None)
    for proof in stable['evidence'].values(): proof.pop('verifiedAt', None)
    return stable
