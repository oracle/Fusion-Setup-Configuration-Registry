"""SPL same-file linkage for explicit or Fusion-generated business numbers.

No transport or approval. Persist initialization before collecting bound evidence.
Import keys do not identify a REST item or make submission safe to repeat.
"""
from copy import deepcopy
import json
from pathlib import Path
import re
import uuid

from catalog_access import binding, fingerprint
from community_create_resolver import REPO
from self_paced_run_state import persist

KEY = 'SelfPacedImportKey'
MODE = 'import_key_explicit_number'
GENERATED_MODE = 'import_key_fusion_generated'
REGISTRATION_VERSION = 5
QUALIFICATION_VERSION = 3
GENERATED_REGISTRATION_VERSION = 7
GENERATED_QUALIFICATION_VERSION = 5
REGISTRY = 'state/manage-self-paced-learning/create-linkage.json'


def generated(request):
    return request.get('create_linkage') == GENERATED_MODE


def version(request):
    return GENERATED_REGISTRATION_VERSION if generated(request) else REGISTRATION_VERSION


def qualification_version(request):
    return GENERATED_QUALIFICATION_VERSION if generated(request) else QUALIFICATION_VERSION


def generated_contract(contract):
    """Recognize only the current generated contract, never historical evidence."""
    return (isinstance(contract, dict)
            and contract.get('version') == GENERATED_REGISTRATION_VERSION
            and contract.get('linkage') == KEY)


def matching_identity(request):
    return KEY if generated(request) else 'learningItemNumber'


def selected(request):
    """Reject an incomplete mode/key pair, including keys on existing-item work."""
    mode = request.get('create_linkage')
    inputs = request.get('inputs', {})
    if not isinstance(inputs, dict):
        raise ValueError('SPL-LINKAGE: structured inputs required')
    key = inputs.get(KEY)
    if mode is None and KEY not in inputs:
        return False  # Historical number-based requests retain their contract.
    if (mode not in (MODE, GENERATED_MODE) or request.get('operation') != 'create'
            or request.get('task') != 'manage-self-paced-learning'
            or not isinstance(key, str) or not re.fullmatch(r'SPL_[0-9a-f]{32}', key)):
        raise ValueError('SPL-LINKAGE: explicit create mode and retained generated key required')
    if generated(request) and ('learningItemNumber' in inputs or request.get('object_key') is not None
                               or request.get('object_id') is not None):
        raise ValueError('SPL-LINKAGE: Fusion-generated mode must omit both business identities')
    return True



def attempt_identity(request):
    """Stable project-wide attempt key; it is not a REST item identity."""
    if generated(request):
        return 'import:' + request['inputs'][KEY]
    number = request.get('object_key') or request.get('inputs', {}).get('learningItemNumber')
    if not isinstance(number, str) or not number.strip():
        raise ValueError('SPL-LINKAGE: exact attempt identity required')
    return 'number:' + number


def item_scope(request):
    """Minimum business identity retained for same-item recovery checks."""
    inputs = request.get('inputs', {})
    return {k: v for k, v in {
        'environment': request.get('environment'), 'host': request.get('host'),
        'operation': request.get('operation'),
        'object_key': request.get('object_key') or inputs.get('learningItemNumber'),
        'object_id': request.get('object_id'),
        'title': request.get('generated_title') or request.get('title') or inputs.get('learningItemTitle'),
    }.items() if v is not None}


def same_item(request, previous):
    """Allow only provably independent work; unknown identity stays scoped for recovery."""
    current, prior = item_scope(request), item_scope(previous)
    if any(current.get(k) and prior.get(k) and current[k] != prior[k]
           for k in ('environment', 'host')):
        return False
    for key in ('object_key', 'object_id'):
        if current.get(key) is not None and prior.get(key) is not None:
            return str(current[key]) == str(prior[key])
    # A numberless POST creates a new identity; it cannot replay a PATCH to a
    # known existing item. Exact request/row and generated-title reservations
    # remain enforced by the caller. Unknown legacy operations stay conservative.
    for create, existing in ((current, prior), (prior, current)):
        if (create.get('operation') == 'create'
                and not create.get('object_key') and not create.get('object_id')
                and existing.get('operation') in ('activate', 'update')
                and (existing.get('object_key') or existing.get('object_id'))):
            return False
    if current.get('operation') == 'create' and prior.get('operation') == 'create':
        if current.get('title') and prior.get('title'):
            return current['title'] == prior['title']
    return True  # Do not infer an unrelated item from an incomplete legacy record.


def parent_row(request, business):
    return {**business, KEY: request['inputs'][KEY]} if selected(request) else dict(business)


def content_row(request, decision):
    # Fusion matches a populated LOCAL/PARENT number before consulting user keys.
    # Keep both rows on that same identity even when a shared import key exists.
    routing = {} if generated(request) else {'learningItemNumber': decision['number']}
    if selected(request):
        routing[KEY] = request['inputs'][KEY]
    if decision.get('meaning') in ('Assessment', 'Observation Checklist'):
        return {**routing, 'RestAction': 'POST', 'type': decision['content_type'],
                **{k: decision['questionnaire'][k] for k in ('questionnaireId', 'questionnaireCode', 'questionnaireVersion')}}
    return {**routing, 'RestAction': 'POST', 'type': decision['content_type'],
            'sourceLaunchURL': decision['url'], **decision['options']}


def initialize(request, project, output):
    """Atomically retain a project-unique key; interrupted output reuses the claim.

    The registry is written first through the existing Core persistence service.
    An interrupted registry write cannot leave an executable output. A held lock
    or malformed retained file fails closed; do not silently replace either.
    """
    import self_paced_state as state
    project = Path(project).resolve(strict=True)
    project.relative_to(REPO / 'project')
    if project == REPO / 'project':
        raise ValueError('SPL-LINKAGE: select one project')
    output = Path(output)
    if output.is_symlink():
        raise ValueError('SPL-LINKAGE: output must not be a symlink')
    output = output.resolve()
    output.relative_to(project)
    registry_path = project / REGISTRY
    registry_path.resolve().relative_to(project)
    if output == registry_path or output == project or registry_path.is_symlink():
        raise ValueError('SPL-LINKAGE: distinct request and registry paths required')
    value = deepcopy(request)
    if (value.get('operation') != 'create' or value.get('task') != 'manage-self-paced-learning'
            or value.get('artifact_sha256') is not None
            or value.get('create_linkage') not in (None, MODE, GENERATED_MODE)):
        raise ValueError('SPL-LINKAGE: initialize only a new SPL create before evidence/approval')
    if generated(value) and ('learningItemNumber' in value.get('inputs', {}) or value.get('object_key') is not None):
        raise ValueError('SPL-LINKAGE: generated numbering conflicts with supplied identity')
    supplied = value.get('inputs', {}).pop(KEY, None)
    value.pop('create_linkage', None)
    mode = MODE if 'learningItemNumber' in value.get('inputs', {}) or value.get('object_key') is not None else GENERATED_MODE
    # Validate the numberless shape with a temporary key, never persisted or submitted.
    probe = deepcopy(value)
    if mode == GENERATED_MODE:
        probe['create_linkage'] = mode
        probe['inputs'][KEY] = 'SPL_' + '0' * 32
    state.proposed(probe)
    binding(value)
    claim = fingerprint({k: value[k] for k in ('host', 'environment', 'principal', 'runbook_ref', 'row_id')})
    digest = fingerprint(value)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    lock = registry_path.with_suffix('.lock')
    lock.mkdir()  # Exclusive; never steal an interrupted/concurrent initialization.
    try:
        registry = json.loads(registry_path.read_text()) if registry_path.exists() else {'version': 1, 'requests': {}}
        if registry.get('version') != 1 or not isinstance(registry.get('requests'), dict):
            raise ValueError('SPL-LINKAGE: invalid retained registry; reconcile without regenerating keys')
        claims = registry['requests']
        keys = []
        for record in claims.values():
            if (not isinstance(record, dict) or set(record) != {'intent_fingerprint', 'key'}
                    or not re.fullmatch(r'[0-9a-f]{64}', str(record['intent_fingerprint']))
                    or not re.fullmatch(r'SPL_[0-9a-f]{32}', str(record['key']))):
                raise ValueError('SPL-LINKAGE: malformed retained claim')
            keys.append(record['key'])
        if len(keys) != len(set(keys)):
            raise ValueError('SPL-LINKAGE: duplicate retained keys')
        existing = claims.get(claim)
        if existing:
            if existing['intent_fingerprint'] != digest or supplied not in (None, existing['key']):
                raise ValueError('SPL-LINKAGE: changed request; retain history and use a new request identity')
            key = existing['key']
        else:
            if supplied is not None:
                raise ValueError('SPL-LINKAGE: supplied key has no retained initialization claim')
            key = 'SPL_' + uuid.uuid4().hex
            if key in keys:
                raise ValueError('SPL-LINKAGE: duplicate generated key; no automatic regeneration')
        value['create_linkage'] = mode
        value['inputs'][KEY] = key
        state.proposed(value)
        if output.exists() and json.loads(output.read_text()) != value:
            raise ValueError('SPL-LINKAGE: preserve existing request; output differs')
        if not existing:
            claims[claim] = {'intent_fingerprint': digest, 'key': key}
            persist(registry_path, registry, project)
        if not output.exists():
            persist(output, value, project)
        return value
    finally:
        lock.rmdir()
