"""Assess one EBS corporate card program CSV; prepare reviewed CREATE JSON offline."""
import argparse
import csv
import hashlib
import io
import json
import os
import stat
from pathlib import Path

from artifact_publication import _directory, publish_files
from prepare_fsm_package import ALLOWED, COMPANY, ROOT, UPLOAD, normalize_design

MAX_BYTES = 10 * 1024 * 1024
DIRECT = {
    'CARD_PROGRAM_NAME': 'CardProgramName',
    'CARD_TYPE_LOOKUP_CODE': 'CardTypeLookupCode',
    'CARD_BRAND_LOOKUP_CODE': 'CardBrandLookupCode',
    'DESCRIPTION': 'Description',
}
HISTORY = {
    'CARD_PROGRAM_ID', 'LAST_UPDATE_DATE', 'LAST_UPDATED_BY', 'LAST_UPDATE_LOGIN',
    'CREATION_DATE', 'CREATED_BY', 'LAST_DOWNLOAD_DATE', 'LAST_DOWNLOAD_SIZE',
    'AVERAGE_DOWNLOAD_SIZE', 'DOWNLOAD_COUNT',
}
# Candidate destinations require a source-value-bound human review. They are not
# declarations of EBS/Fusion semantic equivalence or permission for live lookups.
CANDIDATES = {
    'ADMIN_EMPLOYEE_ID': (COMPANY, {'CardAdminName'}),
    'ORG_ID': (COMPANY, {'BuName', 'PayablesBUName'}),
    'VENDOR_ID': (COMPANY, {'CardIssuerName', 'PartyNumber'}),
    'VENDOR_SITE_ID': (COMPANY, {'CardIssuerSiteName', 'Address1', 'Address2',
                              'Address3', 'Address4', 'City', 'Country', 'State',
                              'Province', 'PostalCode'}),
    'CARD_PROGRAM_CURRENCY_CODE': (COMPANY, {'PaymentCurrencyCode'}),
    'PAYMENT_DUE_FROM_CODE': (COMPANY, {'PaymentDueFromCode'}),
    'COMPANY_NUMBER': (COMPANY, {'CompanyNumber'}),
    'EXPENSE_CLEARING_CCID': (COMPANY, {'ExpenseCcidSegments', 'Name'}),
    'CARD_EMP_MATCHING_RULE': (UPLOAD, {'CardEmpMatchingRule'}),
    'CARD_EXP_TYPE_SOURCE_COL': (UPLOAD, {'CcExpTypSumSourceCol'}),
    'CARD_EXP_TYPE_MAP_TYPE_CODE': (UPLOAD, {'MapTypeCode'}),
    'CARD_EXP_TYPE_DETAIL_MAP_CODE': (UPLOAD, {'MapTypeCode1'}),
    'DETAIL_WAITING_DURATION': (UPLOAD, {'DetailWaitingDuration'}),
}
UNSUPPORTED = {
    'CARD_CODE_SET_ID', 'EXCEPTION_CLEARING_CCID',
    'EXPOSURE_LIMIT_AMOUNT', 'INACTIVE_DATE', 'ATTRIBUTE_CATEGORY',
    'AUTO_ITEMIZE_ENABLED_FLAG', 'COUNTRY_MAP_TYPE_CODE', 'SYSADMIN_ROLE_NAME',
    'DATA_FEED_LEVEL_CODE', 'GL_PROGRAM_NAME', 'MARKET_CODE',
    *(f'ATTRIBUTE{i}' for i in range(1, 16)),
    *(f'EXCLUDE_{name}_FLAG' for name in ('UNVERIFIED', 'PERSONAL', 'DISPUTED',
      'REJECTED', 'ACCT_EXCEPTION', 'UNRECONCILED', 'HELD')),
}
KNOWN = set(DIRECT) | HISTORY | set(CANDIDATES) | UNSUPPORTED
PROCUREMENT_EXCLUSIONS = {f'EXCLUDE_{name}_FLAG' for name in
    ('UNVERIFIED', 'PERSONAL', 'DISPUTED', 'REJECTED', 'ACCT_EXCEPTION', 'HELD')}


def read_bytes(path):
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('Input paths must not traverse directories')
    directory = _directory(path.parent, create=False)
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('Input must be a regular file')
            raw = stream.read(MAX_BYTES + 1)
    finally:
        os.close(directory)
    if len(raw) > MAX_BYTES:
        raise ValueError('Input exceeds 10 MB')
    return raw


def read_csv(path):
    raw = read_bytes(path)
    if b'\x00' in raw:
        raise ValueError('NUL characters in CSV are unsupported')
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    header = next(reader, [])
    names = [name.strip().upper() for name in header]
    if not names or any(not n for n in names) or len(set(names)) != len(names):
        raise ValueError('CSV requires unique nonempty headers after case/space normalization')
    if not set(DIRECT).difference({'DESCRIPTION'}) <= set(names):
        raise ValueError('CSV requires program name, type and brand headers')
    rows = list(reader)
    if len(rows) != 1 or len(rows[0]) != len(names):
        raise ValueError('Select exactly one program row with the same width as the header')
    if any(any(ord(c) < 32 for c in value) for value in header + rows[0]):
        raise ValueError('Control characters in headers or values are unsupported')
    return dict(zip(names, rows[0])), header, hashlib.sha256(raw).hexdigest()


def text(value):
    return isinstance(value, str) and bool(value.strip())


def checked_review(value):
    if not all(text(value.get(k)) for k in ('confirmedBy', 'reason', 'evidence')):
        raise ValueError('Each decision/supplement needs confirmedBy, reason and evidence')


def read_resolutions(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate resolution JSON key')
            result[key] = value
        return result
    return json.loads(read_bytes(path), object_pairs_hook=unique)


def missing_inputs(row, decisions, design, context):
    """Collect business questions; selections never qualify a target or a mapping."""
    questions = []
    company = design['rows'].get(COMPANY, {})
    company_requested = COMPANY in design['rows'] or any(
        entity == COMPANY and row.get(name, '').strip()
        and decisions.get(name, {}).get('action') != 'exclude'
        for name, (entity, _) in CANDIDATES.items())
    if company_requested:
        if not company.get('CompanyAccountName'):
            questions.append({
                'id': 'company_account_name', 'entity': COMPANY,
                'field': 'CompanyAccountName', 'answerLocation': 'supplements',
                'question': 'Which company account name should Fusion use? Choose an exact name '
                            'or authorize a naming rule. Do not assume the program name.',
            })
        if not company.get('CompanyNumber') and not row.get('COMPANY_NUMBER', '').strip():
            questions.append({
                'id': 'company_number', 'entity': COMPANY,
                'field': 'CompanyNumber', 'answerLocation': 'supplements',
                'question': 'What issuer-assigned company number should Fusion use? '
                            'For a nonproduction pilot, an explicitly authorized synthetic '
                            'number must be recorded as a test choice, not an EBS value.',
            })
    if (row.get('AUTO_ITEMIZE_ENABLED_FLAG', '').strip().upper() == 'Y'
            and decisions.get('AUTO_ITEMIZE_ENABLED_FLAG', {}).get('action') != 'exclude'
            and not context.get('expenseReportTemplates')):
        questions.append({
            'id': 'expense_report_templates',
            'answerLocation': 'dependencyContext.expenseReportTemplates',
            'owningTask': 'EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING',
            'question': 'Which expense report template(s), in which Fusion business unit(s), '
                        'should receive automatic itemization? Use an existing reviewed '
                        'source selection if supplied; otherwise ask the user to choose. '
                        'Verify exact target matches through the owning task before using them. '
                        'The selection does not supply card expense-type or default itemization mappings.',
        })
    return questions


def assess(source, environment, resolutions=None, itemization_baseline=None, itemization_references=None):
    if not text(environment):
        raise ValueError('Select a target environment for this assessment')
    row, headers, digest = read_csv(source)
    review = resolutions if resolutions is not None else {
        'sourceSha256': digest, 'environment': environment, 'decisions': {}, 'supplements': []}
    required = {'sourceSha256', 'environment', 'decisions', 'supplements'}
    if (not isinstance(review, dict)
            or not required <= set(review)
            or set(review) - required - {'dependencyContext'}
            or review['sourceSha256'] != digest or review['environment'] != environment):
        raise ValueError('Resolution file must match this source hash and selected environment')
    decisions, supplements = review['decisions'], review['supplements']
    if not isinstance(decisions, dict) or not isinstance(supplements, list):
        raise ValueError('Expected decisions object and supplements list')
    if set(decisions) - row.keys():
        raise ValueError('Resolution names a field absent from the source')
    context = review.get('dependencyContext', {})
    if not isinstance(context, dict) or set(context) - {'expenseReportTemplates'}:
        raise ValueError('Unsupported dependency context')
    templates = context.get('expenseReportTemplates', [])
    if not isinstance(templates, list):
        raise ValueError('Expense report template selections must be a list')
    seen_templates = set()
    for template in templates:
        if (not isinstance(template, dict) or set(template) != {
                'businessUnitName', 'templateName', 'confirmedBy', 'reason', 'evidence'}
                or not text(template['businessUnitName']) or not text(template['templateName'])):
            raise ValueError('Each template selection requires exact BU/name and review evidence')
        checked_review(template)
        key = (template['businessUnitName'], template['templateName'])
        if key in seen_templates:
            raise ValueError('Duplicate contextual template selection')
        seen_templates.add(key)
    design = {'operation': 'CREATE', 'rows': {ROOT: {}}}
    fields, blockers, provenance, excluded, not_applicable = [], [], {}, [], []
    dependency_results = []

    def assign(entity, target, value, origin):
        if (not isinstance(entity, str) or not isinstance(target, str)
                or entity not in ALLOWED or target not in ALLOWED[entity] or not text(value)):
            raise ValueError('Unsupported or empty target value')
        target_row = design['rows'].setdefault(entity, {})
        if target in target_row:
            raise ValueError('Multiple assignments to the same target field require reconciliation')
        target_row[target] = value
        provenance.setdefault(entity, {})[target] = origin

    for index, (name, value) in enumerate(row.items(), 1):
        location = {'record': 1, 'column': index, 'header': headers[index - 1]}
        field = {'field': name, 'value': value, 'source': location}
        decision = decisions.get(name)
        if name in DIRECT or name in HISTORY or not value.strip():
            if decision is not None:
                raise ValueError('Decisions apply only to populated non-direct business fields')
            field['classification'] = 'blank' if not value.strip() else (
                'direct' if name in DIRECT else 'source_history')
            if value.strip() and name in DIRECT:
                assign(ROOT, DIRECT[name], value, location)
        else:
            field['classification'] = 'mapping_required' if name in CANDIDATES else (
                'unsupported' if name in UNSUPPORTED else 'unknown')
            if decision is None:
                if name in CANDIDATES:
                    entity, targets = CANDIDATES[name]
                    question = ('Provide a reviewed source-to-Fusion mapping for ' + name
                                + ' using ' + entity + ': ' + ', '.join(sorted(targets))
                                + ', or explicitly exclude this source setting.')
                elif name in PROCUREMENT_EXCLUSIONS and row.get('CARD_TYPE_LOOKUP_CODE') == 'TRAVEL':
                    question = ('This exclusion is documented for procurement cards. Confirm standard '
                                'Travel behavior with source evidence before using not_applicable; '
                                'if customized or uncertain, keep it required. Do not invert it into '
                                'a Fusion personal-expense flag.')
                else:
                    question = ('No verified mapping for ' + name
                                + '. Keep required and block, or explicitly exclude it?'
                                + ' Exclusion does not preserve this EBS behavior in Fusion.')
                blockers.append({'field': name, 'question': question})
            else:
                if not isinstance(decision, dict):
                    raise ValueError('Each source decision must be an object')
                action = decision.get('action')
                expected = {'action', 'sourceValue', 'confirmedBy', 'reason', 'evidence'}
                if action == 'map':
                    expected.add('targets')
                if action == 'not_applicable':
                    expected.add('standardTravelBehaviorConfirmed')
                if action == 'dependency_satisfied':
                    expected.add('mappingSelections')
                if set(decision) != expected or decision.get('sourceValue') != value:
                    raise ValueError('Decision shape or exact source value does not match')
                checked_review(decision)
                if action == 'exclude':
                    excluded.append(name)
                elif action == 'not_applicable':
                    if (name not in PROCUREMENT_EXCLUSIONS or value not in {'Y', 'N'}
                            or row.get('CARD_TYPE_LOOKUP_CODE') != 'TRAVEL'
                            or decision['standardTravelBehaviorConfirmed'] is not True):
                        raise ValueError('Non-applicability requires a confirmed standard Travel exclusion')
                    not_applicable.append(name)
                elif action == 'keep_required':
                    blockers.append({'field': name, 'question': 'Required source setting remains unresolved'})
                elif action == 'dependency_satisfied':
                    if name != 'AUTO_ITEMIZE_ENABLED_FLAG' or value != 'Y':
                        raise ValueError('Dependency verification is limited to enabled automatic itemization')
                    if itemization_baseline is None or itemization_references is None:
                        blockers.append({'field': name, 'question': 'Supply fresh persisted mapping export and provenance'})
                    else:
                        from ebs_reference_lookup import verify_itemization
                        dependency_results.append(verify_itemization(
                            itemization_baseline, itemization_references, templates,
                            decision['mappingSelections'], environment))
                elif action == 'map' and name in CANDIDATES:
                    entity, allowed = CANDIDATES[name]
                    targets = decision['targets']
                    if not isinstance(targets, dict) or not targets or set(targets) - allowed:
                        raise ValueError('Mapping must use reviewed candidate target fields only')
                    for target, mapped in targets.items():
                        assign(entity, target, mapped, {'source': location, 'decision': name})
                else:
                    raise ValueError('Unverified mappings require a source-backed skill extension')
                field['decision'] = decision
        field['recognizedHeader'] = name in KNOWN
        fields.append(field)

    for number, item in enumerate(supplements):
        if not isinstance(item, dict) or set(item) != {
                'entity', 'field', 'value', 'confirmedBy', 'reason', 'evidence'}:
            raise ValueError('Invalid supplemental target value')
        checked_review(item)
        if item['entity'] == ROOT:
            raise ValueError('EBS program identity cannot be replaced with supplemental values')
        # Supplements fill missing target information, not bypass source decisions.
        assign(item['entity'], item['field'], item['value'], {'supplement': number})

    try:
        normalize_design(design)
    except ValueError as error:
        blockers.append({'field': 'target_contract', 'question': str(error)})
    questions = missing_inputs(row, decisions, design, context)
    report = {
        'status': 'BLOCKED' if blockers else 'READY_FOR_PACKAGE_PREFLIGHT',
        'failure_class': 'input_validation' if blockers else None,
        'environment': environment, 'sourceSha256': digest, 'sourceRecordCount': 1,
        'fields': fields, 'blockers': blockers, 'excludedFields': excluded,
        'notApplicableFields': not_applicable,
        'dependencyResults': dependency_results,
        'requiredInputs': questions, 'dependencyContext': context,
        'targetProvenance': provenance, 'review': review,
        'importReady': False, 'importAuthorized': False, 'targetReferencesVerified': False,
        'nextAction': ('Resolve listed questions; retain required unsupported settings as blockers.'
                       if blockers else 'Review design, verify target references and fresh baseline'
                       ' through the skill workflow, then run package dry-run and Data Loader checks.'),
    }
    return (None if blockers else design), report


def output_path(project, destination):
    project, destination = Path(project).absolute(), Path(destination).absolute()
    if any('..' in p.parts or any(q.is_symlink() for q in (p, *p.parents))
           for p in (project, destination)):
        raise ValueError('Project/output paths must not traverse or contain symlinks')
    repo = Path(__file__).resolve().parents[6]
    if project.parent != repo / 'project' or project.name.startswith('_'):
        raise ValueError('Select an initialized project in this repository')
    state_path = project / 'state/project-state.json'
    if any(p.is_symlink() for p in (state_path, *state_path.parents)):
        raise ValueError('Project state must not contain symlinks')
    state = json.loads(read_bytes(state_path))
    if not isinstance(state, dict) or state.get('status') not in {
            'initialized', 'in_progress', 'blocked', 'ready_for_review'}:
        raise ValueError('Initialized project state required')
    if project / 'artifacts' not in destination.parents or destination.exists():
        raise ValueError('Choose a new output directory within project artifacts')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--resolutions', type=Path)
    parser.add_argument('--itemization-baseline', type=Path)
    parser.add_argument('--itemization-references', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Assess only; write no files')
    parser.add_argument('--project', type=Path)
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    stage = 'input_validation'
    try:
        if bool(args.project) != bool(args.output_dir):
            raise ValueError('--project and --output-dir must be supplied together')
        destination = output_path(args.project, args.output_dir) if args.output_dir else None
        review = read_resolutions(args.resolutions) if args.resolutions else None
        if bool(args.itemization_baseline) != bool(args.itemization_references):
            raise ValueError('Provide both itemization baseline and references')
        references = read_resolutions(args.itemization_references) if args.itemization_references else None
        design, report = assess(args.csv, args.environment, review, args.itemization_baseline, references)
        if destination and not args.dry_run:
            stage = 'artifact_persistence'
            outputs = {destination / 'ebs-assessment.json': report}
            if design is not None:
                outputs[destination / 'design.json'] = design
            publish_files({p: (json.dumps(v, indent=2) + '\n').encode() for p, v in outputs.items()})
        print(json.dumps(report, indent=2))
        return 2 if design is None else 0
    except (ValueError, KeyError, TypeError, OSError, csv.Error, UnicodeError) as error:
        # Do not echo arbitrary CSV/JSON content or filesystem diagnostics.
        print(json.dumps({'status': 'BLOCKED', 'failure_class': stage,
                          'stage': 'ebs_intake',
                          'message': 'EBS intake failed; check source/review format and new project artifact paths.',
                          'errorType': type(error).__name__, 'importReady': False, 'importAuthorized': False,
                          'nextAction': 'Correct input or artifact paths using the EBS intake contract; rerun locally. No Fusion operation was attempted.'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
