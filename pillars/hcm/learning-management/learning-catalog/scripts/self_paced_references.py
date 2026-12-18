"""SPL intake choices and exact reference resolution; Core owns all transport.

Options are read observations, never a load approval. A complete proposal is
not needed to discover choices. Historical code-only requests remain readable.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import VERSION, ResolutionError, resource

SOURCE = 'self_paced_references.v1'
PROVIDER = 'learning-catalog.manage-self-paced-learning'
TASK = 'manage-self-paced-learning'
LANGUAGE = 'learningItemSupportedLanguages'
CONTEXT_KEYS = ('environment', 'host', 'principal', 'runbook_ref')
LOOKUP_TYPE = 'ORA_WLF_ELEARNING_TYPE'
CATEGORY = "(learningItemCategory=='ORA_SELF_PACED')"
FORMATS = f'/hcmRestApi/resources/{VERSION}/learningLookupsLOV'
LANGUAGES = f'/fscmRestApi/resources/{VERSION}/naturalLanguagesLOV'
FORMAT_FINDER = f'findByLookupTypeAndContext;lookupType={LOOKUP_TYPE},context={CATEGORY}'
LANGUAGE_FINDER = 'EnabledLanguageFinder'
CODE_ROWS = f'/fscmRestApi/resources/{VERSION}/commonLookups/{LOOKUP_TYPE}/child/lookupCodes'


def context(value):
    result = {k: value.get(k) for k in CONTEXT_KEYS}
    if any(not isinstance(v, str) or not v.strip() for v in result.values()):
        raise ResolutionError('Select the Fusion environment and signed-in user before loading choices.')
    return result


def _text(value):
    return isinstance(value, str) and bool(value.strip()) and not any(c in value for c in '\x00\r\n|') and value != '#NULL'


def language_intent(value):
    """Validate business input without requiring technical language codes."""
    values = value if isinstance(value, list) else [value]
    if not values or not all(_text(v) for v in values):
        raise ValueError('Choose one or more language names, for example English or French.')
    return deepcopy(value)


def _key(value):
    return ' '.join(value.split()).casefold()


def _active(row, today):
    if row.get('EnabledFlag') != 'Y' or not {'StartDateActive', 'EndDateActive'} <= row.keys():
        return False
    try:
        start, end = row['StartDateActive'], row['EndDateActive']
        return ((start is None or datetime.fromisoformat(start[:10]).date() <= today)
                and (end is None or datetime.fromisoformat(end[:10]).date() >= today))
    except (TypeError, ValueError):
        return False


def _finder(reads, route, name):
    node = resource(reads.get(route + '/describe'), route.rsplit('/', 1)[-1])
    if not any(f.get('name') == name for f in node.get('collection', {}).get('finders', [])):
        raise ResolutionError('Fusion has not confirmed the required choice list. Your supplied information is retained.')


def collect_options(selected_context, reads, *, kinds=('formats', 'languages'), now=None):
    """Called only after the declared workflow verifies identity/read access."""
    request = selected_context
    selected_context = context(selected_context)
    if any(selected_context[k] != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref')):
        raise ResolutionError('The choice list belongs to a different Fusion environment.')
    if not kinds or set(kinds) - {'formats', 'languages', 'business', 'pdf', 'questionnaires', 'observation_checklists', 'evaluations', 'evaluation_settings'}:
        raise ValueError('Choose the declared format, language or business reference readers.')
    now = now or datetime.now(timezone.utc)
    result = {'source': SOURCE, 'provider': PROVIDER, 'context': selected_context,
              'checked_at': now.isoformat(), 'expires_at': (now + timedelta(minutes=15)).isoformat(),
              'complete': True, 'routes': {}}
    for kind, purpose in (('questionnaires', 'Assessment'), ('observation_checklists', 'Observation Checklist'), ('evaluations', 'Evaluation')):
        if kind in kinds:
            from self_paced_assessment import collect_options as questionnaire_options, PATH
            result[kind] = questionnaire_options(selected_context, reads, purpose=purpose, now=now)
            result['complete'] = result['complete'] and result[kind]['complete']
            result['routes'][kind] = {'path': PATH}
    if 'evaluation_settings' in kinds:
        from self_paced_evaluation import settings
        result['evaluation_settings'] = settings(reads)
    if 'formats' in kinds:
        _finder(reads, FORMATS, 'findByLookupTypeAndContext')
        eligible = reads.pages(FORMATS, {'finder': FORMAT_FINDER})
        # The Learning list establishes category eligibility; the common lookup
        # owner supplies the enabled/effective fields omitted from that list.
        codes = reads.pages(CODE_ROWS)
        result['formats'] = []
        for option in eligible:
            code, name = option.get('lookupCode'), option.get('meaning')
            if not _text(code) or not _text(name):
                raise ResolutionError('Fusion returned an incomplete learning format list.')
            matches = [r for r in codes if r.get('LookupCode') == code]
            if len(matches) != 1:
                raise ResolutionError('Fusion could not uniquely verify a learning format. Refresh its choices.')
            row = matches[0]
            if not {'EnabledFlag', 'StartDateActive', 'EndDateActive'} <= row.keys():
                raise ResolutionError('Fusion has not confirmed whether a learning format is currently available.')
            if _active(row, now.date()):
                result['formats'].append({'LookupCode': code, 'Meaning': name,
                                          **{k: row[k] for k in ('EnabledFlag', 'StartDateActive', 'EndDateActive')}})
        result['routes']['formats'] = {'path': FORMATS, 'finder': FORMAT_FINDER, 'eligibility': CODE_ROWS}
    if 'languages' in kinds:
        _finder(reads, LANGUAGES, LANGUAGE_FINDER)
        result['languages'] = []
        for row in reads.pages(LANGUAGES, {'finder': LANGUAGE_FINDER, 'orderBy': 'Name'}):
            if (not _text(row.get('Name')) or not _text(row.get('LanguageCode'))
                    or not re.fullmatch(r'[A-Za-z0-9_-]+', row['LanguageCode'])
                    or row.get('EnabledFlag') not in ('Y', 'N')):
                raise ResolutionError('Fusion returned an incomplete content-language list.')
            if row['EnabledFlag'] == 'Y':
                result['languages'].append({k: row[k] for k in ('LanguageCode', 'Name', 'EnabledFlag')})
        result['routes']['languages'] = {'path': LANGUAGES, 'finder': LANGUAGE_FINDER}
    if 'business' in kinds:
        from self_paced_business_references import collect
        result['business'] = collect(request, reads, now)
    if 'pdf' in kinds:
        from self_paced_pdf_choices import collect
        result['pdf'] = collect(reads, now=now)
    for kind, code in (('formats', 'LookupCode'), ('languages', 'LanguageCode')):
        if kind in result and not result[kind]:
            label = 'learning formats' if kind == 'formats' else 'content languages'
            raise ResolutionError(f'Fusion returned no enabled {label} for this environment. Your supplied information is retained.')
        if kind in result and len({r[code] for r in result[kind]}) != len(result[kind]):
            raise ResolutionError('Fusion returned duplicate choices. Refresh the list before selecting.')
    result['digest'] = fingerprint(result)
    if result['complete']:
        validate_options(result, selected_context, kinds=kinds, now=now)
    return result


def validate_options(options, selected_context, *, kinds=('formats', 'languages'), now=None):
    now = now or datetime.now(timezone.utc)
    try:
        start = datetime.fromisoformat(options['checked_at'])
        end = datetime.fromisoformat(options['expires_at'])
        if (options['source'] != SOURCE or options['provider'] != PROVIDER
                or options['context'] != context(selected_context) or options['complete'] is not True
                or not start <= now < end <= start + timedelta(minutes=15)
                or options['digest'] != fingerprint({k: v for k, v in options.items() if k != 'digest'})):
            raise ValueError()
        for kind in kinds:
            if kind in ('questionnaires', 'observation_checklists', 'evaluations'):
                choices = options[kind]
                if (choices.get('complete') is not True or choices.get('context') != options['context']
                        or choices.get('digest') != fingerprint({k: v for k, v in choices.items() if k != 'digest'})
                        or not isinstance(choices.get('options'), list)
                        or choices.get('purpose') != {'questionnaires': 'Assessment',
                            'observation_checklists': 'Observation Checklist', 'evaluations': 'Evaluation'}[kind]):
                    raise ValueError()
                continue
            if kind == 'evaluation_settings':
                settings = options[kind]
                rows = settings.get('conditions')
                if (settings.get('required') != ['Yes', 'No'] or not isinstance(rows, list) or not rows
                        or any(not isinstance(r, dict) or not _text(r.get('code')) or not _text(r.get('name')) for r in rows)
                        or len({r['code'] for r in rows}) != len(rows)):
                    raise ValueError()
                continue
            if kind == 'pdf':
                from self_paced_pdf_choices import validate
                validate(options[kind])
                continue
            if kind == 'business':
                from self_paced_business_references import SOURCE as business_source
                if options[kind].get('source') != business_source:
                    raise ValueError()
                continue
            rows = options[kind]
            if not isinstance(rows, list) or not rows:
                raise ValueError()
            code, name = ('LookupCode', 'Meaning') if kind == 'formats' else ('LanguageCode', 'Name')
            if any(not _text(r.get(code)) or not _text(r.get(name)) or r.get('EnabledFlag') != 'Y' for r in rows):
                raise ValueError()
            if len({r[code] for r in rows}) != len(rows):
                raise ValueError()
            if kind == 'formats':
                if options['routes'][kind] != {'path': FORMATS, 'finder': FORMAT_FINDER, 'eligibility': CODE_ROWS}:
                    raise ValueError()
                if any(not _active(r, now.date()) for r in rows):
                    raise ValueError()
            elif options['routes'][kind] != {'path': LANGUAGES, 'finder': LANGUAGE_FINDER}:
                raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError):
        label = 'questionnaire choices' if set(kinds) & {'questionnaires', 'observation_checklists', 'evaluations', 'evaluation_settings'} else 'PDF opening choices' if kinds == ('pdf',) else 'format and language choices'
        raise ResolutionError(f'Refresh the {label} for this Fusion environment. Your answers are retained.') from None
    return options


def select(rows, value, code, name):
    if not _text(value):
        raise ResolutionError('Choose a value from the available Fusion names.')
    matches = [r for r in rows if r[code] == value.strip()]
    if not matches:
        matches = [r for r in rows if _key(r[name]) == _key(value)]
    if len(matches) != 1:
        raise ResolutionError(f'“{value}” is unavailable or matches more than one choice. Choose its exact Fusion name.')
    return deepcopy(matches[0])


def resolve_languages(value, rows):
    language_intent(value)
    if isinstance(value, str):
        # A complete name takes precedence over separators inside a name.
        whole = [r for r in rows if value.strip() == r['LanguageCode'] or _key(value) == _key(r['Name'])]
        values = [value] if whole else value.split(';' if ';' in value else ',')
    else:
        values = value
    matches = [select(rows, v, 'LanguageCode', 'Name') for v in values]
    unique = {r['LanguageCode']: r for r in matches}
    return [unique[k] for k in sorted(unique)]


def needed(request):
    from self_paced_business_references import needed as business_needed
    return tuple(k for k, applies in (
        ('formats', request.get('operation') == 'create'),
        ('languages', LANGUAGE in request.get('reference_intents', {}) or LANGUAGE in request.get('inputs', {})),
        ('business', business_needed(request))) if applies)


def enrich(request, options, *, now=None):
    """Resolve accepted intent without overwriting explicit technical selections."""
    validate_options(options, request, kinds=needed(request), now=now)
    result = deepcopy(request)
    selections = {}
    if 'formats' in needed(request):
        intent = request['inputs'].get('learningItemTypeIntent')
        chosen = select(options['formats'], intent, 'LookupCode', 'Meaning')
        if request['inputs'].get('learningItemType') not in (None, chosen['LookupCode']):
            raise ResolutionError('The selected learning format conflicts with its resolved Fusion value.')
        result['inputs']['learningItemType'] = chosen['LookupCode']
        selections['format'] = chosen
    if 'languages' in needed(request):
        intent = request.get('reference_intents', {}).get(LANGUAGE, request['inputs'].get(LANGUAGE))
        matches = resolve_languages(intent, options['languages'])
        serialized = ','.join(r['LanguageCode'] for r in matches)
        from self_paced_fields import languages
        if LANGUAGE in request['inputs'] and languages(request['inputs'][LANGUAGE]) != languages(serialized):
            raise ResolutionError('The selected languages conflict with their resolved Fusion values.')
        result['inputs'][LANGUAGE] = serialized
        selections['languages'] = matches
    if 'business' in needed(request):
        from self_paced_business_references import enrich as enrich_business
        result, selections['business'] = enrich_business(result, options, now or datetime.now(timezone.utc))
    result['reference_resolution'] = {'source': SOURCE, 'options': deepcopy(options), 'selections': selections}
    return result


def validate_resolution(request, *, now=None):
    resolution = request.get('reference_resolution', {})
    if resolution.get('source') != SOURCE:
        raise ResolutionError('Resolve the selected format and languages before preparing the load.')
    resolved = enrich(request, resolution.get('options'), now=now)
    if resolved['reference_resolution'] != resolution or resolved['inputs'] != request['inputs']:
        raise ResolutionError('The resolved choices changed. Refresh preparation while retaining the user’s answers.')
    return resolution


def findings(request, *, now=None):
    resolution = validate_resolution(request, now=now)
    options, selected = resolution['options'], resolution['selections']
    facts = {}
    if 'format' in selected:
        chosen = selected['format']
        facts['parent_type'] = {'source': SOURCE, 'environment': request['environment'],
            'businessObject': 'learningSelfPacedItems', 'rowId': request['row_id'],
            'learningItemNumber': request['inputs'].get('learningItemNumber'), 'lookupType': LOOKUP_TYPE,
            'code': chosen['LookupCode'], 'matches': [deepcopy(chosen)], 'context': CATEGORY,
            'checkedAt': options['checked_at'], 'expiresAt': options['expires_at'],
            'validOn': options['checked_at'][:10], 'evidenceRef': SOURCE + ':' + options['digest']}
    if 'languages' in selected:
        facts['language'] = {'source': SOURCE, 'provider': PROVIDER, 'binding': binding(request),
            'checked_at': options['checked_at'], 'expires_at': options['expires_at'],
            'value': request['inputs'][LANGUAGE], 'matches': deepcopy(selected['languages']),
            'options_digest': options['digest'], 'route': deepcopy(options['routes']['languages'])}
    if 'business' in selected:
        from self_paced_business_references import findings as business_findings
        facts['business_references'] = business_findings(request)
    return facts


def validate_language(request, fact, *, now=None):
    if not validate_envelope(request, fact, now) or fact != findings(request, now=now).get('language'):
        raise ResolutionError('Refresh the selected content languages before preparing the load.')
    return True


def discover(project, selected_context, *, no_proxy=False, properties=None, token_cache=None,
             reader_factory=None, identity_reader=None, kinds=('formats', 'languages')):
    """Declared read-only intake step; no item creation, uploads or login fallback."""
    from catalog_foundations import FoundationReads
    from catalog_identity import collect, proxy_policy
    from catalog_access import assess_access
    reader_factory, identity_reader = reader_factory or FoundationReads, identity_reader or collect
    auth = {k: v for k, v in {'properties': properties, 'token_cache': token_cache}.items() if v is not None}
    request = {**context(selected_context), 'task': TASK, 'operation': 'read', 'inputs': {}}
    with proxy_policy(no_proxy):
        reads = reader_factory(project, TASK, **auth)
        request, identity = identity_reader(request, no_proxy=no_proxy, **auth)
        if assess_access(request, identity)['status'] != 'satisfied':
            raise ResolutionError('Fusion access for reading learning choices could not be verified.', 'auth/authz')
        return collect_options(request, reads, kinds=kinds)
