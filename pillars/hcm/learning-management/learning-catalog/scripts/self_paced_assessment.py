"""Existing Assessment/Observation Checklist questionnaires; no transport or writes."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from catalog_access import fingerprint

SUBSCRIBER = 'WLF_ASSESSMENTS'
PURPOSES = {'Assessment': (SUBSCRIBER, 'ORA_ASSESSMENT'),
            'Observation Checklist': ('WLF_OBSERVATION_CHECKLIST', 'ORA_OBSERVATION_CHECKLIST'),
            'Evaluation': ('WFL', None)}
FIELDS = 'Name,QuestionnaireId,QuestionnaireCode,QstnrVersionNumber,SubscriberCode,Status,LatestVersion,ScoredFlag'
PATH = '/hcmRestApi/resources/11.13.18.05/questionnairesLOV'


def subscriber(purpose):
    if purpose not in PURPOSES:
        raise ValueError('Choose Assessment or Observation Checklist questionnaire content.')
    return PURPOSES[purpose][0]


def purpose(request):
    values = request.get('inputs', {})
    source = values.get('source_selection', {})
    supplied = [s[k] for s, k in ((source, 'questionnaire_format'), (values, 'content_format_intent'),
                                 (values, 'learningItemTypeIntent')) if k in s]
    if 'learningItemType' in values:
        names = [name for name, (_, code) in PURPOSES.items() if values['learningItemType'] == code]
        if len(names) != 1:
            raise ValueError('Questionnaire requires a matching parent format.')
        supplied.extend(names)
    if supplied and (any(not isinstance(v, str) for v in supplied) or len(set(supplied)) != 1):
        raise ValueError('Conflicting questionnaire and parent formats.')
    selected = supplied[0] if supplied else 'Assessment'
    subscriber(selected)
    if selected == 'Evaluation':
        raise ValueError('Evaluation is learner feedback, not main Assessment content.')
    return selected


def collect_options(selected_context, reads, *, purpose='Assessment', now=None):
    """List active assessment choices through the existing bounded Core reader."""
    from self_paced_state import pages, page_items
    from self_paced_references import context
    selected_context = context(selected_context)
    if any(selected_context[k] != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref')):
        raise ValueError('Questionnaire choices belong to a different Fusion environment.')
    now = now or datetime.now(timezone.utc)
    selected_subscriber = subscriber(purpose)
    result = {'context': selected_context, 'purpose': purpose, 'checked_at': now.isoformat(),
              'expires_at': (now + timedelta(minutes=15)).isoformat(),
              'complete': False, 'options': []}
    try:
        snapshot = pages(reads, PATH, {**query({}, purpose=purpose), 'q': f"SubscriberCode='{selected_subscriber}' and Status='A'"})
        options, seen = [], set()
        for row in page_items(snapshot):
            if row.get('SubscriberCode') != selected_subscriber or row.get('Status') != 'A':
                continue
            identity = resolve([row], {}, purpose=purpose)
            if not isinstance(identity['name'], str) or not identity['name'].strip():
                raise ValueError('Questionnaire list contains an invalid name.')
            key = (identity['questionnaireCode'], identity['questionnaireVersion'])
            if key in seen:
                raise ValueError('Questionnaire list contains duplicate code/version identities.')
            seen.add(key)
            score = row.get('ScoredFlag')
            if score is not None and not (isinstance(score, bool) or isinstance(score, str) and score in ('Y', 'N', 'true', 'false')):
                raise ValueError('Questionnaire list contains an unknown scored flag.')
            options.append({'name': identity['name'], 'code': key[0], 'version': key[1],
                            'scored': 'Unknown' if score is None else 'Yes' if score in (True, 'Y', 'true') else 'No'})
        result.update(complete=True, options=sorted(options, key=lambda r: (r['name'].casefold(), r['code'], r['version'])),
                      page_count=len(snapshot))
    except (ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
        result['reason'] = str(exc)
    result['digest'] = fingerprint(result)
    return result


def select_option(observation, code, version, selected_context, *, now=None):
    """Turn a user's explicit choice into intent; execution re-resolves it live."""
    from self_paced_references import context
    now = now or datetime.now(timezone.utc)
    try:
        fresh = datetime.fromisoformat(observation['checked_at']) <= now < datetime.fromisoformat(observation['expires_at'])
    except (KeyError, TypeError, ValueError):
        fresh = False
    if (not observation.get('complete') or not fresh or observation.get('context') != context(selected_context)
            or observation.get('digest') != fingerprint({k: v for k, v in observation.items() if k != 'digest'})):
        raise ValueError('Refresh the complete questionnaire list before selecting.')
    matches = [r for r in observation['options'] if r['code'] == code and r['version'] == version]
    if len(matches) != 1:
        raise ValueError('Select one exact questionnaire code and version from the list.')
    row = matches[0]
    selected_purpose = observation.get('purpose', 'Assessment')
    subscriber(selected_purpose)
    return {'source_kind': 'Questionnaire', 'questionnaire_name': row['name'],
            **({'questionnaire_format': selected_purpose} if selected_purpose != 'Assessment' else {}),
            'questionnaire_number': row['code'], 'questionnaire_version': row['version']}


def render_options(observation):
    """Display only business fields; incomplete reads never claim availability."""
    if not observation.get('complete'):
        return 'The questionnaire list is incomplete. Refresh the list before selecting.'
    if not observation['options']:
        label = {'Observation Checklist': 'Learning Observation Checklist', 'Evaluation': 'Learning Evaluation'}.get(observation.get('purpose'), 'Learning Assessments')
        return f'No active {label} questionnaires are available to the signed-in user.'
    def cell(value):
        return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '&#124;').replace('\n', ' ').replace('\r', ' ')
    lines = ['| Name | Code | Version | Scored |', '| --- | --- | --- | --- |']
    lines += ['| ' + ' | '.join(cell(row[k]) for k in ('name', 'code', 'version', 'scored')) + ' |' for row in observation['options']]
    return '\n'.join(lines)


def applies(request):
    values = request.get('inputs', {})
    return request.get('task') == 'manage-self-paced-learning' and (values.get('source_selection', {}).get('source_kind') == 'Questionnaire'
            or bool({'questionnaire_name', 'questionnaire_number'} & values.keys()))


def intent(request):
    import self_paced_create_linkage as linkage
    values = request.get('inputs', {})
    source = values.get('source_selection', values)
    if (request.get('operation') != 'create' or request.get('execution_route', 'data_loader') != 'data_loader'
            or values.get('content') or any(values.get(k) for k in ('content_url', 'sourceLaunchURL', 'binary_reference', 'children', 'child'))
            or request.get('scope', {}).get('binary_content')):
        raise ValueError('Questionnaire content supports one existing questionnaire on a new SPL through Data Loader')
    allowed = {'source_kind', 'questionnaire_name', 'questionnaire_number', 'questionnaire_version', 'questionnaire_format'}
    if 'source_selection' in values and set(source) - allowed:
        raise ValueError('Unexpected questionnaire source fields')
    selected = {k: source[k] for k in allowed - {'source_kind', 'questionnaire_format'} if k in source}
    if not any(selected.get(k) for k in ('questionnaire_name', 'questionnaire_number')):
        raise ValueError('Supply questionnaire name or code')
    for value in selected.values():
        if not isinstance(value, str) or not value.strip() or any(c in value for c in '|\r\n'):
            raise ValueError('Questionnaire references must be nonblank safe strings')
    selected_purpose = purpose(request)
    if selected_purpose == 'Observation Checklist' and any(
            k.startswith(('obs', 'observer')) or k in ('enableScoring', 'passingScore') for k in values):
        raise ValueError('Observation Checklist observer/scoring settings require a separate supported contract.')
    if any(k in values for k in ('displayMode', 'autoLaunchOnPageOpen')):
        raise ValueError('URL opening options do not apply to questionnaire content')
    return {'meaning': selected_purpose, 'number': None if linkage.generated(request) else values.get('learningItemNumber'),
            'supplied_type': None, 'options': {}, 'questionnaire_selection': selected}


def query(selection, *, purpose='Assessment'):
    # Exact query; the finder is for browsing/suggestions, never automatic selection.
    def literal(value):
        return "'" + value.replace("'", "''") + "'"
    terms = ["SubscriberCode='" + subscriber(purpose) + "'"]
    for key, field in (('questionnaire_name', 'Name'), ('questionnaire_number', 'QuestionnaireCode'),
                       ('questionnaire_version', 'QstnrVersionNumber')):
        if key in selection:
            terms.append(field + '=' + literal(selection[key]))
    return {'q': ' and '.join(terms), 'fields': FIELDS, 'onlyData': 'true'}


def resolve(rows, selection, *, purpose='Assessment'):
    fields = {'questionnaire_name': 'Name', 'questionnaire_number': 'QuestionnaireCode',
              'questionnaire_version': 'QstnrVersionNumber'}
    matches = [r for r in rows if r.get('SubscriberCode') == subscriber(purpose) and r.get('Status') == 'A'
               and all(str(r.get(fields[k])) == v for k, v in selection.items())]
    if len(matches) != 1:
        raise ValueError(purpose + ' questionnaire missing, inactive or ambiguous; clarify name/code/version')
    row = matches[0]
    if any(row.get(k) in (None, '') for k in ('QuestionnaireId', 'QuestionnaireCode', 'QstnrVersionNumber', 'Name')):
        raise ValueError('Questionnaire identity and version are incomplete')
    return {'questionnaireId': str(row['QuestionnaireId']), 'questionnaireCode': str(row['QuestionnaireCode']),
            'questionnaireVersion': str(row['QstnrVersionNumber']), 'name': row['Name'],
            'subscriber': subscriber(purpose), 'status': 'A', 'scored': row.get('ScoredFlag')}


def verify(snapshot, selected):
    from self_paced_state import page_items
    rows = page_items(snapshot['collections']['content'])
    if len(rows) != 1 or not rows[0].get('contentId') or rows[0].get('status') != 'ORA_ACTIVE' or rows[0].get('type') != selected['content_type']:
        raise ValueError('Questionnaire content needs one Active content record of the qualified type')
    row = rows[0]
    for field in ('questionnaireId', 'questionnaireCode', 'questionnaireVersion'):
        if str(row.get(field)) != selected['questionnaire'][field]:
            raise ValueError('Assessment questionnaire identity/version differs from approved selection')
    return deepcopy(row)
