"""PDF opening choices and Fusion-owned providers; no existing-item discovery.

Options are target-bound observations, never approval. Retained v1 observations
remain readable for original receipt recovery, not new preparation.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

from catalog_access import fingerprint
from community_create_resolver import resource, ResolutionError, VERSION
from self_paced_content_contract import lookup_route
from course_child_eligibility import number
import self_paced_state as state

PAIR = ('storageProviderNumber', 'deliveryProviderNumber')
BEHAVIOR = ('displayMode', 'autoLaunchOnPageOpen')
POLICY_VERSION = 2
MODE = 'fusion_default'
DEFAULTS = {'displayMode': 'ORA_WLF_NOT_EMBED', 'autoLaunchOnPageOpen': 'N'}
LAUNCH_OPTIONS = [{'value': 'Y', 'label': 'Yes'}, {'value': 'N', 'label': 'No'}]


def applies(row):
    return (row['content'].get('source_kind') == 'File'
            and Path(str(row['content'].get('file_ref', ''))).suffix.lower() == '.pdf')


def collect(reads, *, now=None):
    """Read only the advertised display LOV and enabled/effective definitions."""
    describe = resource(reads.get(state.PATH + '/describe'), state.ROOT)
    path, query = lookup_route(describe.get('children', {}).get('content', {}), reads.host, 'displayMode')
    rows = reads.pages(path, query)
    lookup_type = query['finder'].split('=', 1)[1]
    from self_paced_references import _active
    today = (now or datetime.now(timezone.utc)).date()
    definitions = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{lookup_type}/child/lookupCodes')
    enabled = []
    for row in rows:
        matches = [r for r in definitions if r.get('LookupCode') == row.get('LookupCode')]
        if len(matches) != 1 or not {'EnabledFlag', 'StartDateActive', 'EndDateActive'} <= matches[0].keys():
            raise ResolutionError('PDF opening options are unverified. Your answers are retained.')
        if _active(matches[0], today):
            enabled.append(row)
    labels = {'ORA_WLF_EMBED': 'Inside the learning page', 'ORA_WLF_NOT_EMBED': 'In a separate window'}
    modes = [{'value': r['LookupCode'], 'label': labels.get(r['LookupCode'], r['Meaning'])} for r in enabled
             if isinstance(r.get('LookupCode'), str) and r['LookupCode'].strip()
             and isinstance(r.get('Meaning'), str) and r['Meaning'].strip()]
    if len(modes) != len(enabled) or not modes or len({r['value'] for r in modes}) != len(modes):
        raise ResolutionError('PDF opening choices are incomplete. Your supplied information is retained.')
    return {'version': POLICY_VERSION, 'provider_mode': MODE, 'display_modes': modes,
            'launch_options': deepcopy(LAUNCH_OPTIONS), 'display_route': {'path': path, 'query': query}}


def _legacy_validate(options):
    if 'version' in options or 'provider_mode' in options or not isinstance(options.get('setups'), list):
        raise ValueError('Refresh PDF opening choices. Your answers are retained.')
    seen = set()
    for setup in options['setups']:
        pair = {k: number(setup[k]) for k in PAIR}
        if setup['value'] != fingerprint(pair) or setup['value'] in seen or not setup.get('sources'):
            raise ValueError('Retained PDF setup evidence is invalid.')
        seen.add(setup['value'])
        if any(any(entry[k] != pair[k] for k in PAIR) for entry in setup['sources']):
            raise ValueError('Retained PDF setup sources disagree.')


def validate(options):
    if (not isinstance(options, dict) or not isinstance(options.get('display_modes'), list)
            or not options['display_modes'] or options.get('launch_options') != LAUNCH_OPTIONS):
        raise ValueError('Refresh PDF opening choices. Your answers are retained.')
    modes = options['display_modes']
    if (any(not isinstance(r, dict) or set(r) != {'value', 'label'}
            or not all(isinstance(v, str) and v.strip() for v in r.values()) for r in modes)
            or len({r['value'] for r in modes}) != len(modes)):
        raise ValueError('PDF opening choices are incomplete.')
    if type(options.get('version')) is int and options['version'] == POLICY_VERSION:
        if (options.get('provider_mode') != MODE or set(options) != {
                'version', 'provider_mode', 'display_modes', 'launch_options', 'display_route'}):
            raise ValueError('PDF default-provider policy is invalid.')
    else:
        _legacy_validate(options)
    return options


def _current(options):
    validate(options)
    if options.get('version') != POLICY_VERSION:
        raise ValueError('Refresh PDF opening choices before new preparation. Your answers are retained.')


def _choices(options):
    return {'displayMode': options['display_modes'], 'autoLaunchOnPageOpen': options['launch_options']}


def _settings(row, options):
    # Only a new proposal revision replaces a legacy setup choice.
    settings = {k: v for k, v in row.get('pdf_settings', {}).items() if k in BEHAVIOR}
    suggested = []
    for field, choices in _choices(options).items():
        if field not in settings and DEFAULTS[field] in {c['value'] for c in choices}:
            settings[field] = DEFAULTS[field]
            suggested.append(field)
    return {'provider_mode': MODE, **settings}, suggested


def selected(options, settings):
    _current(options)
    if (not isinstance(settings, dict) or set(settings) != {'provider_mode', *BEHAVIOR}
            or settings['provider_mode'] != MODE):
        raise ValueError('Choose how the PDF opens. Your answers are retained.')
    for field, choices in _choices(options).items():
        if settings[field] not in {c['value'] for c in choices}:
            raise ValueError('Choose an available PDF opening option. Your answers are retained.')
    return {k: settings[k] for k in BEHAVIOR}


def review(row, bundle, context, *, search=''):
    from self_paced_references import validate_options
    card = {'settings': deepcopy(row.get('pdf_settings', {})), 'questions': [], 'status': 'available'}
    try:
        validate_options(bundle, context, kinds=('pdf',))
        options = bundle['pdf']; _current(options)
        settings, suggested = _settings(row, options)
        card.update(settings=settings, suggested=suggested)
        if suggested:
            card['default_note'] = 'FSCR proposed opening defaults; you can change them.'
        for field, prompt in (('displayMode', 'Where should the PDF open?'),
                              ('autoLaunchOnPageOpen', 'Open automatically when the learning page opens?')):
            choices = _choices(options)[field]
            matches = [r for r in choices if r['value'] == settings.get(field)]
            if len(matches) == 1:
                card[field] = matches[0]['label']
            else:
                card['questions'].append({'field': field, 'row_refs': [row['row_ref']],
                                         'prompt': prompt, 'choices': deepcopy(choices)})
    except (ValueError, KeyError, TypeError) as exc:
        card['status'] = str(exc)
    return card


def accept(proposal, bundle, choices=None, *, complete=True):
    """Accept reviewed defaults/explicit preferences in a new proposal revision."""
    from self_paced_intake import _changed
    from self_paced_references import validate_options
    validate_options(bundle, proposal['context'], kinds=('pdf',))
    options = bundle['pdf']; _current(options)
    choices = choices or {}
    known = {r['row_ref'] for r in proposal['rows'] if applies(r)}
    if set(choices) - known:
        raise ValueError('Choose existing PDF rows.')
    result = deepcopy(proposal)
    changed = False
    for row in result['rows']:
        if not applies(row):
            continue
        settings, _ = _settings(row, options)
        supplied = choices.get(row['row_ref'], {})
        if not isinstance(supplied, dict) or set(supplied) - set(BEHAVIOR):
            raise ValueError('Choose only PDF opening options; Fusion manages file storage.')
        settings.update(supplied)
        for field, entries in _choices(options).items():
            if field in settings and settings[field] not in {r['value'] for r in entries}:
                raise ValueError('Choose an available PDF opening option. Your answers are retained.')
        if complete:
            selected(options, settings)
        if settings != row.get('pdf_settings'):
            row['pdf_settings'] = settings
            changed = True
    return _changed(result) if changed else result


def stage(proposal, request, staged, bundle, reads):
    from self_paced_intake import resolve_file
    from self_paced_references import validate_options, context
    validate_options(bundle, context(request), kinds=('pdf',))
    if any(getattr(reads, k) != request[k] for k in ('environment', 'host', 'runbook_ref')):
        raise ValueError('PDF opening choices belong to another environment.')
    row = next(r for r in proposal['rows'] if r['row_ref'] == request['proposal_binding']['row_ref'])
    settings = selected(bundle['pdf'], row.get('pdf_settings', {}))
    if staged.get('content_options', settings) != settings:
        raise ValueError('Staged PDF settings conflict with the accepted choices.')
    resolution = {'version': POLICY_VERSION, 'provider_mode': MODE, 'options': deepcopy(bundle),
                  'settings': deepcopy(row['pdf_settings']), 'proposal_binding': deepcopy(request['proposal_binding'])}
    return resolve_file(proposal, request, {**staged, 'content_options': settings, 'pdf_setup_resolution': resolution})


def _resolution_values(request, staged, *, now=None):
    """Check policy, request binding and omission, including pure receipt replay."""
    from self_paced_references import validate_options, context
    resolution = staged['pdf_setup_resolution']
    if (set(resolution) != {'version', 'provider_mode', 'options', 'settings', 'proposal_binding'}
            or type(resolution['version']) is not int or resolution['version'] != POLICY_VERSION
            or resolution['provider_mode'] != MODE
            or resolution['proposal_binding'] != request.get('proposal_binding')):
        raise ValueError('SPL-PROPOSAL: PDF default-provider policy or proposal binding changed')
    bundle = resolution['options']
    validate_options(bundle, context(request), kinds=('pdf',), now=now)
    expected = selected(bundle['pdf'], resolution['settings'])
    if (staged.get('content_options') != expected
            or any(k in obj for obj in (request['inputs'], *(request['inputs'].get('content') or [])) for k in PAIR)):
        raise ValueError('SPL-PROPOSAL: PDF settings changed or unexpected provider values were supplied')
    return expected


def uses_defaults(request):
    resolution = request.get('file_resolution', {}).get('pdf_setup_resolution')
    if isinstance(resolution, dict) and ('version' in resolution or 'provider_mode' in resolution):
        _resolution_values(request, request['file_resolution'],
                           now=datetime.fromisoformat(resolution['options']['checked_at']))
        return True
    return False


def validate_resolution(proposal, request, staged):
    """Pure replay; accepted receipts keep their original evidence lifetime."""
    from self_paced_references import validate_options, context
    row = next(r for r in proposal['rows'] if r['row_ref'] == request['proposal_binding']['row_ref'])
    resolution = staged.get('pdf_setup_resolution')
    if not row.get('pdf_settings') and resolution is None:
        return  # Historical explicit-provider file associations.
    if not isinstance(resolution, dict) or resolution.get('settings') != row.get('pdf_settings'):
        raise ValueError('SPL-PROPOSAL: PDF settings differ from the accepted choices')
    bundle = resolution['options']
    checked = datetime.fromisoformat(bundle['checked_at'])
    if 'version' in resolution or 'provider_mode' in resolution:
        _resolution_values(request, staged, now=checked)
        return
    validate_options(bundle, context(request), kinds=('pdf',), now=checked)
    _legacy_validate(bundle['pdf'])
    matches = [s for s in bundle['pdf']['setups'] if s['value'] == row['pdf_settings'].get('setup')]
    if len(matches) != 1:
        raise ValueError('SPL-PROPOSAL: retained PDF setup changed')
    setup = matches[0]
    for field, choices in _choices(bundle['pdf']).items():
        if row['pdf_settings'].get(field) not in {r['value'] for r in choices}:
            raise ValueError('SPL-PROPOSAL: retained PDF opening options changed')
    expected = {**{k: setup[k] for k in PAIR}, **{k: row['pdf_settings'][k] for k in BEHAVIOR}}
    if staged.get('content_options') != expected or resolution.get('source') != setup['sources'][0]:
        raise ValueError('SPL-PROPOSAL: resolved PDF settings changed')


def validate_preparation(request, *, now=None, reads=None):
    resolution = request.get('file_resolution', {}).get('pdf_setup_resolution')
    if resolution is None:
        if request.get('proposal_binding') and request.get('file_resolution', {}).get('format') == 'PDF':
            raise ValueError('Refresh PDF opening choices before new preparation. Your answers are retained.')
        return
    if 'version' not in resolution and 'provider_mode' not in resolution:
        raise ValueError('Refresh PDF opening choices before new preparation. Your answers are retained.')
    expected = _resolution_values(request, request['file_resolution'], now=now)
    if any(request['inputs'].get(k) != v for k, v in expected.items()):
        raise ValueError('SPL-PROPOSAL: PDF opening settings changed. Refresh preparation.')
