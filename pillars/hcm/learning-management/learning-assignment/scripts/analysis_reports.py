"""Private Analysis report identities and native assignment criteria.

The workflow owns catalog access, authentication and report evaluation. These
helpers validate its observations; a digest does not authenticate evidence.
No report is created, executed, flattened to Person rows or submitted here.
The declared Core callback performs only the source-qualified catalog POST query.
Catalog presence never establishes report execution or population eligibility.
"""
from copy import deepcopy
from datetime import datetime, timezone
import math
import hashlib
import json
import time
from io import BytesIO
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

TYPE = 'ORA_DEST_ANALYSIS'
OWNER = 'resolve_assignment_analysis_report'
ROOT = 'learningAssignmentProfiles'
CHILD = 'learningAssignmentProfileCriteria'
PATH = '/hcmRestApi/redwood/11.13.18.05/analysisReportList'


class ReportError(ValueError):
    def __init__(self, code, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(code)


def browse(*, context, identity, core_query, search_term='', offset=0,
           expected_folder=None, seen_names=(), timeout_seconds=15):
    """One private catalog page for selection; never a resolved report or roster.

    The host retains the returned offset/folder for More and calls resolve() on
    selection. A short page may still have a successor (server limit+1 behavior).
    An empty page is inconclusive because the service can hide BI errors.
    """
    try:
        _context(context, require_learning=False)
        if (identity != {'userName': context['principal'], 'source': 'verified_oauth_subject'}
                or not callable(core_query) or not isinstance(search_term, str)
                or len(search_term) > 255 or any(ord(c) < 32 for c in search_term)
                or type(offset) is not int or offset < 0
                or type(timeout_seconds) not in (int, float)
                or not math.isfinite(timeout_seconds) or not 0 < timeout_seconds <= 60):
            raise ValueError()
        if expected_folder is not None:
            folder_path(expected_folder)
        if not isinstance(seen_names,(list,tuple)) or len(seen_names)>2600:
            raise ValueError()
        previous={report_name(name) for name in seen_names}
        if len(previous)!=len(seen_names) or offset != len(previous):
            raise ValueError()
        if offset and expected_folder is None:
            raise ValueError()
    except (TypeError, ValueError):
        raise ReportError('ANALYSIS_BROWSE_INPUT_REQUIRED', 'input_validation') from None
    try:
        payload = core_query(context['origin'] + PATH,
            {'offset': offset, 'limit': 25, 'searchTerm': search_term}, timeout=timeout_seconds)
    except TimeoutError:
        raise ReportError('ANALYSIS_LOOKUP_TIMEOUT', 'process_timeout') from None
    except Exception as exc:
        status = getattr(exc, 'code', getattr(exc, 'status_code', None))
        failure = ('auth/authz' if isinstance(exc, PermissionError) or status in (401, 403)
                   else 'fusion_api' if isinstance(status, int) and 400 <= status < 600
                   else 'transport/environment')
        raise ReportError('ANALYSIS_CATALOG_READ_FAILED', failure) from None
    try:
        folder = folder_path(payload['analysisReportPath'])
        rows = payload['analysisReports']
        if (not isinstance(rows, list) or len(rows) > 26
                or any(payload.get(k) for k in ('error', 'errors', 'fault'))):
            raise ValueError()
        choices, names = [], set(previous)
        for row in rows:
            name = report_name(row['analysisReportName'])
            if name in names:
                raise ReportError('ANALYSIS_CATALOG_DUPLICATE')
            names.add(name)
            if (not isinstance(row['owner'], str) or not isinstance(row['lastModifiedDate'], str)
                    or not row['lastModifiedDate'].strip()):
                raise ValueError()
            choices.append({k: row[k] for k in ('analysisReportName', 'owner', 'lastModifiedDate')})
    except ReportError:
        raise
    except (KeyError, TypeError, ValueError):
        raise ReportError('ANALYSIS_CATALOG_RESPONSE_INVALID', 'fusion_api') from None
    if expected_folder is not None and folder != expected_folder:
        raise ReportError('ANALYSIS_FOLDER_CHANGED')
    return {'context': deepcopy(context), 'folderPath': folder, 'choices': choices,
            'observed_at': datetime.now(timezone.utc).isoformat(),
            'search_term': search_term, 'offset': offset,
            'next_offset': offset + len(rows) if rows else None,
            'seen_names': list(seen_names)+[row['analysisReportName'] for row in choices],
            'catalog_complete': False, 'requires_exact_resolution': True,
            'status': 'available' if choices else 'unresolved',
            'warnings': ['EMPTY_CATALOG_IS_INCONCLUSIVE'] if not rows else []}


def assess_definition(content, *, person_id_bindings):
    """Inspect supplied analysis XML; no I/O or live-report attestation.

    Bindings are provider-qualified (subject area, exact column expression)
    pairs, never user captions, guessed aliases or arbitrary numeric columns.
    No live definition reader is qualified by this helper. Unknown XML shapes
    remain unverified; only complete simple subject-area criteria are assessed.
    """
    def result(status, code):
        return {'status': status, 'code': code, 'scope': 'supplied_definition_only',
                'live_verified': False, 'report_execution_verified': False}
    if not person_id_bindings:
        return result('Unable to verify', 'PERSON_ID_MAPPING_REQUIRED')
    try:
        bindings = set(person_id_bindings)
        if any(not isinstance(b, tuple) or len(b) != 2
               or any(not isinstance(v, str) or not v.strip() for v in b) for b in bindings):
            raise ValueError()
        if not isinstance(content, bytes) or not content or len(content) > 2 * 1024 * 1024:
            raise ValueError()
        # Reject DTDs/entities, including UTF-16 input, before parsing.
        text = content.decode('utf-8-sig')
        if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
            raise ValueError()
        namespaces={}
        for _,(prefix,uri) in ET.iterparse(BytesIO(content),events=('start-ns',)):
            if prefix in namespaces and namespaces[prefix]!=uri:
                raise ValueError()
            namespaces[prefix]=uri
        root = ET.fromstring(text)
        ns = {'saw': 'com.siebel.analytics.web/report/v1.1',
              'sawx': 'com.siebel.analytics.web/expression/v1.1'}
        xsi = '{http://www.w3.org/2001/XMLSchema-instance}type'
        if root.tag != '{' + ns['saw'] + '}report':
            raise ValueError()
        criteria = root.findall('saw:criteria', ns)
        if len(criteria) != 1:
            raise ValueError()
        criteria = criteria[0]
        def type_name(element,expected_namespace):
            value=element.get(xsi,'').split(':')
            if len(value)!=2 or namespaces.get(value[0])!=expected_namespace:
                raise ValueError()
            return value[1]
        kind = type_name(criteria,ns['saw'])
        if kind == 'sqlCriteria':
            return result('Invalid', 'ANALYSIS_SUBJECT_AREA_REQUIRED')
        area = criteria.get('subjectArea', '').strip('"')
        if kind != 'simpleCriteria' or not area:
            raise ValueError()
        allowed = {expression for subject, expression in bindings if subject == area}
        if not allowed:
            return result('Unable to verify', 'PERSON_ID_MAPPING_REQUIRED')
        columns = criteria.find('saw:columns', ns)
        if columns is None:
            raise ValueError()
        expressions = []
        for column in columns:
            if column.tag != '{' + ns['saw'] + '}column':
                raise ValueError()
            formulas = column.findall('saw:columnFormula/sawx:expr', ns)
            if len(formulas) != 1 or type_name(formulas[0],ns['sawx']) != 'sqlExpression':
                raise ValueError()
            expressions.append((formulas[0].text or '').strip())
        return (result('Valid', 'PERSON_ID_PROJECTION_PRESENT') if allowed.intersection(expressions)
                else result('Invalid', 'PERSON_ID_PROJECTION_MISSING'))
    except (ValueError, TypeError, UnicodeError, ET.ParseError):
        return result('Unable to verify', 'ANALYSIS_DEFINITION_UNREADABLE')


def _context(context, *, require_learning=True):
    if (not isinstance(context, dict) or any(not isinstance(context.get(k), str)
            or not context[k].strip() for k in
            ('origin', 'environment', 'principal', 'evaluate_as') +
            (('learning_item',) if require_learning else ()))):
        raise ValueError()
    origin = urlsplit(context['origin'])
    if (origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
            or origin.path or origin.query or origin.fragment):
        raise ValueError()
    origin.port


def resolve(reference, *, context, identity, core_query, now=None, identifier_kind=None,
            max_pages=40, timeout_seconds=60, clock=time.monotonic):
    """Resolve a name or full catalog path with two positive configured-folder reads.

    Call only at resolve_assignment_analysis_report after workflow identity,
    privilege and target checks. core_query(url, body, timeout=...) is the host's
    existing Core REST POST adapter: same session, no redirects or transport retries (Core may refresh
    authentication once), JSON response or exception on any HTTP/transport failure.

    The server can return limit+1 rows, and can swallow BI failures as empty
    lists. Advance by actual count; absence is inconclusive, never permission
    evidence or an empty learner population. Stop once the unique folder/name
    is witnessed, then independently repeat its search. No catalog-completeness
    claim is made. The configured folder has unique direct-child names.
    """
    now = datetime.now(timezone.utc) if now is None else now
    try:
        requested = report_reference(reference, identifier_kind=identifier_kind)
        _context(context)
        if (identity != {'userName': context['principal'], 'source': 'verified_oauth_subject'}
                or not callable(core_query) or not isinstance(now, datetime) or now.utcoffset() is None
                or type(max_pages) is not int or not 1 <= max_pages <= 100
                or type(timeout_seconds) not in (int, float) or not math.isfinite(timeout_seconds)
                or not 0 < timeout_seconds <= 120):
            raise ValueError()
    except (TypeError, ValueError, AttributeError):
        raise ReportError('ANALYSIS_LOOKUP_INPUT_REQUIRED', 'input_validation') from None
    started = clock()
    folder = None

    def find():
        nonlocal folder
        offset = 0
        seen = set()
        for _ in range(max_pages):
            remaining = timeout_seconds - (clock() - started)
            if remaining <= 0:
                raise ReportError('ANALYSIS_LOOKUP_TIMEOUT', 'process_timeout')
            try:
                payload = core_query(context['origin'] + PATH,
                    {'offset': offset, 'limit': 25, 'searchTerm': requested['reportName']},
                    timeout=min(15, remaining))
            except TimeoutError:
                raise ReportError('ANALYSIS_LOOKUP_TIMEOUT', 'process_timeout') from None
            except Exception as exc:
                # Core preserves the redacted HTTP/auth diagnostic in its audit.
                status = getattr(exc, 'code', getattr(exc, 'status_code', None))
                failure = ('auth/authz' if isinstance(exc, PermissionError) or status in (401, 403)
                           else 'fusion_api' if isinstance(status, int) and 400 <= status < 600
                           else 'transport/environment')
                raise ReportError('ANALYSIS_CATALOG_READ_FAILED', failure) from None
            if clock() - started > timeout_seconds:
                raise ReportError('ANALYSIS_LOOKUP_TIMEOUT', 'process_timeout')
            try:
                current_folder = folder_path(payload['analysisReportPath'])
                rows = payload['analysisReports']
                if (not isinstance(rows, list) or len(rows) > 26
                        or any(payload.get(k) for k in ('error', 'errors', 'fault'))):
                    raise ValueError()
                if folder is not None and current_folder != folder:
                    raise ReportError('ANALYSIS_FOLDER_CHANGED')
                if requested['folderPath'] is not None and current_folder != requested['folderPath']:
                    raise ReportError('ANALYSIS_REPORT_FOLDER_MISMATCH', 'input_validation')
                folder = current_folder
                match = None
                for row in rows:
                    name = report_name(row['analysisReportName'])
                    if name in seen:
                        raise ReportError('ANALYSIS_CATALOG_DUPLICATE')
                    seen.add(name)
                    if any(not isinstance(row.get(k), str) for k in ('owner', 'lastModifiedDate')):
                        raise ValueError()
                    if not row['lastModifiedDate'].strip():
                        raise ValueError()
                    if name == requested['reportName']:
                        match = {k: row[k] for k in ('analysisReportName', 'owner', 'lastModifiedDate')}
                if match is not None:
                    return match
                if not rows:
                    raise ReportError('ANALYSIS_REPORT_UNRESOLVED')
                offset += len(rows)
            except ReportError:
                raise
            except (KeyError, TypeError, ValueError, AttributeError):
                raise ReportError('ANALYSIS_CATALOG_RESPONSE_INVALID', 'fusion_api') from None
        raise ReportError('ANALYSIS_CATALOG_LIMIT', 'process_timeout')

    first = find()
    if find() != first:
        raise ReportError('ANALYSIS_REPORT_CHANGED')
    body = {'owner': OWNER, 'status': 'resolved', 'context': deepcopy(context),
            'observed_at': now.isoformat(), 'complete': True, 'catalog_access_verified': True,
            'catalog': {'path': PATH, 'repeat_verified': True, 'enumeration_complete': False,
                        'metadata': first},
            'report': {'reportName': requested['reportName'], 'folderPath': folder,
                       'reportPath': folder + '/' + requested['reportName']}}
    return dict(body, evidence_digest=_digest(body))


def _digest(value):
    # Same canonical private-evidence encoding as profile_audience.digest.
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def report_name(value):
    """Preserve the exact catalog name, separately from its configured folder."""
    if (not isinstance(value, str) or not value.strip() or len(value) > 255
            or value in {'.', '..'} or '/' in value or '\\' in value
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise ValueError('ANALYSIS_REPORT_NAME_REQUIRED')
    return value


def folder_path(value):
    if (not isinstance(value, str) or not value.startswith('/') or value.startswith('//')
            or len(value) > 2048 or value.endswith('/') or '\\' in value
            or any(p in {'', '.', '..'} for p in value.split('/')[1:])
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise ValueError('ANALYSIS_FOLDER_REQUIRED')
    return value


def report_reference(value, *, identifier_kind=None):
    """Parse business input only; a path is not catalog identity/access evidence.

    Blank kind infers absolute catalog path from the leading slash. Preserve
    literal case, spaces, Unicode and percent characters; never URL-decode,
    trim, normalize traversal, recurse or use this input as a request URL.
    Resolution must compare the parent with the service's configured folder.
    Native criteria continue to accept reportName only.
    """
    if identifier_kind not in (None, '', 'Report name', 'Report path'):
        raise ValueError('REPORT_IDENTIFIER_KIND_MISMATCH')
    is_path = isinstance(value, str) and value.startswith('/')
    if (identifier_kind == 'Report name' and is_path
            or identifier_kind == 'Report path' and not is_path):
        raise ValueError('REPORT_IDENTIFIER_KIND_MISMATCH')
    if is_path:
        folder, _, name = value.rpartition('/')
        return {'reportName': report_name(name), 'folderPath': folder_path(folder)}
    return {'reportName': report_name(value), 'folderPath': None}


def validate_criterion(criterion):
    """Validate writable business fields, never synthesize destination IDs."""
    try:
        if criterion.get('assignmentProfileCriteriaType') != TYPE:
            raise ValueError()
        report_name(criterion.get('reportName'))
    except (TypeError, ValueError, AttributeError):
        return [{'code': 'REPORT_NAME_REQUIRED', 'field': 'reportName',
                 'message': 'Supply the exact analysis name, not a report ID, URL or folder path.'}]
    values = [criterion.get(k) for k in (
            'assignmentProfileCriteriaTypeId', 'assignmentProfileCriteriaTypeNumber',
            'assignmentProfileCriteriaId', 'reportPath')]
    if any(v is not None and (not isinstance(v, str) or bool(v.strip())) for v in values):
        return [{'code': 'ANALYSIS_DESTINATION_GENERATED', 'field': 'reportName',
                 'message': 'Supply reportName only; Fusion derives the destination and criterion IDs.'}]
    return []


def _fresh(stamp, now, maximum):
    observed = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    return (isinstance(now, datetime) and now.utcoffset() is not None
            and observed.utcoffset() is not None
            and type(maximum) in (int, float) and math.isfinite(maximum)
            and 0 <= maximum <= 300 and 0 <= (now-observed).total_seconds() <= maximum)


def validate_observation(observation, *, context, now, max_age_seconds):
    """Require fresh, exact target/caller/report catalog evidence.

    Catalog access establishes identity, not report execution permission or an
    eligible learner roster. Those facts must remain separately reported.
    """
    try:
        _context(context)
        body = {k: v for k, v in observation.items() if k != 'evidence_digest'}
        report = body['report']
        name = report_name(report['reportName'])
        folder = folder_path(report['folderPath'])
        catalog = body['catalog']
        if (not isinstance(context, dict) or any(not context.get(k) for k in
                ('environment', 'principal', 'evaluate_as', 'learning_item'))
                or body['owner'] != OWNER or body['status'] != 'resolved'
                or body['context'] != context or body['complete'] is not True
                or body['catalog_access_verified'] is not True
                or catalog['path'] != PATH or catalog['repeat_verified'] is not True
                or catalog['enumeration_complete'] is not False
                or catalog['metadata']['analysisReportName'] != name
                or not isinstance(catalog['metadata']['owner'], str)
                or not isinstance(catalog['metadata']['lastModifiedDate'], str)
                or not catalog['metadata']['lastModifiedDate'].strip()
                or set(report) != {'reportName', 'folderPath', 'reportPath'}
                or report['reportPath'] != folder + '/' + name
                or _digest(body) != observation['evidence_digest']
                or not _fresh(body['observed_at'], now, max_age_seconds)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return [{'code': 'CURRENT_ANALYSIS_REPORT_REQUIRED', 'field': 'audience'}]
    return []


def same_report(left, right):
    return (left.get('context') == right.get('context')
            and left.get('report') == right.get('report')
            and left.get('catalog') == right.get('catalog'))


def identity(observation):
    report = observation['report']
    return folder_path(report['folderPath']) + '/' + report_name(report['reportName'])


def summary(observation, reference):
    return {'reference': reference, **deepcopy(observation['report']),
            'observed_at': observation['observed_at'], 'catalog_access_verified': True,
            'pre_submit_population_verified': False, 'eligible_member_count': None,
            'report_execution_verified': False, 'person_id_projection_verified': False}


def build_create_population(profile, observation, *, schema):
    """Keep the report dynamic and bind it to the native parent import key."""
    import assignment_policy as policy
    import profile_loader_keys as loader_keys
    try:
        if validate_observation(observation, context=observation['context'],
                now=datetime.fromisoformat(observation['observed_at']), max_age_seconds=300):
            raise ValueError()
        root = dict(profile, RestAction='POST')
        criterion = {'RestAction': 'POST', 'AssignmentProfileImportKey': root['AssignmentProfileImportKey'],
                     'assignmentProfileCriteriaType': TYPE,
                     'reportName': observation['report']['reportName']}
        parent = loader_keys.parent_key(schema, CHILD)
        if (profile.get('RestAction', 'POST') != 'POST'
                or not isinstance(root['AssignmentProfileImportKey'], str)
                or not root['AssignmentProfileImportKey'].strip()
                or schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
                or schema.components[CHILD]['ParentBusObjFileDiscriminator'] != ROOT
                or parent.get('AttributeMapKeyReferenceType') != 'PARENT'
                or parent.get('UserKeyAttrNames') != 'AssignmentProfileImportKey'
                or not set(root) <= set(schema.sections_by_discriminator[ROOT].attribute_names)
                or not set(criterion) <= set(schema.sections_by_discriminator[CHILD].attribute_names)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, StopIteration):
        raise ValueError('ANALYSIS_REPORT_PREPARATION_REQUIRED') from None
    findings = policy.validate_execution_scope('create', root, [criterion])
    findings += policy.validate_profile('create', {k: v for k, v in root.items()
                                                 if k not in ('RestAction', 'AssignmentProfileImportKey')})
    if findings:
        raise ValueError(findings[0]['code'])
    return {ROOT: [deepcopy(root)], CHILD: [criterion]}
