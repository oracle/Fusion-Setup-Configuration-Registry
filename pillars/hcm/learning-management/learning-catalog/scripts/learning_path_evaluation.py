"""Optional new-path evaluation; shared qualification, Core reads and loader writes.

No mutation transport, questionnaire authoring or existing-feedback update route.
"""
import re
from urllib.parse import urlsplit

from catalog_access import fingerprint
from community_create_resolver import VERSION
import self_paced_evaluation as feedback
import self_paced_assessment as questionnaires

ROOT = 'learningPaths'
SOURCE = 'learning_path_evaluation.collect'
PROVIDER = 'learning-catalog.manage-learning-paths'
KEY = 'PathImportKey'


def requested(request):
    return request.get('task') == 'manage-learning-paths' and 'evaluation' in request.get('inputs', {})


def intent(request):
    if (not requested(request) or request.get('operation') not in ('create', 'update')
            or request.get('execution_route', 'data_loader') != 'data_loader'):
        raise ValueError('Learning Path evaluation supports new paths through Data Loader only.')
    if request.get('operation') == 'update' and request.get('evaluation_action') != 'add':
        raise ValueError('Existing feedback route requires explicit evaluation_action=add.')
    key = request.get('inputs', {}).get('learning_path', {}).get(parent_key(request))
    if not isinstance(key, str) or not key.strip() or any(c in key for c in '|\r\n\x00'):
        raise ValueError('Evaluation requires the selected Learning Path import key.')
    return feedback.validate_intent(request['inputs']['evaluation'])


def parent_key(request):
    return 'learningItemNumber' if request.get('operation') == 'update' else KEY


def owner(request):
    return ROOT, SOURCE, PROVIDER, intent, parent_key(request)


def discover(selected_context, reads, *, now=None):
    """Use only after the workflow's identity/read-access checks."""
    return {'evaluations': questionnaires.collect_options(selected_context, reads, purpose='Evaluation', now=now),
            'evaluation_settings': feedback.settings(reads, root_name=ROOT)}


def collect(request, envelope, schema, describe, reads):
    fact = feedback.collect(request, envelope, schema, describe, reads, owner=owner(request))
    if request.get('operation') == 'update' and fact['status'] == 'satisfied':
        try:
            from self_paced_state import page_items
            parent = request['inputs']['learning_path']
            observed = collect_readback(reads, {'parent': parent})
            if any(r.get('feedbackType') == fact['values']['feedbackType'] for r in page_items(observed['pages'])):
                raise ValueError('Evaluation already exists; additions must not duplicate or overwrite it.')
            mapped = [a for a in schema.attributes['learnerFeedback'] if a.get('AttributeName') == 'learningItemNumber']
            if (len(mapped) != 1 or mapped[0].get('AttributeType') != 'ORA_PARENT_SURROGATE_KEY'
                    or mapped[0].get('AttributeMapKeyReferenceType') != 'PARENT'):
                raise ValueError('Qualify existing-parent number-to-ID loader correlation before addition.')
            fact['existing_parent_verified'] = True
        except (ValueError, KeyError, TypeError) as exc:
            fact.update(status='unverified', reason=str(exc))
    return fact


def assess(request, fact, now=None):
    decision = feedback.assess(request, fact, now, owner=owner(request))
    if request.get('operation') == 'update' and not (fact or {}).get('existing_parent_verified'):
        return {'status': 'unverified', 'reason': 'Fresh exact parent and absent-evaluation checks required.'}
    return decision


def row(request, fact, now=None):
    decision = assess(request, fact, now)
    if decision['status'] != 'satisfied':
        raise ValueError(decision['reason'])
    return {parent_key(request): request['inputs']['learning_path'][parent_key(request)], **decision['values'], 'RestAction': 'POST'}


def validate_records(request, fact, records, now=None):
    """Compare exact selected-path feedback with live captured input, including absence."""
    try:
        from learning_path_duplicate_check import captured_roots
        if not requested(request) and not any(
                s.get('discriminator') == 'learnerFeedback'
                for r in records or [] for s in r.get('sections', [])):
            return []
        if not records or request.get('capture_fingerprint') != fingerprint(records):
            raise ValueError('Require the same live capture bound to this request.')
        if request.get('operation') == 'update':
            captured_roots(records)  # Validate shape before exact child-only comparison.
            sections = [section for source in records for section in source['sections']]
            expected = row(request, fact, now)
            if (len(sections) != 1 or sections[0]['discriminator'] != 'learnerFeedback'
                    or sections[0]['headers'] != list(expected)
                    or sections[0]['rows'] != [list(expected.values())]):
                raise ValueError('Existing-path addition requires exactly the approved feedback child; no parent mutation.')
            return []
        roots = captured_roots(records)  # Also validates every source/section/row shape.
        keys = [r.get(KEY) for r in roots]
        group = request.get('inputs', {}).get('learning_path', {}).get(KEY)
        expected = row(request, fact, now) if requested(request) else None
        selected = []
        for source in records:
            for section in source['sections']:
                if section['discriminator'] != 'learnerFeedback':
                    continue
                headers = section['headers']
                if KEY not in headers:
                    raise ValueError('Feedback capture requires parent import linkage.')
                for values in section['rows']:
                    value = dict(zip(headers, values))
                    if not value.get(KEY) or keys.count(value[KEY]) != 1:
                        raise ValueError('Feedback references an absent or ambiguous parent.')
                    if group is None or value[KEY] == group:
                        selected.append(value)
        if selected != ([expected] if expected else []):
            raise ValueError('Captured evaluation is omitted, duplicated, unexpected or differs from approved intent.')
        return []
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return [str(exc)]


def collect_readback(reads, observed):
    """Resolve the receipt-authoritative identity; follow its same-origin child link."""
    from self_paced_state import pages, page_items
    parent = observed['parent']
    number = parent['learningItemNumber']
    if not isinstance(number, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', number):
        raise ValueError('Readback requires an exact safe Learning Path number.')
    path = f'/hcmRestApi/resources/{VERSION}/{ROOT}'
    matches = page_items(pages(reads, path, {'finder': 'findByLearningItemNumber;learningItemNumber=' + number}))
    if (len(matches) != 1 or matches[0].get('learningItemNumber') != number
            or str(matches[0].get('learningItemId')) != str(parent['learningItemId'])):
        raise ValueError('Learning Path readback identity differs from the load result.')
    item = matches[0]
    links = item.get('links', []) + item.get('@context', {}).get('links', [])
    def link(rel, name=None):
        urls = list(dict.fromkeys(x.get('href') for x in links
                    if x.get('rel') == rel and (name is None or x.get('name') == name)))
        if len(urls) != 1 or not isinstance(urls[0], str):
            raise ValueError('Require one returned Learning Path link.')
        url, host = urlsplit(urls[0]), urlsplit(reads.host)
        if ((url.netloc and (url.scheme, url.hostname, url.port or 443) !=
             (host.scheme, host.hostname, host.port or 443)) or url.username or url.password
                or url.query or url.fragment or '..' in url.path):
            raise ValueError('Readback link leaves the selected target.')
        return urls[0], url.path
    self_href, self_path = link('self')
    current = reads.get(self_href)
    if (current.get('learningItemNumber') != number
            or str(current.get('learningItemId')) != str(parent['learningItemId'])):
        raise ValueError('Learning Path identity changed during feedback readback.')
    links = current.get('links', []) + current.get('@context', {}).get('links', [])
    href, child_path = link('child', 'learnerFeedback')
    if not self_path.startswith(path + '/') or child_path != self_path + '/child/learnerFeedback':
        raise ValueError('Feedback link is outside the selected Learning Path.')
    return {'complete': True, 'pages': pages(reads, href)}


def verify(request, fact, observation, now=None):
    if assess(request, fact, now)['status'] != 'satisfied':
        return {'status': 'mismatch'}
    return feedback.verify(request, fact, observation, now, owner=owner(request))
