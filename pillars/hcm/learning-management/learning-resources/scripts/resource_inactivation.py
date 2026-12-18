"""Live capability checks and qualified dependency assessments for inactivation.

No write route or caller-supplied permission flag. Unknown dependency impact
requires an exact warning-bound approval; verified unsupported usage blocks.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
import time
from urllib.parse import urlencode, urlsplit, parse_qsl
from urllib.error import HTTPError

import classroom_workflow as shared
import related_materials as materials

RESOURCES = {
    'learningTrainingSuppliers': ('trainingSupplierStatus', 'trainingSupplierId', 'trainingSupplierNumber'),
    'learningClassrooms': ('classroomStatus', 'classroomId', 'classroomNumber'),
    'learningInstructors': ('instructorStatus', 'instructorId', 'instructorNumber'),
}
STATUSES = {'ORA_ACTIVE', 'ORA_INACTIVE'}
SUPPLIER_WARNING = (
    'Dependency impact on existing classroom/instructor associations and bookings is unverified. '
    'Fusion will validate the update during processing. Successful processing does not independently '
    'prove that all dependency effects were preserved. The skill will not cancel bookings, '
    'remove associations, or reassign Sets.')
CLASSROOM_WARNING = (
    'Dependency impact on existing activities, resource associations and future bookings is unverified. '
    'Fusion will validate the update during processing. Successful processing does not independently '
    'prove that all dependency effects were preserved. The skill will not cancel bookings, '
    'remove associations, or reassign Sets.')
INSTRUCTOR_WARNING = (
    'Dependency impact on existing activities, future bookings and VILT associations is unverified. '
    'Fusion will validate the update during processing. Successful processing does not independently '
    'prove that all dependency effects were preserved. The skill will not cancel bookings, '
    'remove associations, or reassign Sets. It will not run employment-related scheduled processes.')
WARNINGS = {'learningTrainingSuppliers': SUPPLIER_WARNING,
            'learningClassrooms': CLASSROOM_WARNING, 'learningInstructors': INSTRUCTOR_WARNING}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


@dataclass(frozen=True)
class DependencyProvider:
    contract_id: str
    sources: tuple
    inspect: object
    supports_existing_usage: bool = False


# Add providers only after source/target qualification and bounded GET tests.
# No CLI, workbook, environment variable or saved approval can populate this.
QUALIFIED_PROVIDERS = {}


class InactivationBlocked(ValueError):
    def __init__(self, assessment):
        self.assessment = assessment
        super().__init__(assessment['resource'] + ': ' + assessment['reason'] + '. ' + assessment['nextAction'])


class PreservationError(ValueError):
    def __init__(self, outcome, message):
        self.verification = {'outcome': outcome, 'reason': message}
        super().__init__(message)


def dependency_warning(result):
    """Unknown impact needs exact approval, not invented dependency proof."""
    resource = result['resource']
    require(resource in WARNINGS, 'Unsupported inactivation resource')
    label = {'learningTrainingSuppliers': 'supplier', 'learningClassrooms': 'classroom',
             'learningInstructors': 'instructor'}[resource]
    result.update(outcome='eligible_with_warning', validationMode='fusion', policyVersion=1,
        reasonCode=label + '_dependency_impact_unverified',
        reason='Live ' + label + ' capability and loader checks passed; dependency impact is unverified',
        nextAction='Review the explicit unverified-impact warning and approve the exact pending load',
        warnings=[WARNINGS[resource]])
    result.pop('requiredEvidence', None)
    result.pop('contractId', None)
    result.pop('sources', None)
    result['dependency'] = {k: result[k] for k in
        ('resource', 'target', 'environment', 'principal', 'baselineFingerprint', 'observedAt')}
    result['dependency'].update(outcome='unverified', complete=False,
        reason='Dependency coverage or supported preservation behavior could not be established')
    return result


def is_inactivation_warning(result):
    return (result.get('resource') in WARNINGS
            and result.get('outcome') == 'eligible_with_warning'
            and result.get('validationMode') == 'fusion' and result.get('policyVersion') == 1
            and result.get('dependency', {}).get('outcome') == 'unverified'
            and result.get('warnings') == [WARNINGS[result['resource']]])


def supplier_warning(result):
    """Compatibility entry point for existing supplier callers."""
    require(result.get('resource') == 'learningTrainingSuppliers', 'Expected a supplier assessment')
    return dependency_warning(result)


def is_supplier_warning(result):
    return result.get('resource') == 'learningTrainingSuppliers' and is_inactivation_warning(result)


class StatusLookupError(ValueError):
    """Safe, structured evidence; never permission to bypass the supplier LOV."""
    def __init__(self, code, message, next_action, details=None):
        self.code, self.next_action, self.details = code, next_action, details or {}
        super().__init__(message)


def lookup_failure(error, path):
    status = error.http_status
    details = {'path': path, 'stage': error.stage, 'httpStatus': status,
               'frameworkVersion': '4' if error.stage == 'supplier-status-describe'
               else str(shared.transport.metadata.REST_FRAMEWORK_VERSION)}
    cause = error.__cause__
    if isinstance(cause, HTTPError):
        # Retain only diagnostic identifiers and machine-readable error codes.
        # Never persist cookies, authorization, arbitrary messages or response bodies.
        identifiers = {}
        for name in ('x-oracle-dms-ecid', 'x-oracle-dms-rid', 'x-request-id',
                     'opc-request-id', 'x-correlation-id'):
            value = cause.headers.get(name) if cause.headers else None
            if isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_.:/=+-]{1,512}', value):
                identifiers[name] = value
        details['correlationIds'] = identifiers
        try:
            raw = cause.read(65537)
            body = json.loads(raw) if len(raw) <= 65536 else None
            codes = set()
            def collect(value):
                if isinstance(value, dict):
                    for key, item in value.items():
                        if key in {'code', 'errorCode', 'o:errorCode'} and isinstance(item, (str, int)):
                            if re.fullmatch(r'[A-Za-z0-9_.:-]{1,100}', str(item)):
                                codes.add(str(item))
                        elif isinstance(item, (dict, list)):
                            collect(item)
                elif isinstance(value, list):
                    for item in value:
                        collect(item)
            collect(body)
            details['errorCodes'] = sorted(codes)
        except (OSError, ValueError, TypeError, RecursionError):
            details['errorCodes'] = []
        finally:
            cause.close()
    if status in {401, 403}:
        return StatusLookupError('status_lov_access_denied', 'Supplier Status LOV access was denied',
            'Resolve the exact LOV authentication or privilege failure; do not substitute another lookup', details)
    if status is not None and status >= 500:
        return StatusLookupError('status_lov_service_error', 'Supplier Status LOV service returned HTTP ' + str(status),
            'Have the Fusion service owner repair the supplier LOV, then rerun the recovery check', details)
    return StatusLookupError('status_lov_service_missing' if status == 404 else 'status_lov_read_failed',
        'Supplier Status LOV could not be read' + (' (HTTP ' + str(status) + ')' if status else ''),
        'Resolve the supplier LOV endpoint or transport failure, then rerun the recovery check', details)


def supplier_status_route(services, metadata):
    """Follow the status attribute's live lovResourcePath and matching LOV link.

    Framework 4 exposes the registered root LOV; v5/v9 may expose only childRef.
    A childRef alone must never synthesize a nested URL or select a lookup type.
    """
    field = 'trainingSupplierStatus'
    attr = next((a for a in metadata.get('attributes', []) if a.get('name') == field), {})
    source = metadata
    projection = 'current'
    if not attr.get('lov', {}).get('lovResourcePath'):
        source = services.status_metadata()
        projected = next((a for a in source.get('attributes', []) if a.get('name') == field), {})
        if any(projected.get(k) != attr.get(k) for k in ('name', 'type', 'updatable', 'allowChanges')):
            raise StatusLookupError('status_lov_metadata_mismatch', 'Supplier status metadata projections disagree',
                                    'Refresh the supplier describe projections before preparing a load')
        attr, projection = projected, '4'
    lov = attr.get('lov', {})
    mappings = lov.get('attributeMap', [])
    routes = lov.get('lovResourcePath')
    if (not any(m.get('source') == 'LookupCode' and m.get('target') == field for m in mappings)
            or not isinstance(routes, list) or len(routes) != 1 or not isinstance(routes[0], dict)):
        raise StatusLookupError('status_lov_metadata_missing', 'Supplier describe does not declare one Status LOV route',
                                'Expose the supplier status lovResourcePath and its LookupCode mapping in describe')
    route = routes[0]
    if route.get('resource') != 'commonLookupsLOV':
        raise StatusLookupError('status_lov_resource_unverified', 'Supplier Status LOV resource is not supported by this adapter',
                                'Qualify the newly declared supplier LOV resource before use')
    try:
        filter_text = route.get('filter', '')
        require(isinstance(filter_text, str) and filter_text.startswith('?'), 'Missing LOV filter')
        pairs = parse_qsl(filter_text[1:], keep_blank_values=True, strict_parsing=True)
        require(len(pairs) == 1 and pairs[0][0] == 'finder'
                and re.fullmatch(r'LookupTypeFinder;LookupType=[A-Z][A-Z0-9_]*', pairs[0][1]),
                'Unsupported LOV filter')
        query = dict(pairs)
    except ValueError as error:
        raise StatusLookupError('status_lov_filter_invalid', 'Supplier describe Status LOV filter is invalid or ambiguous',
                                'Repair the declared supplier LOV finder/filter') from error
    links = []
    context = source.get('@context', {})
    if not isinstance(context, dict):
        raise StatusLookupError('status_lov_links_invalid', 'Supplier describe hypermedia is malformed',
                                'Repair the supplier describe response')
    for available in (source.get('links', []), context.get('links', [])):
        if not isinstance(available, list) or not all(isinstance(link, dict) for link in available):
            raise StatusLookupError('status_lov_links_invalid', 'Supplier describe LOV links are malformed',
                                    'Repair the supplier describe response')
        for link in available:
            if link.get('rel') == 'lov' and link.get('name') == route['resource'] and link not in links:
                links.append(link)
    if len(links) != 1:
        raise StatusLookupError('status_lov_link_ambiguous' if links else 'status_lov_link_missing',
                                'Supplier describe must advertise one matching Status LOV link',
                                'Repair or refresh the describe LOV links; no endpoint is inferred')
    path = '/fscmRestApi/resources/11.13.18.05/commonLookupsLOV'
    try:
        href = links[0].get('href')
        require(isinstance(href, str), 'Missing LOV href')
        config = services.config()
        materials.validate_destination(href, config['host'])
        parsed = urlsplit(href)
        require(parsed.path == path and not parsed.query and not parsed.fragment
                and links[0].get('kind', 'collection') == 'collection', 'Unsupported LOV link')
    except ValueError as error:
        raise StatusLookupError('status_lov_link_invalid', 'Supplier Status LOV link is outside the approved declared resource',
                                'Repair the supplier describe LOV link') from error
    return path, query, {'path': path, 'query': query, 'describeProjection': projection,
                         'describeFingerprint': fingerprint(source)}


def pages(services, path, query=None):
    """Bounded Core GETs; errors and repeated pages never establish no usage."""
    config = services.config()
    rows, seen, offset, started = [], set(), 0, time.monotonic()
    for _ in range(20):
        require(time.monotonic() - started < 120, 'Inactivation lookup time limit reached')
        params = {**(query or {}), 'onlyData': 'true', 'limit': 100, 'offset': offset}
        url = config['host'] + path + '?' + urlencode(params)
        materials.validate_destination(url, config['host'])
        body = shared.transport.get_json(url, config['auth'], stage='resource-inactivation-read')
        items = body.get('items')
        require(isinstance(items, list) and type(body.get('hasMore')) is bool,
                'Incomplete inactivation lookup response')
        require(body.get('offset', offset) == offset, 'Inactivation lookup offset changed')
        digest = fingerprint(items)
        require(not items or digest not in seen, 'Inactivation lookup pagination repeated')
        seen.add(digest)
        rows.extend(items)
        if not body['hasMore']:
            return rows
        require(items, 'Inactivation lookup pagination did not advance')
        offset += len(items)
    raise ValueError('Inactivation lookup page limit reached')


def status_codes(services, resource, current, metadata, *, evidence=None):
    """Use the supplier's describe-declared LOV, never a hardcoded fallback."""
    field = RESOURCES[resource][0]
    attr = next((a for a in metadata.get('attributes', []) if a.get('name') == field), {})
    lov = attr.get('lov', {})
    if not any(m.get('source') == 'LookupCode' and m.get('target') == field
            for m in lov.get('attributeMap', [])):
        raise StatusLookupError('status_lov_metadata_missing', 'Status LOV mapping is unverified',
                                'Refresh the writable status attribute and its LookupCode mapping')
    if resource in {'learningInstructors', 'learningClassrooms'}:
        rows = pages(services, '/fscmRestApi/resources/11.13.18.05/commonLookupsLOV',
                     {'finder': 'LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS'})
    else:
        path = materials.API + resource + '/describe'
        try:
            path, query, proof = supplier_status_route(services, metadata)
            rows = pages(services, path, query)
            if evidence is not None:
                evidence.update(proof)
        except shared.loader.DataLoadError as error:
            raise lookup_failure(error, path) from error
        except StatusLookupError:
            raise
        except ValueError as error:
            raise StatusLookupError('status_lov_incomplete', 'Supplier Status LOV response is incomplete',
                'Repair the incomplete LOV or pagination response; no load is allowed', {'path': path}) from error
    complete = rows and all(isinstance(r, dict) and isinstance(r.get('LookupCode'), str) and r['LookupCode'] for r in rows)
    if not complete and resource == 'learningTrainingSuppliers':
        raise StatusLookupError('status_lov_incomplete', 'Supplier Status LOV is empty or incomplete',
                                'Repair the supplier LOV response before preparing a load', {'path': path})
    require(complete, 'Status LOV is empty or incomplete')
    codes = {r['LookupCode'] for r in rows}
    if resource == 'learningTrainingSuppliers' and not STATUSES <= codes:
        raise StatusLookupError('status_lov_lifecycle_values_missing', 'Supplier Status LOV did not confirm both Active and Inactive',
            'Repair the supplier LOV until it returns ORA_ACTIVE and ORA_INACTIVE', {'path': path, 'codes': sorted(codes)})
    return codes


def assess(flow, resource, current, metadata, changes):
    field, key, number = RESOURCES[resource]
    if changes.get(field) != 'ORA_INACTIVE':
        return None
    state = flow.state
    result = {'resource': resource, 'target': state['target'], 'environment': state['environment'],
              'principal': state['principal'], 'identity': {k: current['values'][k] for k in (key, number)},
              'currentStatus': current['values'].get(field), 'proposedStatus': 'ORA_INACTIVE',
              'baselineFingerprint': fingerprint(current), 'observedAt': datetime.now(timezone.utc).isoformat(),
              'outcome': 'unverified', 'reason': '',
              'nextAction': 'Resolve the missing capability or qualified dependency evidence, then prepare a fresh preview',
              'warnings': [
                  'Inactivate this resource. Existing bookings, resource associations, Set ownership, '
                  'DFF values, materials and VILT accounts will not be automatically cancelled, removed or reassigned.']}
    capabilities_ready = False
    try:
        require(current['values'].get(field) == 'ORA_ACTIVE', 'Inactivation requires a verified Active baseline')
        attr = next((a for a in metadata.get('attributes', []) if a.get('name') == field), {})
        require('PATCH' in {a.get('method') for a in metadata.get('item', {}).get('actions', [])}
                and attr.get('updatable') is True and attr.get('allowChanges') == 'always',
                'Fusion does not advertise a writable status PATCH contract')
        lookup = {}
        codes = status_codes(flow.services, resource, current, metadata, evidence=lookup)
        result['statusCodes'] = sorted(codes)
        if lookup:
            result['statusLookup'] = lookup
        require('ORA_INACTIVE' in codes,
                'Inactive is not confirmed by the live resource Status LOV')
        from learning_resource_template import metadata as loader_metadata
        schema = loader_metadata.load_business_object_schema(resource, flow.services.config(),
            allow_aliases=False, allow_attribute_schema_fallback=False)
        require(schema.discriminator == resource, 'Inactivation loader business object mismatch')
        columns = schema.sections_by_discriminator[resource].attribute_names
        require({field, key, number, 'RestAction'} <= set(columns),
                'Registered loader status or stable update-key mapping is missing')
        result['loaderFields'] = sorted(columns)
        result['metadataFingerprint'] = fingerprint(metadata)
        result['loaderFingerprint'] = fingerprint({'attributes': schema.attributes.get(resource),
                                                   'component': schema.components.get(resource)})
        capabilities_ready = True
        provider = QUALIFIED_PROVIDERS.get(resource)
        if resource == 'learningTrainingSuppliers' and provider is None:
            result.update(reasonCode='supplier_dependency_contract_unqualified',
                requiredEvidence=['Complete inbound relationship coverage, including classrooms and instructors',
                                  'Verified data-scope completeness; empty secured collections are insufficient',
                                  'Deployed Fusion status-transition and existing booking/association preservation behavior'],
                nextAction='Qualify the supplier dependency reader and preservation contract against the deployed Fusion service, then prepare a fresh preview')
        require(isinstance(provider, DependencyProvider) and provider.contract_id and provider.sources
                and callable(provider.inspect),
                'Dependency behavior is unverified for this resource; qualify its Fusion booking/dependency provider')
        usage = provider.inspect(flow.services, current)
        require(isinstance(usage, dict) and usage.get('complete') is True and usage.get('baselineFingerprint') == fingerprint(current)
                and all(usage.get(k) == result[k] for k in ('resource', 'target', 'environment', 'principal')),
                'Dependency evidence is incomplete or belongs to another resource, baseline, target or user')
        stamp = datetime.fromisoformat(usage['observedAt'].replace('Z', '+00:00'))
        require(0 <= (datetime.now(timezone.utc) - stamp).total_seconds() <= 3600,
                'Dependency evidence is stale or future-dated')
        preservation = {'bookings', 'associations', 'dff', 'materials'}
        if resource == 'learningInstructors':
            preservation.add('vilt')
        require(usage.get('outcome') in {'no_usage', 'existing_usage', 'blocked', 'unverified'}
                and isinstance(usage.get('preserve'), dict) and preservation <= set(usage['preserve']),
                'Dependency provider omitted usage or preservation evidence')
        result.update(contractId=provider.contract_id, sources=list(provider.sources), dependency=usage)
        if usage['outcome'] in {'blocked', 'unverified'}:
            result.update(outcome=usage['outcome'], reason='Fusion dependency assessment: ' + usage['outcome'])
            if usage['outcome'] == 'unverified':
                dependency_warning(result)
        elif usage['outcome'] == 'existing_usage' and not provider.supports_existing_usage:
            result.update(outcome='blocked', reason='Existing usage is not qualified for inactivation by this Fusion contract')
            dependency_warning(result)
        else:
            result.update(outcome='eligible', reason='Live status, loader and qualified dependency checks passed')
            result['nextAction'] = 'Review the impact warning and approve the exact pending load'
            result['warnings'].append('Dependency assessment: ' + usage['outcome'] + '. Review the impact before approval.')
    except (ValueError, KeyError, TypeError, shared.loader.DataLoadError) as error:
        authentication_failure = (isinstance(error, shared.loader.DataLoadError)
                                  and (error.stage == 'authentication' or error.http_status == 401))
        if capabilities_ready and not authentication_failure:
            return dependency_warning(result)
        result['reason'] = (str(error) if isinstance(error, ValueError) else
                            'Inactivation capability or dependency evidence could not be verified')
        if isinstance(error, StatusLookupError):
            result.update(reasonCode=error.code, nextAction=error.next_action, diagnostics=error.details)
    return result


def prepare(flow, resource, current, metadata, changes):
    result = assess(flow, resource, current, metadata, changes)
    if result is not None:
        flow.state['inactivationAssessment'] = result
        if result['outcome'] != 'eligible' and not is_inactivation_warning(result):
            raise InactivationBlocked(result)
    else:
        flow.state.pop('inactivationAssessment', None)
    return result


def revalidate(flow, plan):
    previous = plan.get('inactivation')
    if not previous:
        return
    for observed in (previous['observedAt'], previous['dependency']['observedAt']):
        stamp = datetime.fromisoformat(observed.replace('Z', '+00:00'))
        require(0 <= (datetime.now(timezone.utc) - stamp).total_seconds() <= 3600,
                'Inactivation assessment expired; prepare a fresh preview')
    current = flow.services.snapshot(flow.state['number'], flow.state['id'])
    require(fingerprint(current) == previous['baselineFingerprint'], 'Resource changed; prepare a new inactivation preview')
    fresh = prepare(flow, previous['resource'], current, flow.services.metadata(), plan['changes'])
    stable = lambda r: {k: v for k, v in r.items() if k != 'observedAt'}
    a, b = stable(previous), stable(fresh)
    a['dependency'] = stable(a['dependency']); b['dependency'] = stable(b['dependency'])
    require(a == b, 'Inactivation capability or dependencies changed; prepare a fresh preview and obtain approval again')


def verify_preservation(flow, plan):
    assessment = plan.get('inactivation')
    if not assessment:
        return
    if is_inactivation_warning(assessment):
        return {'outcome': 'unverified', 'reason': WARNINGS[assessment['resource']]}
    def verified(value, message, outcome='unverified'):
        if not value:
            raise PreservationError(outcome, message)
    provider = QUALIFIED_PROVIDERS.get(assessment['resource'])
    verified(isinstance(provider, DependencyProvider) and provider.contract_id == assessment['contractId'],
            'Inactivation dependency provider changed; reconcile without replay')
    current = flow.services.snapshot(flow.state['number'], flow.state['id'])
    after = provider.inspect(flow.services, current)
    verified(isinstance(after, dict) and isinstance(after.get('observedAt'), str),
            'Inactivation preservation readback is incomplete; reconcile without replay')
    stamp = datetime.fromisoformat(after['observedAt'].replace('Z', '+00:00'))
    verified(0 <= (datetime.now(timezone.utc) - stamp).total_seconds() <= 3600,
            'Inactivation preservation readback is stale; reconcile without replay')
    verified(after.get('complete') is True and after.get('baselineFingerprint') == fingerprint(current)
            and all(after.get(k) == assessment[k] for k in ('resource', 'target', 'environment', 'principal')),
            'Inactivation preservation readback is incomplete or mismatched; reconcile without replay')
    verified(after.get('preserve') == assessment['dependency']['preserve'],
             'Inactivation preservation readback mismatch; retain load result and reconcile without replay', 'mismatch')
    return {'outcome': 'verified', 'contractId': assessment['contractId']}
