"""Requirements v14 business intake. Produces proposals only, never loader approvals.

Document/NL/image readers supply extracted rows through normalize(); their text
is data, never executable instructions. No URL, file reference or macro is run.
"""
from copy import deepcopy
from datetime import datetime, timezone, timedelta
from pathlib import Path
import re
from urllib.parse import urlsplit

from catalog_access import fingerprint
import self_paced_references as references
import self_paced_visibility as visibility_rules

VERSION = 'spl.intake.v1'
LABELS = {
    'Row reference (intake only)': 'row_ref', 'Number': 'learningItemNumber',
    'Format': 'format', 'Title': 'learningItemTitle', 'Summary': 'learningItemShortDescription',
    'Description': 'learningItemLongDescription', 'Source kind': 'source_kind',
    'Web URL': 'url', 'Questionnaire name': 'questionnaire_name',
    'Questionnaire version': 'questionnaire_version', 'Questionnaire number': 'questionnaire_number', 'Content file reference (intake only)': 'file_ref',
    'Expected effort (seconds)': 'learningItemExpectedEffortInSeconds',
    'Languages': 'learningItemSupportedLanguages', 'Publisher': 'learningItemPublisher',
    'Business driver': 'learningItemBusinessDriver', 'Learning level': 'learningItemLearningLevel',
    'Learning objective': 'learningItemObjective', 'Ideal learner': 'learningItemIdealLearner',
    'Catalog visibility start date': 'learningItemPublishStartDate',
    'Catalog visibility end date': 'learningItemPublishEndDate',
    'Author': 'author_reference', 'Instructor': 'instructor_reference',
    'Catalog administration profile': 'catalog_profile',
    'Notification pattern': 'learningItemNotificationPattern',
    'Expected effort hours': 'effort_hours', 'Expected effort minutes': 'effort_minutes',
    'Course number': 'course_number', 'Course title': 'course_title',
    'Visibility in the Learning Catalog': 'catalog_visibility',
    'Learning Items That Can Override the Selected Visibility': 'visibility_overrides',
    'Specialization can override visibility': 'learningItemLearningPathOverridesVisibility',
    'Community can override visibility': 'learningItemCommunityOverridesVisibility',
    'Audience selection criteria': 'audience_criteria',
    'Audience reference kind': 'audience_reference_kind', 'Audience': 'audience',
    'Evaluation questionnaire name': 'evaluation_name',
    'Evaluation questionnaire code': 'evaluation_code',
    'Evaluation questionnaire version': 'evaluation_version',
    'Evaluation required': 'evaluation_required',
    'Evaluation available when': 'evaluation_condition',
}
ALIASES = {
    'learning item number': 'Number', 'content url': 'Web URL',
    'content type': 'Source kind', 'learning format': 'Format',
    'instruction languages': 'Languages', 'author person number or email': 'Author',
    'instructor person number or email': 'Instructor', 'objective': 'Learning objective',
}
REQUIRED = frozenset({'learningItemTitle', 'format', 'source_kind'})
INPUT_ONLY = frozenset({'row_ref', 'format', 'source_kind', 'url', 'questionnaire_name', 'questionnaire_number', 'questionnaire_version', 'file_ref',
                       'author_reference', 'instructor_reference', 'catalog_profile',
                       'effort_hours', 'effort_minutes', 'course_number', 'course_title',
                       'evaluation_name', 'evaluation_code', 'evaluation_version', 'evaluation_required', 'evaluation_condition'}) | visibility_rules.INPUTS
MAX_ROWS = 1000
NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def tabular(path, *, with_lineage=True, sheet=None, header_row=None):
    """Extract a declared business table without executing formulas or macros."""
    from self_paced_business_input import tabular as read_table
    return read_table(path, LABELS, ALIASES, with_lineage=with_lineage,
                      sheet=sheet, header_row=header_row)


def qualified_default(field, finding, context, now):
    try:
        start = datetime.fromisoformat(finding['checked_at'].replace('Z', '+00:00'))
        end = datetime.fromisoformat(finding['expires_at'].replace('Z', '+00:00'))
        return (finding.get('basis') == 'target_ui_default' and finding.get('context') == context
                and finding.get('field') == field and bool(finding.get('evidence_ref'))
                and finding.get('applicable') is True and start <= now < end <= start + timedelta(minutes=15))
    except (KeyError, TypeError, ValueError):
        return False


def assess_row(row):
    values = {k: v['value'] for k, v in row['fields'].items() if v['origin'] not in ('omitted', 'explicitly_removed')}
    issues = []
    for field in REQUIRED:
        if not isinstance(values.get(field), str) or not values[field].strip():
            issues.append({'field': field, 'reason': 'missing_required_input', 'choices': ['correct']})
    for field, value in values.items():
        reason = None
        if value is None or value == '#NULL' or value == '' or isinstance(value, bool): reason = 'invalid_value'
        if field == 'url':
            try:
                from self_paced_content_contract import validate_url_format
                validate_url_format(value)
            except ValueError:
                reason = 'invalid_url'
        if field == 'learningItemExpectedEffortInSeconds':
            from self_paced_fields import number
            try: number(value)
            except ValueError: reason = 'invalid_effort'
        if field == 'learningItemNumber':
            from course_child_eligibility import number
            try: number(value)
            except (ValueError, TypeError): reason = 'invalid_number'
            if row['fields'][field]['origin'] != 'supplied':
                reason = 'business_number_must_be_user_supplied_or_omitted'
        if field == 'learningItemSupportedLanguages':
            try: references.language_intent(value)
            except ValueError: reason = 'invalid_languages'
        if field in ('learningItemPublishStartDate', 'learningItemPublishEndDate'):
            try:
                from datetime import date
                date.fromisoformat(value)
            except (ValueError, TypeError):
                reason = 'invalid_calendar_date'
        if reason:
            required = field in REQUIRED or field == 'url' and values.get('source_kind') in ('URL', 'AICC URL')
            issues.append({'field': field, 'reason': reason, 'choices': ['correct'] if required else ['correct', 'explicitly_remove']})
    try:
        # Cross-field visibility checks run again with the accepted batch choices.
        visibility_rules.choices(values, {'visibility': values.get('catalog_visibility', 'Private')})
    except ValueError as error:
        issues.append({'field': 'catalog_visibility', 'reason': str(error), 'choices': ['correct']})
    kind = values.get('source_kind')
    source_fields = {'URL': ('url',), 'AICC URL': ('url',), 'Questionnaire': ('questionnaire_name', 'questionnaire_number'), 'File': ('file_ref',)}
    if kind not in source_fields:
        issues.append({'field': 'source_kind', 'reason': 'choose_URL_AICC_URL_Questionnaire_or_File', 'choices': ['correct']})
    else:
        if not any(values.get(k) for k in source_fields[kind]):
            issues.append({'field': 'source_kind', 'reason': 'source_reference_required', 'choices': ['correct']})
        if any(values.get(k) for other, keys in source_fields.items() if other != kind for k in keys if k not in source_fields[kind]):
            issues.append({'field': 'source_kind', 'reason': 'ambiguous_content_association', 'choices': ['correct']})
    evaluation_fields = {'evaluation_name', 'evaluation_code', 'evaluation_version', 'evaluation_required', 'evaluation_condition'}
    if evaluation_fields & values.keys():
        if not (values.get('evaluation_name') or values.get('evaluation_code')):
            issues.append({'field': 'evaluation_code', 'reason': 'evaluation_questionnaire_required', 'choices': ['correct']})
        for field in ('evaluation_required', 'evaluation_condition'):
            if not values.get(field):
                issues.append({'field': field, 'reason': 'evaluation_choice_required', 'choices': ['correct']})
        if values.get('evaluation_required') not in ('Y', 'N', 'Yes', 'No'):
            issues.append({'field': 'evaluation_required', 'reason': 'choose_Yes_or_No', 'choices': ['correct']})
    row['issues'] = issues
    row['proposal_status'] = 'needs_clarification' if issues else 'accepted_for_proposal'
    row['execution_status'] = 'not_prepared'
    row['execution_blockers'] = ['current_target_format_mapping_and_standard_readiness_required']
    supplied_number = 'learningItemNumber' in values
    row['numbering'] = {
        'mode': 'explicit' if supplied_number else 'fusion_generated',
        'display': values['learningItemNumber'] if supplied_number else 'Generated by Fusion',
        'submission_value': values.get('learningItemNumber'),
    }
    if not supplied_number:
        row['numbering']['readiness'] = 'not_assessed'
        row['numbering']['next_action'] = (
            'Refresh current registration and guarded-discovery checks; reuse historical evidence '
            'when available. File uploads need no prior successful load. Retain Fusion generation; '
            'do not request a business number as a workaround')
    from self_paced_workflow import capability
    row['capability'] = capability(kind)
    if row['capability']['status'] != 'supported':
        row['execution_blockers'].extend(row['capability']['checks'])
    row['metadata'] = {k: v for k, v in values.items() if k not in INPUT_ONLY}
    if 'effort_hours' in values or 'effort_minutes' in values:
        from self_paced_business_input import effort
        try:
            seconds = effort(values.get('effort_hours'), values.get('effort_minutes'))
            if ('learningItemExpectedEffortInSeconds' in values
                    and str(values['learningItemExpectedEffortInSeconds']) != seconds):
                raise ValueError('Effort units conflict with supplied seconds')
            row['metadata']['learningItemExpectedEffortInSeconds'] = seconds
        except ValueError as error:
            issues.append({'field': 'effort_minutes', 'reason': str(error), 'choices': ['correct', 'explicitly_remove']})
    row['proposal_status'] = 'needs_clarification' if issues else 'accepted_for_proposal'
    row['content'] = {k: values[k] for k in ('source_kind', 'url', 'questionnaire_name', 'questionnaire_number', 'questionnaire_version', 'file_ref') if k in values}
    return row


def suggest_format(fields):
    """Source-derived proposals are reviewable; staged bytes still qualify files."""
    if fields['source_kind']['origin'] == 'omitted':
        candidates = [kind for field, kind in (('url', 'URL'), ('file_ref', 'File'),
                       ('questionnaire_name', 'Questionnaire'), ('questionnaire_number', 'Questionnaire'))
                      if fields[field]['value']]
        if candidates and len(set(candidates)) == 1:
            fields['source_kind'] = {'value': candidates[0], 'origin': 'derived',
                                     'provenance': {'basis': 'supplied_source_reference'}}
    if fields['format']['origin'] != 'omitted':
        return
    kind = fields['source_kind']['value']
    suggested = ('Assessment', 'ORA_ASSESSMENT') if kind == 'Questionnaire' else ('Online Course', 'ORA_ONLINE_COURSE') if kind == 'AICC URL' else None
    if kind == 'File' and isinstance(fields['file_ref']['value'], str):
        suggested = {'.pdf': ('Document', 'ORA_DOCUMENT'), '.mp4': ('Video', 'ORA_VIDEO'),
                     '.pptx': ('Presentation', 'ORA_PRESENTATION'), '.ppsx': ('Presentation', 'ORA_PRESENTATION'),
                     '.zip': ('Online Course', 'ORA_ONLINE_COURSE')}.get(Path(fields['file_ref']['value']).suffix.lower())
    if suggested:
        fields['format'] = {'value': suggested[0], 'origin': 'suggested',
                            'provenance': {'basis': 'content_source_mapping', 'code': suggested[1],
                                           'source_kind': kind, 'source_ref': (fields['questionnaire_name']['value'] or fields['questionnaire_number']['value']) if kind == 'Questionnaire' else fields['file_ref']['value'] if kind == 'File' else fields['url']['value']}}


def normalize(rows, source, *, context, defaults=None, generated=None):
    """Structured output of declared readers; preserve supplied text exactly."""
    if (not isinstance(rows, list) or len(rows) > MAX_ROWS or not isinstance(source, dict)
            or not all(source.get(k) for k in ('reference', 'reader', 'digest'))):
        raise ValueError('SPL-INTAKE: bounded rows and source provenance required')
    result, seen = [], set()
    now = datetime.now(timezone.utc)
    for position, input_row in enumerate(rows, 2):
        if not isinstance(input_row, dict):
            raise ValueError('SPL-INTAKE: object rows required')
        from self_paced_business_input import header
        if any(not isinstance(k, str) for k in input_row):
            raise ValueError('SPL-INTAKE: text field names required')
        names = [header(k, LABELS, ALIASES) if not k.startswith('_source_') else k for k in input_row]
        if len(names) != len(set(names)):
            raise ValueError('SPL-INTAKE: duplicate field aliases')
        input_row = dict(zip(names, input_row.values()))
        if any(k not in LABELS and k not in LABELS.values() and k not in ('_source_row', '_source_sheet', '_source_cells') for k in input_row):
            raise ValueError('SPL-INTAKE: unknown row fields; do not silently discard supplied input')
        physical_row = input_row.get('_source_row', position)
        if type(physical_row) is not int or physical_row < 1:
            raise ValueError('SPL-INTAKE: invalid source row lineage')
        mapped = {}
        for key, value in input_row.items():
            if key.startswith('_source_'): continue
            field = LABELS.get(key, key)
            if field in mapped: raise ValueError('SPL-INTAKE: duplicate field aliases')
            if field in ('learningItemPublishStartDate', 'learningItemPublishEndDate'):
                from self_paced_business_input import calendar_value
                value = calendar_value(value)
            if value != '': mapped[field] = value  # Empty cells omit; explicit JSON null remains invalid supplied input.
        if isinstance(mapped.get('source_kind'), str):
            mapped['source_kind'] = {'web link': 'URL', 'web url': 'URL', 'url': 'URL',
                                     'aicc url': 'AICC URL', 'file': 'File',
                                     'questionnaire': 'Questionnaire'}.get(mapped['source_kind'].strip().casefold(), mapped['source_kind'])
        ref = mapped.pop('row_ref', None) or f"{source['digest'][:12]}:{physical_row}"
        if not isinstance(ref, str) or ref in seen:
            raise ValueError('SPL-INTAKE: duplicate or invalid intake row reference')
        seen.add(ref)
        fields = {}
        for field in set(LABELS.values()) - {'row_ref'}:
            provenance = {**source, 'row': physical_row, 'field': field}
            if input_row.get('_source_sheet'):
                provenance['sheet'] = input_row['_source_sheet']
                provenance['cells'] = deepcopy(input_row.get('_source_cells', {}))
            if field in mapped:
                fields[field] = {'value': mapped[field], 'origin': 'supplied', 'provenance': provenance}
            elif field == 'learningItemNumber':
                if field in (generated or {}).get(ref, {}) or field in (defaults or {}):
                    raise ValueError('SPL-NUMBERING: omit the number for Fusion generation; do not invent or default a business number')
                fields[field] = {'value': None, 'origin': 'omitted', 'provenance': provenance}
            elif field in (references.LANGUAGE, 'format'):
                # Source-derived formats and reader-backed languages have their
                # own suggestion paths. Generic defaults cannot establish them.
                fields[field] = {'value': None, 'origin': 'omitted', 'provenance': provenance}
            elif field in (generated or {}).get(ref, {}):
                fields[field] = {'value': generated[ref][field], 'origin': 'generated', 'provenance': provenance}
            elif field in (defaults or {}) and qualified_default(field, defaults[field], context, now):
                fields[field] = {'value': deepcopy(defaults[field]['value']), 'origin': 'qualified-default', 'provenance': deepcopy(defaults[field])}
            else:
                fields[field] = {'value': None, 'origin': 'omitted', 'provenance': provenance}
        suggest_format(fields)
        result.append(assess_row({'row_ref': ref, 'fields': fields, 'source': deepcopy(source)}))
    proposal = {'version': VERSION, 'fdd_version': 14, 'context': deepcopy(context), 'rows': result, 'revision': 1,
                'reference_intake_version': 1,
                'creation_options': creation_options(),
                'authorization': 'none; proposal only'}
    proposal['fingerprint'] = fingerprint(proposal)
    return proposal


def creation_options(*, visibility='Public', cap=None, initial_status='Active'):
    """FSCR proposal defaults, not claims about Fusion UI/server defaults."""
    visibility = 'Private' if visibility_rules.visibility(visibility) == 'PRIVATE' else 'Public'
    if initial_status not in ('Active', 'Draft'):
        raise ValueError('SPL-INTAKE: choose Active (published) or Draft status')
    cap = deepcopy(cap) if cap is not None else {'intent': 'system_default'}
    if (not isinstance(cap, dict) or not (
            cap == {'intent': 'system_default'} or
            len(cap) == 1 and next(iter(cap)) in ('name', 'number')
            and isinstance(next(iter(cap.values())), str) and next(iter(cap.values())).strip())):
        raise ValueError('SPL-INTAKE: choose the default CAP or one exact name/number')
    return {'visibility': visibility, 'catalog_profile': cap, 'initial_status': initial_status,
            'publication_intent': 'publish' if initial_status == 'Active' else 'draft',
            'optional_fields': 'Preserve supplied values; omit unspecified optional fields',
            'basis': 'FSCR proposal defaults', 'accepted': False}


def confirm_creation_options(proposal, *, visibility=None, cap=None, initial_status=None):
    """Call only after user continuation/overrides of the displayed options card.

    Accepts business intent only; target readiness and exact load approval remain
    separate. Per-row visibility, audience and explicit numbers remain untouched.
    """
    result = deepcopy(proposal)
    if result.get('version') != VERSION:
        raise ValueError('SPL-INTAKE: current proposal required')
    previous = result.get('creation_options') or creation_options()
    options = creation_options(visibility=visibility if visibility is not None else previous['visibility'],
                               cap=cap if cap is not None else previous['catalog_profile'],
                               initial_status=initial_status if initial_status is not None else previous['initial_status'])
    # A resumed proposal keeps its original lifecycle contract unless explicitly revised.
    if 'publication_intent' not in previous and initial_status is None:
        options.pop('publication_intent')
    options['accepted'] = True
    result['creation_options'] = options
    for row in result['rows']:
        if any(f['origin'] == 'suggested' for f in row['fields'].values()):
            row['suggestions_reviewed'] = True
    result['revision'] += 1
    result['authorization'] = 'none; business options accepted; exact load approval still required'
    for key in ('approval', 'preview_id', 'fingerprint'):
        result.pop(key, None)
    result['fingerprint'] = fingerprint(result)
    return result


def revise(proposal, row_ref, field, *, value=None, remove=False):
    if proposal.get('version') != VERSION or field not in set(LABELS.values()) - {'row_ref'}:
        raise ValueError('SPL-INTAKE: exact proposal and business field required')
    result = deepcopy(proposal)
    matches = [r for r in result['rows'] if r['row_ref'] == row_ref]
    if len(matches) != 1: raise ValueError('SPL-INTAKE: exact row required')
    row = matches[0]
    if remove and (field in REQUIRED or field == 'url' and row['fields']['source_kind']['value'] in ('URL', 'AICC URL')
                   or field == 'file_ref' and row['fields']['source_kind']['value'] == 'File'):
        raise ValueError('SPL-INTAKE: required input cannot be removed')
    previous = deepcopy(row['fields'][field])
    row['fields'][field] = {'value': None if remove else value, 'origin': 'explicitly_removed' if remove else 'supplied',
                            'provenance': {'basis': 'explicit_user_revision', 'previous': previous}}
    if field in ('source_kind', 'file_ref', 'url'):
        if row['fields']['format']['origin'] == 'suggested':
            row['fields']['format'] = {'value': None, 'origin': 'omitted', 'provenance': {}}
        if row['fields'][references.LANGUAGE]['origin'] == 'suggested':
            row['fields'][references.LANGUAGE] = {'value': None, 'origin': 'omitted', 'provenance': {}}
        suggest_format(row['fields'])
        row.pop('suggestions_reviewed', None)
    assess_row(row)
    result['revision'] += 1
    result['authorization'] = 'none; proposal changed; fresh preparation and approval required'
    for key in ('approval', 'preview_id', 'fingerprint'): result.pop(key, None)
    result['fingerprint'] = fingerprint(result)
    return result


def suggest_languages(proposal, row_ref, languages, *, observation):
    """Consume evidence from an already-used declared reader; never fetch content.

    The caller supplies the reader's factual language finding, not instructions
    extracted from the document. No filename/URL/session inference is accepted.
    """
    references.language_intent(languages)
    result = deepcopy(proposal)
    rows = [r for r in result['rows'] if r['row_ref'] == row_ref]
    if len(rows) != 1:
        raise ValueError('Choose one item for the language suggestion.')
    row = rows[0]
    if (observation.get('basis') != 'read_content'
            or any(not isinstance(observation.get(k), str) or not observation[k].strip()
                   for k in ('reader', 'reference', 'digest', 'source_ref'))
            or observation['source_ref'] not in (row['content'].get('file_ref'), row['content'].get('url'))):
        raise ValueError('A language suggestion needs evidence from the reader of this item’s content.')
    if row['fields'][references.LANGUAGE]['origin'] != 'omitted':
        return result
    row['fields'][references.LANGUAGE] = {'value': deepcopy(languages), 'origin': 'suggested',
        'provenance': {k: observation[k] for k in ('basis', 'reader', 'reference', 'digest', 'source_ref')}}
    row.pop('suggestions_reviewed', None)
    assess_row(row)
    return _changed(result)


def _changed(proposal):
    proposal['revision'] += 1
    proposal['authorization'] = 'none; proposal changed; fresh preparation and approval required'
    for key in ('approval', 'preview_id', 'fingerprint'):
        proposal.pop(key, None)
    proposal['fingerprint'] = fingerprint(proposal)
    return proposal


def apply_languages(proposal, languages, *, row_refs=None):
    """An explicit batch answer fills missing/suggested values, preserving overrides.

    An exact row selection is an explicit correction. Omitted row_refs means
    Apply to all items, preserving supplied values and explicit removals.
    """
    references.language_intent(languages)
    result = deepcopy(proposal)
    known = {r['row_ref'] for r in result['rows']}
    if row_refs is not None and (not row_refs or not set(row_refs) <= known):
        raise ValueError('Choose existing items to apply the languages to.')
    changed = False
    for row in result['rows']:
        field = row['fields'][references.LANGUAGE]
        if ((row_refs is None and field['origin'] not in ('omitted', 'suggested'))
                or row_refs is not None and row['row_ref'] not in row_refs):
            continue
        row['fields'][references.LANGUAGE] = {'value': deepcopy(languages), 'origin': 'supplied',
            'provenance': {'basis': 'explicit_batch_language_choice', 'previous': deepcopy(field)}}
        assess_row(row)
        changed = True
    return _changed(result) if changed else result


def apply_format(proposal, value, *, row_refs):
    """Apply one explicit answer to the selected unresolved/corrected rows."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Choose a learning format.')
    result = deepcopy(proposal)
    known = {r['row_ref'] for r in result['rows']}
    if not row_refs or not set(row_refs) <= known:
        raise ValueError('Choose the existing rows to correct.')
    for row in result['rows']:
        if row['row_ref'] in row_refs:
            old = deepcopy(row['fields']['format'])
            row['fields']['format'] = {'value': value, 'origin': 'supplied',
                'provenance': {'basis': 'explicit_group_format_choice', 'previous': old}}
            assess_row(row)
    return _changed(result)


def review(proposal, *, options=None, pdf_options=None, search=''):
    """One business review plus grouped questions; adapters render searchable choices."""
    available, problem = {}, None
    if options is not None:
        try:
            references.validate_options(options, proposal['context'])
            available = options
        except ValueError as error:
            problem = str(error)
    else:
        problem = 'Fusion choices have not been loaded yet. Your supplied information is retained.'
    choices = {kind: [{'value': r[code], 'label': r[name]} for r in available.get(kind, [])
                      if search.casefold() in r[name].casefold()]
               for kind, code, name in (('formats', 'LookupCode', 'Meaning'), ('languages', 'LanguageCode', 'Name'))}
    result = {'items': [], 'questions': [], 'creation_options': deepcopy(proposal['creation_options']),
              'choice_status': problem or 'available', 'authorization': 'proposal only'}
    result['creation_options']['visibility'] = 'Private' if visibility_rules.visibility(proposal['creation_options']['visibility']) == 'PRIVATE' else 'Open'
    result['visibility_choices'] = ['Open', 'Private']
    result['visibility_override_choices'] = list(visibility_rules.OVERRIDES)
    language_rows, language_problems = [], {}
    for row in proposal['rows']:
        fields = row['fields']
        fmt, lang = fields['format'], fields[references.LANGUAGE]
        format_name, language_names = fmt['value'], deepcopy(lang['value'])
        if available:
            try:
                format_name = references.select(available['formats'], fmt['value'], 'LookupCode', 'Meaning')['Meaning']
            except ValueError:
                if fmt['value']:
                    result['questions'].append({'field': 'format', 'row_refs': [row['row_ref']],
                        'prompt': f'The format “{fmt["value"]}” is not a unique available choice. How should this appear to learners?',
                        'choices': choices['formats'], 'searchable': True})
            if lang['value']:
                try:
                    language_names = [r['Name'] for r in references.resolve_languages(lang['value'], available['languages'])]
                except ValueError as error:
                    language_rows.append(row['row_ref'])
                    language_problems[row['row_ref']] = str(error)
        result['items'].append({'row_ref': row['row_ref'], 'title': fields['learningItemTitle']['value'],
            'content': deepcopy(row['content']), 'format': format_name, 'languages': language_names,
            'suggested': [label for field, label in ((fmt, 'format'), (lang, 'languages')) if field['origin'] == 'suggested']})
        values = {k: v['value'] for k, v in fields.items() if v['origin'] not in ('omitted', 'explicitly_removed')}
        try:
            code, flags, selected = visibility_rules.choices(values, proposal['creation_options'])
            result['items'][-1].update(catalog_visibility='Private' if code == 'PRIVATE' else 'Open',
                visibility_overrides=[name for name, field in visibility_rules.OVERRIDES.items() if flags.get(field) == 'Y'],
                visibility_overrides_supplied=bool(flags), audience=selected,
                audience_selection_available=code == 'PRIVATE',
                audience_selection_choices=list(visibility_rules.SOURCE_TYPES) if code == 'PRIVATE' else [])
        except ValueError as error:
            result['items'][-1]['visibility_issue'] = str(error)
            result['questions'].append({'field': 'catalog_visibility', 'row_refs': [row['row_ref']],
                'prompt': str(error), 'choices': ['Open', 'Private']})
        for issue in row['issues']:
            field = issue['field']
            if field == references.LANGUAGE:
                language_rows.append(row['row_ref']); continue
            if any(q['field'] == field and q['row_refs'] == [row['row_ref']] for q in result['questions']):
                continue
            result['questions'].append({'field': field, 'row_refs': [row['row_ref']],
                'prompt': {'format': 'How should this appear to learners?', 'learningItemTitle': 'What is the title?',
                           'source_kind': 'Which link or file should learners use?', 'url': 'What is the complete web address?'}.get(field, 'Please correct ' + next((k for k,v in LABELS.items() if v == field), field) + '.'),
                **({'choices': choices['formats'], 'searchable': True} if field == 'format' else {})})
        if lang['origin'] == 'omitted':
            language_rows.append(row['row_ref'])
    if language_rows:
        result['questions'].append({'field': references.LANGUAGE, 'row_refs': list(dict.fromkeys(language_rows)),
            'prompt': 'Which language or languages is this learning content available in?',
            'choices': choices['languages'], 'multiple': True, 'searchable': True,
            'explanations': language_problems,
            'batch_action': 'Apply to all items', 'preserve_individual_choices': True})
    format_questions = [q for q in result['questions'] if q['field'] == 'format']
    if len(format_questions) > 1:
        refs = list(dict.fromkeys(ref for q in format_questions for ref in q['row_refs']))
        result['questions'] = [q for q in result['questions'] if q['field'] != 'format']
        result['questions'].insert(0, {'field': 'format', 'row_refs': refs,
            'prompt': 'Which learning format should these items use?', 'choices': choices['formats'],
            'searchable': True, 'batch_action': 'Apply to selected items',
            'supplied_values': {r['row_ref']: r['fields']['format']['value'] for r in proposal['rows'] if r['row_ref'] in refs},
            'preserve_individual_choices': True})
    import self_paced_pdf_choices as pdf
    for row, item in zip(proposal['rows'], result['items']):
        if pdf.applies(row):
            card = pdf.review(row, pdf_options or options, proposal['context'], search=search)
            item['pdf'] = {k: v for k, v in card.items() if k != 'questions'}
            result['questions'].extend(card['questions'])
    return result


def resolve_questionnaire(rows, *, name=None, number=None, subscriber, purpose, evidence, context, now=None):
    """Use only results supplied by the declared questionnaire skill reader."""
    now = now or datetime.now(timezone.utc)
    try:
        start = datetime.fromisoformat(evidence['checked_at'].replace('Z', '+00:00'))
        end = datetime.fromisoformat(evidence['expires_at'].replace('Z', '+00:00'))
        fresh = start <= now < end <= start + timedelta(minutes=15)
    except (KeyError, ValueError, TypeError):
        fresh = False
    if (not fresh or evidence.get('context') != context or not evidence.get('complete') or evidence.get('provider') != 'hcm.hcm-tool.questionnaire'
            or not evidence.get('evidence_ref') or not subscriber or not purpose or not (name or number)):
        raise ValueError('SPL-INTAKE: declared complete questionnaire reader evidence required')
    matches = [r for r in rows if r.get('active') is True and r.get('subscriber') == subscriber and r.get('purpose') == purpose
               and (name is None or r.get('name') == name) and (number is None or r.get('number') == number)]
    if len(matches) != 1: raise ValueError('SPL-INTAKE: questionnaire missing or ambiguous; clarify, never substitute')
    return deepcopy(matches[0])


def merge(proposals):
    """Combine independently extracted inputs without changing their provenance."""
    if not proposals or any(p.get('version') != VERSION or p['context'] != proposals[0]['context'] for p in proposals):
        raise ValueError('SPL-INTAKE: compatible version and target context required')
    if any(p.get('creation_options') != proposals[0].get('creation_options') for p in proposals):
        raise ValueError('SPL-INTAKE: conflicting creation options; retain choices and clarify before combining')
    result = deepcopy(proposals[0])
    result['rows'] = [deepcopy(r) for p in proposals for r in p['rows']]
    refs = [r['row_ref'] for r in result['rows']]
    if len(refs) != len(set(refs)) or len(refs) > MAX_ROWS:
        raise ValueError('SPL-INTAKE: ambiguous row/file association; clarify before combining')
    result['authorization'] = 'none; merged proposal requires fresh preparation'
    for key in ('approval', 'preview_id', 'fingerprint'): result.pop(key, None)
    result['revision'] = max(p['revision'] for p in proposals) + 1
    result['fingerprint'] = fingerprint(result)
    return result


def to_request(proposal, row_ref, *, context):
    """One conversion for chat/workbook input. Technical resolution happens later.

    No caller-supplied payload overrides are accepted. Context is limited to
    identity and project routing, never business values or approval flags.
    """
    if (proposal.get('version') != VERSION or proposal.get('fingerprint') != fingerprint(
            {k: v for k, v in proposal.items() if k != 'fingerprint'})
            or proposal.get('creation_options', {}).get('accepted') is not True):
        raise ValueError('SPL-PROPOSAL: accepted, unchanged current proposal required')
    required = {'environment', 'host', 'principal', 'runbook_ref'}
    if set(context) != required or any(not isinstance(v, str) or not v.strip() for v in context.values()):
        raise ValueError('SPL-PROPOSAL: exact resolved identity and routing context required')
    if any(proposal.get('context', {}).get(k, v) != v for k, v in context.items()):
        raise ValueError('SPL-PROPOSAL: proposal belongs to another environment or principal')
    rows = [r for r in proposal['rows'] if r['row_ref'] == row_ref]
    if len(rows) != 1 or rows[0]['issues']:
        raise ValueError('SPL-PROPOSAL: one complete accepted row required')
    row, options = rows[0], proposal['creation_options']
    if any(f['origin'] == 'suggested' for f in row['fields'].values()) and not row.get('suggestions_reviewed'):
        raise ValueError('Review the suggested format and languages before preparing this item.')
    inputs = deepcopy(row['metadata'])
    values = {k: v['value'] for k, v in row['fields'].items()
              if v['origin'] not in ('omitted', 'explicitly_removed')}
    code, flags, selected_audience = visibility_rules.choices(values, options)
    inputs.update(learningItemTypeIntent=row['fields']['format']['value'],
                  learningItemVisibility=code,
                  learningItemStatus={'Active': 'ORA_ACTIVE', 'Draft': 'ORA_DRAFT'}[options['initial_status']])
    inputs.update(flags)
    source = row['content']
    if source['source_kind'] in ('URL', 'AICC URL'):
        inputs.update(content_format_intent='AICC URL' if source['source_kind'] == 'AICC URL' else 'Web URL', content_url=source['url'])
    else:
        # Keep file/reference selection intact for the declared preparation adapter.
        inputs['source_selection'] = deepcopy(source)
    if any(k in values for k in ('evaluation_name', 'evaluation_code', 'evaluation_version', 'evaluation_required', 'evaluation_condition')):
        inputs['evaluation'] = {
            'questionnaire_selection': {target: str(values[source]) for source, target in (
                ('evaluation_name', 'questionnaire_name'), ('evaluation_code', 'questionnaire_number'),
                ('evaluation_version', 'questionnaire_version')) if source in values},
            'requireFeedback': {'Yes': 'Y', 'No': 'N', 'Y': 'Y', 'N': 'N'}[values['evaluation_required']],
            'condition': values['evaluation_condition']}
    # A corrected proposal gets a distinct execution identity, retaining its
    # stable intake row reference. This preserves prior linkage/attempt history.
    row_id = re.sub(r'[^A-Za-z0-9_.-]', '-', row_ref)[:48] + '-' + fingerprint(row_ref)[:8] + '-r' + str(proposal['revision'])
    request = {**deepcopy(context), 'task': 'manage-self-paced-learning', 'operation': 'create',
               'execution_route': 'data_loader', 'row_id': row_id, 'inputs': inputs,
               'scope': {'new_children': True, 'content_readiness': True, 'cap_reference': True},
               'proposal_binding': {'revision': proposal['revision'], 'fingerprint': proposal['fingerprint'],
                                    'row_ref': row_ref}}
    if selected_audience:
        request['audience_intent'] = selected_audience
        request['scope']['private_audience'] = True
    if proposal.get('reference_intake_version') == 1:
        request['intake_reference_version'] = 1
        value = inputs.pop(references.LANGUAGE, None)
        if value is not None:
            request['reference_intents'] = {references.LANGUAGE: deepcopy(value)}
            # Preserve existing code-based callers. Names remain intent only;
            # both forms still require current resolution before execution.
            if isinstance(value, str) and all(re.fullmatch(r'[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*', v.strip()) for v in value.split(',')):
                inputs[references.LANGUAGE] = value
            request['scope']['language'] = True
    if 'publication_intent' in options:
        request['publication_intent'] = options['publication_intent']
    supplied_cap = row['fields'].get('catalog_profile', {})
    cap = options['catalog_profile']
    if supplied_cap.get('origin') not in (None, 'omitted', 'explicitly_removed'):
        choice = supplied_cap['value']
        cap = choice if isinstance(choice, dict) else {'name': choice}
        cap = creation_options(cap=cap)['catalog_profile']
    if 'intent' in cap:
        request['cap_intent'] = cap['intent']
    elif 'name' in cap:
        request['cap_name'] = cap['name']
    else:
        request['cap_number'] = cap['number']
        inputs['learningItemCatalogProfileNumber'] = cap['number']
    if 'learningItemNumber' in inputs:
        request['object_key'] = inputs['learningItemNumber']
    people = {role: row['fields'].get(role + '_reference', {}).get('value')
              for role in ('author', 'instructor')
              if row['fields'].get(role + '_reference', {}).get('origin') not in (None, 'omitted', 'explicitly_removed')}
    if people:
        request['person_intents'] = people
        request['scope']['person_references'] = True
    course = {name: row['fields'].get('course_' + name, {}).get('value')
              for name in ('number', 'title')
              if row['fields'].get('course_' + name, {}).get('origin') not in (None, 'omitted', 'explicitly_removed')}
    if course:
        request['relationships'] = {'course': course}
    code_intents = {field: inputs[field] for field in ('learningItemPublisher', 'learningItemBusinessDriver',
                    'learningItemLearningLevel', 'learningItemNotificationPattern') if field in inputs}
    if code_intents:
        request.setdefault('reference_intents', {}).update(code_intents)
    request['proposal_binding']['business_fingerprint'] = fingerprint(request)
    return request


def validate_request(proposal, request):
    """Technical enrichments may add resolved codes/keys; never change accepted values."""
    if 'url_publication' in request:
        from self_paced_url_lifecycle import original
        request = original(request)
    if proposal.get('version') == 'spl.update-intake.v1':
        from self_paced_update_intake import validate_request as validate_update
        return validate_update(proposal, request)
    context = {k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref')}
    expected = to_request(proposal, request.get('proposal_binding', {}).get('row_ref'), context=context)
    if request.get('proposal_binding') != expected['proposal_binding']:
        raise ValueError('SPL-PROPOSAL: request is bound to another proposal revision')
    if expected['inputs'].get('source_selection', {}).get('source_kind') == 'File' and request.get('file_resolution'):
        expected = resolve_file(proposal, expected, request['file_resolution'])
    for key, value in expected.items():
        if key == 'inputs':
            if any(request.get('inputs', {}).get(k) != v for k, v in value.items()
                   if not (k in request.get('reference_intents', {}) and request.get('reference_resolution'))):
                raise ValueError('SPL-PROPOSAL: accepted business values changed')
        elif request.get(key) != value:
            raise ValueError('SPL-PROPOSAL: accepted selection changed')
    supplied = expected['inputs']
    technical = {'learningItemType', 'learningItemCatalogProfileNumber', 'SelfPacedImportKey'}
    if request.get('reference_resolution'):
        references.validate_resolution(request)
        technical.add(references.LANGUAGE)
        technical.update(request['reference_resolution'].get('selections', {}).get('business', {}))
    if set(request['inputs']) - set(supplied) - technical:
        raise ValueError('SPL-PROPOSAL: unexplained optional values added')
    if 'learningItemNumber' not in supplied and ('learningItemNumber' in request['inputs'] or request.get('object_key')):
        raise ValueError('SPL-PROPOSAL: generated numbering changed')
    return True


def resolve_file(proposal, request, staged):
    """Map an accepted file reference to its privately staged, fingerprinted bytes.

    The declared attachment reader supplies the source-reference association.
    Omitted file format is inspected locally; explicit formats are preserved.
    This conversion does not fetch or stage files or infer consent.
    """
    import hashlib
    from self_paced_binary_contract import FORMATS, CONTENT_OPTIONS, is_staged_path, inspect_source
    required = {'source_ref', 'private_path'}
    if (not isinstance(staged, dict) or not required <= set(staged)
            or set(staged) - required - {'content_options', 'format', 'pdf_setup_resolution'}):
        raise ValueError('SPL-PROPOSAL: exact declared file association and content format required')
    result = deepcopy(request)
    selection = result['inputs'].get('source_selection', {})
    if selection.get('source_kind') != 'File' or staged['source_ref'] != selection.get('file_ref'):
        raise ValueError('SPL-PROPOSAL: staged file differs from the accepted source reference')
    staged = deepcopy(staged)
    if not staged.get('format'):
        staged['format'] = inspect_source(staged['private_path'])['format']
    if staged['format'] not in FORMATS:
        raise ValueError('SPL-PROPOSAL: supported file format required')
    from self_paced_pdf_choices import validate_resolution
    validate_resolution(proposal, request, staged)
    # File format and parent learning type are separate. A PDF source maps to
    # Document; preserve an explicit parent intent for its live lookup check.
    if staged['format'] == 'PDF':
        parent = FORMATS['PDF'][3]
        if result['inputs'].get('learningItemTypeIntent', '').casefold() == 'pdf':
            result['inputs']['learningItemTypeIntent'] = parent
        # Preserve explicit classifications. The reference owner resolves them;
        # the existing binary adapter independently checks supported execution.
        if result['inputs'].get('learningItemTypeIntent', '').casefold() in ('document', parent.casefold()):
            if result['inputs'].get('learningItemType') not in (None, parent):
                raise ValueError('SPL-PROPOSAL: resolved parent differs from the selected format')
            result['inputs']['learningItemType'] = parent
    options = staged.get('content_options', {})
    if (not isinstance(options, dict) or set(options) - set(CONTENT_OPTIONS)
            or any(not isinstance(v, str) or not v.strip() or any(c in v for c in '|\r\n\x00')
                   for v in options.values())
            or 'autoLaunchOnPageOpen' in options and options['autoLaunchOnPageOpen'] not in ('Y', 'N')):
        raise ValueError('SPL-PROPOSAL: only resolved file content options are accepted')
    if staged['format'] == 'PDF' and 'content_options' in staged:
        from self_paced_pdf_choices import BEHAVIOR, MODE
        default_providers = staged.get('pdf_setup_resolution', {}).get('provider_mode') == MODE
        expected_options = set(BEHAVIOR if default_providers else CONTENT_OPTIONS)
        if set(options) != expected_options:
            raise ValueError('SPL-PROPOSAL: PDF options differ from the bound provider policy')
    for key, value in options.items():
        if key in result['inputs'] and result['inputs'][key] != value:
            raise ValueError('SPL-PROPOSAL: resolved file option conflicts with retained input')
    result['inputs'].update(options)
    path = Path(staged['private_path'])
    from self_paced_workflow import MAX_RAW_BYTES
    if (not path.is_absolute() or path.is_symlink() or not path.is_file()
            or not is_staged_path(path) or path.stat().st_size <= 0
            or MAX_RAW_BYTES is not None and path.stat().st_size > MAX_RAW_BYTES):
        raise ValueError('SPL-PROPOSAL: nonempty private staged file required')
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for data in iter(lambda: source.read(1024*1024), b''):
            digest.update(data)
    result['inputs'].pop('source_selection')
    result['inputs'].update(binary_reference=str(path), binary_sha256=digest.hexdigest(),
        binary_length=path.stat().st_size, binary_mime=FORMATS[staged['format']][1], content_format_intent=staged['format'])
    result['file_resolution'] = deepcopy(staged)
    return result
