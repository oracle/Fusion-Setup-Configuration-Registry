"""Pure capability selection for Goal Management create/update workflows.

Evidence is produced by trusted owning-workflow/Core metadata reads, never by
source documents. Selection is preflight only and grants no write approval.
"""
from copy import deepcopy
import hashlib
import json
import re
from goal_management_operation_contracts import CONTRACTS, provider_identity, validate_provider_metadata

PROVIDERS = ('native_hdl', 'fscr_hdl')
UNAVAILABLE = {'object_not_registered', 'operation_not_supported', 'unsupported_relationship',
               'unsupported_concurrency', 'unsupported_key'}


FAILURE_CLASSES = {'input_validation', 'catalog_or_metadata_mismatch', 'auth/authz',
                   'transport/environment', 'Fusion API', 'process_timeout',
                   'process_failed', 'artifact_persistence', 'approval_blocker'}


def _attempt_scope(context):
    if (not re.fullmatch(r'[a-f0-9]{64}', str(context.get('scopeFingerprint', '')))
            or not isinstance(context.get('operationId'), str) or not context['operationId']):
        raise ValueError('Failure evidence requires current business scope fingerprint and operation ID')
    fields = ('environment', 'object', 'operation', 'recordCount', 'requirements',
              'scopeFingerprint', 'operationId', 'packageProfile', 'projectRoot',
              'workerJourneyId', 'workerJourneyTaskId', 'planFingerprint')
    if 'targetPath' in context:
        fields += ('targetPath',)
    return hashlib.sha256(json.dumps({k: context.get(k) for k in fields},
                                    sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def record_hdl_failure(context, provider, *, failure_class, stage, evidence_ref):
    """Record a failed attempt, not an unsupported capability or write approval.

    The trusted host must reconcile any dispatched/unknown/partial operation
    before passing a fresh not_submitted context for the remaining scope.
    Every next provider still performs its own Core and owner checks.
    """
    if (not isinstance(context, dict) or context.get('object') not in CONTRACTS
            or context.get('operation') not in ('create', 'update')
            or context.get('dispatchState') != 'not_submitted'):
        raise ValueError('Fresh unsubmitted scope required; reconcile prior dispatch first')
    if provider not in ('native_hdl', 'fscr_hdl') or failure_class not in FAILURE_CLASSES:
        raise ValueError('Classified HDL provider failure is required')
    if not isinstance(stage, str) or not stage or not isinstance(evidence_ref, str) or not evidence_ref:
        raise ValueError('Failure stage and sanitized evidence reference are required')
    business_object, object_type = provider_identity(context, provider)
    if business_object is None:
        raise ValueError('Cannot record an attempt for an inapplicable provider')
    result = deepcopy(context)
    candidates = result.setdefault('candidates', {})
    if not isinstance(candidates, dict):
        raise ValueError('Provider capability evidence must be a mapping')
    prior = candidates.get(provider)
    if prior is not None:
        if not isinstance(prior, dict) or prior.get('businessObject', business_object) != business_object:
            raise ValueError('Attempted identity differs from the owning provider')
        validate_provider_metadata(context, provider, prior.get('objectType', object_type),
                                   prior.get('providerSchemaEvidence'))
    candidates[provider] = dict(state='failed', freshRead=False, businessObject=business_object,
        objectType=object_type, failureClass=failure_class, stage=stage, evidenceRef=evidence_ref,
        dispatchState='not_submitted', attemptScope=_attempt_scope(context))
    if prior is not None and 'providerSchemaEvidence' in prior:
        candidates[provider]['reportedObjectType'] = prior.get('objectType')
        candidates[provider]['providerSchemaEvidence'] = deepcopy(prior['providerSchemaEvidence'])
    return result


def metadata_preflight_blocker(context, provider, *, failure_class, evidence_ref):
    """Record an owning-operation metadata failure before load submission."""
    result = record_hdl_failure(context, provider, failure_class=failure_class,
                                stage='metadata_preflight', evidence_ref=evidence_ref)
    candidate = result['candidates'][provider]
    return {'status': 'BLOCKED', 'code': 'BLOCKED_BEFORE_LOAD_SUBMISSION',
            'stage': 'metadata_preflight', 'failureClass': failure_class,
            'provider': provider, 'businessObject': candidate['businessObject'],
            'objectType': candidate['objectType'], 'capabilityState': 'unknown',
            'dispatchState': 'not_submitted', 'loadStatus': 'not_submitted', 'requestId': None,
            'message': 'HDL preparation encountered an issue before load submission. '
                       'Use the recorded failure in the shared selector to determine the next step.',
            'capabilityContext': result}


def select_capability_route(context):
    if not isinstance(context, dict):
        raise ValueError('Capability context is required')
    for key in ('environment', 'object', 'operation', 'requirements'):
        if not context.get(key):
            raise ValueError('Missing capability context: ' + key)
    if context['operation'] not in ('create', 'update'):
        raise ValueError('Capability fallback supports create/update only')
    contracts = CONTRACTS
    if context['object'] not in contracts:
        raise ValueError('Resolve the canonical Goal Management owner')
    provider_identity(context, 'native_hdl')  # Validate package even when all attempts failed.
    count = context.get('recordCount')
    if type(count) is not int or count < 1:
        raise ValueError('Positive full-scope record count is required')
    if context.get('dispatchState') != 'not_submitted':
        raise ValueError('Reconcile prior submissions before selecting another route')
    requirements = context['requirements']
    if not isinstance(requirements, dict) or any(
        not isinstance(k, str) or not k or not isinstance(v, list) or not v
        or any(not isinstance(f, str) or not f for f in v)
        for k, v in requirements.items()
    ):
        raise ValueError('Required fields must be grouped by semantic component')
    candidates = context.get('candidates')
    if not isinstance(candidates, dict):
        raise ValueError('Provider capability evidence is required')
    requested = context.get('requestedProvider')
    if requested is not None and requested not in ('native_hdl', 'fscr_hdl'):
        raise ValueError('Unsupported explicit loader provider')
    attempts = []
    preferred = ('fscr_hdl',) if requested == 'fscr_hdl' else PROVIDERS
    failed = tuple(p for p in PROVIDERS if isinstance(candidates.get(p), dict)
                   and candidates[p].get('state') == 'failed')
    for provider in dict.fromkeys((*failed, *preferred)):
        if provider == 'native_hdl' and contracts[context['object']][0] is None:
            attempts.append({'provider': provider, 'reason': 'not_applicable'})
            continue
        candidate = candidates.get(provider)
        if candidate is None:
            return {'route': 'capability_resolution', 'status': 'PREFLIGHT_REQUIRED',
                    'nextProvider': provider, 'attempts': attempts, 'authorizesMutation': False}
        if isinstance(candidate, dict) and candidate.get('state') == 'failed':
            expected, expected_type = provider_identity(context, provider)
            if (candidate.get('failureClass') not in FAILURE_CLASSES
                    or not candidate.get('evidenceRef') or not candidate.get('stage')
                    or candidate.get('businessObject') != expected
                    or candidate.get('objectType') != expected_type
                    or candidate.get('dispatchState') != 'not_submitted'
                    or candidate.get('attemptScope') != _attempt_scope(context)):
                raise ValueError('Failed attempt evidence is incomplete or differs from current scope')
            attempts.append({'provider': provider, 'reason': 'attempt_failed',
                             'failureClass': candidate['failureClass'], 'stage': candidate['stage'],
                             'evidenceRef': candidate['evidenceRef']})
            # Both dispatch checks above require confirmed non-submission.
            # Only the next provider's independent preflight may proceed.
            if provider == 'native_hdl':
                continue
            break
        if not isinstance(candidate, dict) or candidate.get('freshRead') is not True or not candidate.get('evidenceRef'):
            raise ValueError('Fresh authoritative provider evidence is required')
        if candidate.get('state') == 'unavailable':
            if candidate.get('reason') not in UNAVAILABLE:
                raise ValueError('Resolve data, authentication, environment or ambiguous failures before fallback')
            attempts.append({'provider': provider, 'reason': candidate['reason']})
            continue
        if candidate.get('state') != 'available':
            raise ValueError('Provider capability assessment is incomplete')
        if not candidate.get('businessObject') or not candidate.get('contractRef'):
            raise ValueError('Exact registered object and operation contract are required')
        expected_object, expected_type = provider_identity(context, provider)
        if candidate['businessObject'] != expected_object:
            raise ValueError('Registered object differs from selected owner/provider')
        validate_provider_metadata(context, provider, candidate.get('objectType'),
                                   candidate.get('providerSchemaEvidence'))
        if context['operation'] not in candidate.get('operations', []):
            attempts.append({'provider': provider, 'reason': 'operation_not_supported'})
            continue
        # Owning mapper supplies semantic -> actual attribute mappings verified
        # against this provider's live writable metadata, including child fields.
        mappings = candidate.get('fieldMappings', {})
        writable = candidate.get('writableFields', {})
        missing = []
        for component, fields in requirements.items():
            for field in fields:
                mapped = mappings.get(component, {}).get(field)
                if not isinstance(mapped, dict) or mapped.get('attribute') not in writable.get(mapped.get('section'), []):
                    missing.append(component + '.' + field)
        if missing:
            attempts.append({'provider': provider, 'reason': 'fields_not_supported', 'fields': missing})
            continue
        if candidate.get('relationshipsVerified') is not True or candidate.get('keysVerified') is not True or candidate.get('concurrencyVerified') is not True:
            raise ValueError('Resolve keys, relationships and concurrency before selection')
        limit = candidate.get('maxRecords')
        if limit is not None and (type(limit) is not int or limit < 1):
            raise ValueError('Invalid verified execution limit')
        if limit is not None and count > limit:
            attempts.append({'provider': provider, 'reason': 'execution_limit_exceeded'})
            continue
        return {'route': 'data_loader',
                'status': 'READY', 'provider': provider,
                'businessObject': candidate['businessObject'],
                'objectType': candidate.get('objectType'), 'attempts': attempts,
                'selectionReason': 'capability_precedence',
                'capabilityContext': deepcopy(context)}
    if any(attempt['reason'] == 'attempt_failed' for attempt in attempts):
        return {'route': 'blocked', 'status': 'LOADER_FAILED',
                'attempts': attempts, 'authorizesMutation': False,
                'reason': 'No remaining HDL provider passed preflight. Resolve the recorded failure.'}
    return {'route': 'blocked', 'status': 'NO_SUPPORTED_MUTATION_ROUTE',
            'selectionReason': 'hdl_exhausted', 'attempts': attempts, 'authorizesMutation': False}


def validate_rest_fallback(contexts, record_counts, *, environment=None, operation=None):
    if not isinstance(contexts, dict) or not isinstance(record_counts, dict) or not record_counts or set(contexts) != set(record_counts):
        raise ValueError('Capability evidence must cover the entire mutation scope')
    for key, count in record_counts.items():
        context = contexts[key]
        if context.get('object') != key or context.get('recordCount') != count:
            raise ValueError('Capability identity/count differs from mutation scope')
        if environment is not None and context.get('environment') != environment:
            raise ValueError('Capability environment differs from mutation target')
        if operation is not None and context.get('operation') != operation:
            raise ValueError('Capability operation differs from mutation operation')
        selected = select_capability_route(context)
        if selected.get('status') != 'NEEDS_REST_CHOICE':
            raise ValueError('REST fallback requires both loaders to be unsuitable')
    raise ValueError('Explicit REST route selection is required after HDL exhaustion')
