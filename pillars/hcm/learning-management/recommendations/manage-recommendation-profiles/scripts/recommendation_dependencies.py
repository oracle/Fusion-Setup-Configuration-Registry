"""Explicit pre-preview provider gaps; no live reads or caller-asserted passes.

Local mapping is useful even when execution is unavailable. Keep these structured
requirements in its proposal and evaluate them at REC-DEPENDENCIES before reads
or Core preview. This registry must change only with an owned provider contract.
"""
import recommendation_contract as C
import recommendation_variants as V
import recommendation_external_inputs as ExternalInputs

SOURCE = 'ora_dependency_readiness.md'

# Source-qualified native destinations; other audience providers retain their gates.
# See references/current-role-creation-phases.md.
NATIVE_CURRENT_ROLE = frozenset(('ORA_DIRECTS', 'ORA_ORGANIZATION', 'ORA_ANALYSIS'))


def validate_policy(request, policy):
    if policy is None:
        return  # Legacy/Core requests retain strict gates until a qualified binding exists.
    C.require(isinstance(policy, dict) and set(policy) == {'schemaVersion', 'criteria'}
              and type(policy['schemaVersion']) is int and policy['schemaVersion'] == 1
              and isinstance(policy['criteria'], list), 'Invalid saved-list policy version')
    expected = {i: c['sourceId'] for i, c in enumerate(request.get('profileCriteria', []))
                if c.get('sourceType') == 'ORA_FILTERED_LIST'}
    seen = set()
    for row in policy['criteria']:
        C.require(isinstance(row, dict) and set(row) == {'criterionIndex', 'listId', 'mode'}, 'Invalid assurance row')
        i = row['criterionIndex']
        C.require(type(i) is int and i in expected and i not in seen and row['listId'] == expected[i]
                  and isinstance(row['mode'], str) and row['mode'] in ('native', 'strict'),
                  'Saved-list policy does not match criteria')
        seen.add(i)
    C.require(seen == set(expected), 'Incomplete saved-list policy')


def native_current_role(kind, index, policy):
    return kind in NATIVE_CURRENT_ROLE or (kind == 'ORA_FILTERED_LIST' and policy is not None
        and any(r['criterionIndex'] == index and r['mode'] == 'native' for r in policy['criteria']))


def creation_contract(request, policy):
    """Versioned ordinary Learning Item acceptance; never reinterpret old proposals.

    Diagnostic contracts are deliberately not executable capabilities. Other
    resource scenarios retain their existing qualification until explicitly owned.
    """
    validate_policy(request, policy)
    resources = request.get('resourceConfig', [])
    criteria = request.get('profileCriteria', [])
    if (request.get('operation') == 'create' and request.get('profile', {}).get('recommendationProfileType') == C.SPECIFIC
            and criteria and all(r.get('sourceType') in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST') for r in criteria)
            and resources and all(r.get('objectCategory') == 'LEARNING_ITEMS' for r in resources)):
        C.prepare(request)
        return {'schemaVersion': 3, 'scope': 'native_file_configuration_creation',
                'required': [
                    {'stage': 'REC-LOOKUPS', 'reader': 'recommendation_native_files.qualify_schema',
                     'assertion': 'current typed schema, exact captured file and resolved input people'},
                    {'stage': 'REC-GATE', 'reader': 'recommendation_discovery.qualify/baseline',
                     'assertion': 'qualified current identity/duplicate controls and all task rules'},
                    {'stage': 'post_submit', 'reader': 'recommendation_discovery.recover',
                     'assertion': 'exact native criterion and complete linked attachment metadata'},
                    {'stage': 'post_processing', 'reader': 'recommendation_processing.processing',
                     'assertion': 'correlated terminal processing; not membership or delivery'}],
                'diagnostics': native_file_diagnostics(request)}
    if (request.get('operation') != 'create' or not policy
            or not any(r['mode'] == 'native' for r in policy['criteria'])
            or not resources or any(r.get('objectCategory') != 'LEARNING_ITEMS' for r in resources)):
        return None
    return {'schemaVersion': 2, 'scope': 'native_saved_list_learning_item_creation',
            'required': [
                {'stage': 'REC-LOOKUPS', 'reader': 'recommendation_saved_audiences.capture_native',
                 'assertion': 'current exact list and Recommendations selection access'},
                {'stage': 'REC-GATE', 'reader': 'recommendation_discovery.qualify/baseline',
                 'assertion': 'current profile metadata and qualified duplicate baseline'},
                {'stage': 'post_submit', 'reader': 'recommendation_discovery.recover',
                 'assertion': 'complete successful Core load and exact profile/children'},
                {'stage': 'post_processing', 'reader': 'recommendation_processing.processing',
                 'assertion': 'correlated automatic processing; pending or unavailable is not success'}],
            'boundedOutcomes': {'reader': 'recommendation_outcome.capture',
                                'scope': 'independently selected learner/item pairs',
                                'profileLineageSupported': False},
            'diagnostics': [
                {'assertion': 'complete effective processing audience', 'status': 'provider_unavailable'},
                {'assertion': 'originating profile lineage', 'status': 'provider_unavailable'},
                {'assertion': 'learner UI visibility', 'status': 'not_observed'}]}


def validate_creation_contract(request, policy, contract):
    if contract is not None:
        C.require(contract == creation_contract(request, policy),
                  'Native creation contract changed; rebuild the proposal')


def requirements(request, policy=None, *, creation=None):
    C.prepare(request)
    validate_policy(request, policy)
    validate_creation_contract(request, policy, creation)
    if request.get('operation') != 'create':
        return []  # Existing bounded maintenance owns its separate preservation checks.
    current_role = any(r.get('recommendationCategory') in V.CURRENT_ROLE_POPULARITY_CODES
                       for r in request.get('recommenderConfig', []))
    rows = []
    for index, criterion in enumerate(request.get('profileCriteria', [])):
        kind = criterion['sourceType']
        missing = [ExternalInputs.GAP] if ExternalInputs.applies(request) else []
        if (kind in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST')
                and (creation is None or creation.get('scope') != 'native_file_configuration_creation')):
            missing += ['supported Recommendations native creation capability and scoped identity/security qualification',
                        'current typed text-key registration and exact captured attachment qualification',
                        'supported receipt-bound configuration/linked-file readback routes']
        if current_role and not native_current_role(kind, index, policy):
            missing.append('complete destination-equivalent audience membership')
            missing.append('effective job-profile relation-type-2 read provider')
        if kind == 'ORA_FILTERED_LIST' and native_current_role(kind, index, policy):
            # Selection access is now evaluated at REC-LOOKUPS; do not require a later observation here.
            if creation is None:
                missing += ['supported receipt-bound criterion, processing, complete effective audience and outcome readback routes']
        elif kind == 'ORA_FILTERED_LIST':
            missing += ['qualified saved-list extraction transport and security parity',
                        'independent worker identity and assignment verification']
        if missing:
            rows.append({'criterionIndex': index, 'sourceType': kind,
                         'phase': 'pre_submit',
                         'status': 'provider_unavailable', 'requirements': missing,
                         'failureClass': 'catalog mismatch', 'liveReady': False})
    return rows


def evaluate(request, policy=None, *, creation=None, ticket_reader=None):
    """Rule result consumed by Core; supplied proofs cannot bypass missing readers."""
    missing = requirements(request, policy, creation=creation)
    deferred = []
    if ticket_reader is not None and ExternalInputs.applies(request):
        capability = ExternalInputs.capability(ticket_reader, request)
        if capability['status'] == 'passed':
            deferred = capability['issues']
            missing = [{**row, 'requirements': [value for value in row['requirements']
                        if value != ExternalInputs.GAP]} for row in missing]
            missing = [row for row in missing if row['requirements']]
    return {'source': SOURCE, 'status': 'blocked' if missing else 'passed',
            'issues': [{'severity': 'error', 'message':
                        'Criterion %s (%s): %s' % (r['criterionIndex'], r['sourceType'], '; '.join(r['requirements']))}
                       for r in missing] + deferred, 'changes': []}


def post_submission_requirements(request, policy=None, *, creation=None):
    """Pending native-file and current-role outcomes, not pre-preview gates or passes.

    The exact request is retained/fingerprinted by the proposal. Existing receipt
    binding and C.verify own configuration observations; effective membership
    needs its separately qualified route. No caller-supplied success flags.
    """
    C.prepare(request)
    validate_policy(request, policy)
    validate_creation_contract(request, policy, creation)
    if request.get('operation') != 'create':
        return []
    rows = []
    current_role = any(r.get('recommendationCategory') in V.CURRENT_ROLE_POPULARITY_CODES
                       for r in request.get('recommenderConfig', []))
    for index, criterion in enumerate(request.get('profileCriteria', [])):
        kind = criterion['sourceType']
        if current_role and native_current_role(kind, index, policy):
            checks = ['correlated processing and independently observed destination membership under the effective principal/security context',
                      'effective job-profile relation-type-2 coverage and resulting current-role categories; worker JobId alone is insufficient',
                      'independent recommendation outcomes; persisted configuration or processing success alone does not prove delivery']
            if kind == 'ORA_ANALYSIS':
                checks.append('exact Analysis PROCESS evaluation context, prompts, complete paging and errors; catalog access or PREVIEW results are not processing membership')
            rows.append({'criterionIndex': index, 'sourceType': kind,
                         'phase': 'post_processing', 'status': 'pending_observation',
                         'requirements': checks, 'liveReady': False})
        if kind == 'ORA_FILTERED_LIST' and native_current_role(kind, index, policy):
            processing_checks = (
                ['correlated terminal automatic processing; bounded learner/item outcomes only for independently selected assertions; '
                 'complete audience and profile lineage remain unverified'] if creation is not None else
                ['correlated terminal processing, independent complete effective membership and separate recommendation outcomes; '
                 'partial/error evidence is not success'])
            for phase, checks in (
                    ('post_submit', ['receipt-bound exact native ListId and complete persisted criteria; observe definition drift without replay']),
                    ('post_processing', processing_checks)):
                rows.append({'criterionIndex': index, 'sourceType': kind, 'phase': phase,
                             'status': 'pending_observation', 'requirements': checks, 'liveReady': False})
        if criterion['sourceType'] not in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST'):
            continue
        for phase, checks in (
                ('post_submit', ['receipt-bound profile identity and complete persisted native criterion/attachment metadata; compare exact bytes when returned']),
                ('post_processing', ['correlated processing status; complete population and delivery remain separate unverified diagnostics'])):
            rows.append({'criterionIndex': index, 'sourceType': criterion['sourceType'],
                         'phase': phase, 'status': 'pending_observation',
                         'requirements': checks, 'liveReady': False})
    return rows


def native_file_diagnostics(request):
    """Separate population claims from saved-file/configuration acceptance.

    This declares an unavailable diagnostic, never a successful business result.
    A request requiring that diagnostic cannot claim complete acceptance until
    its owning observation route supplies independent evidence.
    """
    C.prepare(request)
    if request.get('operation') != 'create':
        return []
    return [{'criterionIndex': index, 'sourceType': row['sourceType'],
             'assertion': 'complete secured effective membership and recommendation delivery',
             'status': 'provider_unavailable'}
            for index, row in enumerate(request.get('profileCriteria', []))
            if row['sourceType'] in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST')]
