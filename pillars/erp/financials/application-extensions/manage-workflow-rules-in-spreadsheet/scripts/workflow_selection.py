"""Local workflow discovery, package checks and copy-only template delivery."""
import re
import hashlib
import json
from pathlib import Path
import src_contract as contract
import task_security
import security_guidance
import workflow_directory

ROOT = Path(__file__).resolve().parents[6]
DIRECTORY = Path(__file__).resolve().parents[1] / 'references/workflow-directory.json'
DEFAULTS = DIRECTORY.with_name('workflow-profile-defaults.json')
CHOICES = [
    {'id': 'manual', 'label': 'Use a seeded template yourself'},
    {'id': 'sop', 'label': 'Provide a rule SOP for assisted preparation'},
]


def directory_entries():
    return workflow_directory.validate(contract.read_json(DIRECTORY))


def repository_path(path):
    path = Path(path).absolute()
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Repository reference must not use symlinks')
    if not path.resolve().is_relative_to(ROOT.resolve()) or not path.exists():
        raise ValueError('Required repository reference is missing or outside the repository')
    return path.resolve()


def exception_tables(path):
    """Read only declared tables; never execute free-form guidance."""
    sections = {'Profile settings': ('Setting', 'Value'), 'Reference paths': ('Category', 'Path'),
                'Native dataset serialization': ('Template version', 'Template SHA256', 'Routing', 'Imported key', 'Exported key'),
                'Native import interface': ('Template version', 'Template SHA256', 'Argument count', 'Interaction'),
                'Native import action restrictions': ('Template version', 'Template SHA256', 'Routing', 'Reason')}
    result = {name: [] for name in sections}
    section, header = None, False
    for line in path.read_text().splitlines():
        if line.startswith('## '):
            section, header = line[3:].strip(), False
        elif line.startswith('|'):
            if section not in sections:
                raise ValueError('Unsupported exception table section')
            cells = tuple(c.strip() for c in line.strip().strip('|').split('|'))
            if not header:
                if cells != sections[section]:
                    raise ValueError('Invalid exception table header')
                header = True
            elif all(re.fullmatch(r':?-+:?', c) for c in cells):
                continue
            elif len(cells) != len(sections[section]) or any(not c for c in cells):
                raise ValueError('Invalid exception table row')
            else:
                result[section].append(cells)
    return result


def load_profile(profile_path, task_code=None):
    """Resolve common defaults for one registered workflow directory."""
    folder = repository_path(profile_path)
    if not folder.is_dir():
        raise ValueError('Select a registered workflow directory, not a legacy JSON profile')
    entries = directory_entries()
    matches = [e for e in entries if (ROOT / e['profile']).resolve() == folder]
    if len(matches) != 1:
        raise ValueError('Workflow directory must have exactly one registration')
    entry = matches[0]
    p = contract.read_json(DEFAULTS)
    if p.get('schemaVersion') != 2 or p.get('contractProfile') != 'src-template-rules-v1':
        raise ValueError('Unsupported common workflow profile contract')
    p.update(workflowName=entry['workflowCode'], ownerTeam=entry['ownerTeam'], reviewers=entry['reviewers'])
    p['fsmTaskCode'] = entry['defaultOriginatingTaskCode']
    p['preparation'] = entry['preparation']
    p['basicTemplate'] = p['basicTemplate'].format(name=entry['name'])
    p['outputContract'] = str(repository_path(DEFAULTS.parent / p['outputContract']))
    p['referenceNavigation'] = {k: v.format(slug=folder.name) for k, v in p['referenceNavigation'].items()}
    exception = folder / 'workflow-exceptions.md'
    if exception.is_symlink():
        raise ValueError('Workflow exceptions must not use symlinks')
    p['nativeDatasetSerialization'] = []
    p['nativeImportInterfaces'] = []
    p['nativeImportActionRestrictions'] = []
    if exception.exists():
        repository_path(exception)
        tables = exception_tables(exception)
        seen = set()
        for key, value in tables['Profile settings']:
            if key not in {'seededTemplates', 'basicTemplate'} or key in seen:
                raise ValueError('Unknown or duplicate profile setting exception')
            seen.add(key)
            p[key] = value
        seen = set()
        for key, value in tables['Reference paths']:
            if key not in p['referenceNavigation'] or key in seen:
                raise ValueError('Unknown or duplicate reference path exception')
            seen.add(key)
            p['referenceNavigation'][key] = value
        seen = set()
        for version, digest, routing, imported, exported in tables['Native dataset serialization']:
            if (not re.fullmatch(r'[0-9a-f]{64}', digest) or (version, digest, routing) in seen
                    or any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', v) for v in (routing, imported, exported))):
                raise ValueError('Invalid or duplicate native serialization exception')
            seen.add((version, digest, routing))
            match = next((x for x in p['nativeDatasetSerialization'] if x['templateVersion'] == version and x['templateSha256'] == digest), None)
            if match is None:
                match = {'workflowName': p['workflowName'], 'templateVersion': version,
                         'templateSha256': digest, 'recipientKeysByRouting': {},
                         'evidence': str(exception.relative_to(ROOT))}
                p['nativeDatasetSerialization'].append(match)
            match['recipientKeysByRouting'][routing] = {'importedKey': imported, 'exportedKey': exported}
        seen = set()
        for version, digest, count, interaction in tables['Native import interface']:
            if (not re.fullmatch(r'[0-9a-f]{64}', digest) or (version, digest) in seen
                    or count not in {'0', '1'} or interaction not in {'message-box', 'file-dialog'}):
                raise ValueError('Invalid or duplicate native import interface')
            seen.add((version, digest))
            p['nativeImportInterfaces'].append({'workflowName': p['workflowName'],
                'templateVersion': version, 'templateSha256': digest, 'argumentCount': int(count),
                'interaction': interaction, 'evidence': str(exception.relative_to(ROOT))})
        seen = set()
        for version, digest, routing, reason in tables['Native import action restrictions']:
            if (not re.fullmatch(r'[0-9a-f]{64}', digest) or (version, digest, routing) in seen
                    or not re.fullmatch(r'[A-Za-z][A-Za-z0-9 -]*', routing)):
                raise ValueError('Invalid or duplicate native import action restriction')
            seen.add((version, digest, routing))
            p['nativeImportActionRestrictions'].append({'workflowName': p['workflowName'],
                'templateVersion': version, 'templateSha256': digest, 'routing': routing,
                'reason': reason, 'evidence': str(exception.relative_to(ROOT))})
    p['profileSources'] = {'defaults': contract.sha(DEFAULTS), 'registration': entry,
                           'exceptions': contract.sha(exception) if exception.exists() else None}
    validate_profile(folder, p)
    if task_code is not None:
        if not supported_task(p['workflowName'], task_code):
            raise ValueError('Unsupported originating FSM task for this workflow')
        p['fsmTaskCode'] = task_code
    p['securityRequirements'] = task_security.resolve(entry, p['fsmTaskCode'], ROOT)
    return p


def security_requirements(workflow_code, task_code=None):
    """Resolve access requirements without loading a template or making live calls."""
    entries = directory_entries()
    matches = [e for e in entries if e['workflowCode'] == workflow_code]
    if len(matches) != 1:
        raise ValueError('Security requirements require exactly one registered workflow')
    entry = matches[0]
    task_code = task_code or entry['defaultOriginatingTaskCode']
    return task_security.resolve(entry, task_code, ROOT)


def profile_sha(profile_path):
    return hashlib.sha256(json.dumps(load_profile(profile_path), sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def validate_profile(profile_path, profile):
    required = ('workflowName', 'fsmTaskCode', 'ownerTeam', 'productReferences',
                'outputContract', 'seededTemplates', 'basicTemplate')
    for field in required:
        if not isinstance(profile.get(field), str) or not profile[field].strip():
            raise ValueError('Missing required product profile field: ' + field)
    if not supported_task(profile['workflowName'], profile['fsmTaskCode']):
        raise ValueError('Product profile task is not registered for this workflow')
    basic = Path(profile['basicTemplate'])
    if basic.is_absolute() or '..' in basic.parts:
        raise ValueError('Basic template must be relative to the seeded template directory')
    if not isinstance(profile.get('reviewers'), list) or not profile['reviewers'] or any(
            not isinstance(value, str) or not value.strip() for value in profile['reviewers']):
        raise ValueError('Product profile requires reviewer ownership, not review approval')
    if not isinstance(profile.get('runtimeRequirements'), list) or any(
            not isinstance(value, str) or not value.strip() for value in profile['runtimeRequirements']):
        raise ValueError('Product profile requires a prerequisite guidance list')
    refs = repository_path(Path(profile_path) / profile['productReferences'])
    if not refs.is_dir():
        raise ValueError('Product reference root must be a directory')
    if refs != Path(profile_path).resolve():
        raise ValueError('Product reference root must be the selected workflow directory')
    navigation = profile.get('referenceNavigation')
    if not isinstance(navigation, dict):
        raise ValueError('Missing required product reference navigation')
    for key in ('policySemantics', 'objects', 'attributes', 'associations', 'dependentObjects',
                'flexfields', 'templateContract', 'enablement', 'acceptanceCases', 'provenance'):
        relative = navigation.get(key)
        if not isinstance(relative, str) or not relative or Path(relative).is_absolute() or '..' in Path(relative).parts:
            raise ValueError('Missing or unsafe product reference category: ' + key)
        target = repository_path(refs / relative)
        if not target.is_relative_to(refs):
            raise ValueError('Product navigation must stay inside its reference root')
    repository_path(profile['outputContract'])
    template_directory(profile_path, profile)
    return refs


def template_directory(profile_path, profile):
    refs = repository_path(Path(profile_path) / profile['productReferences'])
    relative = Path(profile.get('seededTemplates', ''))
    if not profile.get('seededTemplates') or relative.is_absolute() or '..' in relative.parts:
        raise ValueError('Product must declare a safe seededTemplates directory')
    directory = repository_path(refs / relative)
    if not directory.is_dir():
        raise ValueError('Bundled template directory is missing')
    return directory


def templates(profile_path):
    from src_engine.capabilities import native_import_interface
    profile = load_profile(profile_path)
    directory = template_directory(profile_path, profile)
    result = []
    for path in sorted(directory.rglob('*.xlsm')):
        if path.name.startswith('~$'):
            continue
        repository_path(path)
        metadata = contract.metadata(path)
        if metadata['workflowName'] == profile['workflowName']:
            result.append({'name': str(path.relative_to(directory)), 'path': str(path),
                           'workflowCode': profile['workflowName'], 'sha256': contract.sha(path),
                           'nativeImportInterface': native_import_interface(metadata, profile),
                           'basic': str(path.relative_to(directory)) == profile.get('basicTemplate')})
    if not result:
        raise ValueError('No bundled template matches the selected workflow')
    return result


def basic_template(profile_path):
    matches = [item for item in templates(profile_path) if item['basic']]
    if len(matches) != 1:
        raise ValueError('Selected workflow requires one declared seeded Basic Template')
    return Path(matches[0]['path'])


def supported_task(workflow_code, task_code):
    """Task reuse is explicitly onboarded per workflow, never inferred by name."""
    for entry in directory_entries():
        if entry['workflowCode'] == workflow_code and task_code in entry['allowedOriginatingTaskCodes']:
            return True
    return False


def originating_task_manifest(task_code):
    """Find the registered product caller without selecting one of its workflows."""
    if task_code == task_security.OWNER_TASK:
        return None
    entries = {entry['securityTask']: entry for entry in directory_entries()
               if task_code in entry['allowedOriginatingTaskCodes']}
    if not entries:
        return None
    if len(entries) != 1:
        raise ValueError('The registered SRC caller has ambiguous task skill references')
    entry, = entries.values()
    security = task_security.resolve(entry, task_code, ROOT)
    if security['taskCode'] != task_code:
        raise ValueError('The registered SRC caller differs from the product task identity')
    return Path(security['source']).parent.parent / 'SKILL.md'


def select(request, workflow_code=None, task_code=None):
    """Use explicit context or exact registered phrases; never default to the only entry."""
    entries = directory_entries()
    matches = []
    for entry in entries:
        if workflow_code:
            matched = entry['workflowCode'] == workflow_code
        else:
            matched = any(re.search(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', request, re.I)
                          for alias in entry['aliases'])
        if matched and (task_code is None or supported_task(entry['workflowCode'], task_code)):
            matches.append(entry)
    if len(matches) != 1:
        return {'status': 'needs_workflow_selection', 'reason': 'Workflow is unsupported or ambiguous',
                'matches': [entry['name'] for entry in matches],
                'availableWorkflows': [{'name': e['name'], 'workflowCode': e['workflowCode']} for e in entries]}
    entry = matches[0]
    profile = load_profile(ROOT / entry['profile'], task_code)
    validate_profile(ROOT / entry['profile'], profile)
    return {'status': 'selected', 'workflowCode': entry['workflowCode'], 'name': entry['name'],
            'fsmTaskCode': task_code if task_code is not None else profile['fsmTaskCode'],
            'profilePath': str(ROOT / entry['profile']),
            'profileSha256': profile_sha(ROOT / entry['profile']),
            'options': CHOICES,
            'capabilityAssessment': {'status': 'requires_authored_document',
                                     'command': 'assess-capabilities',
                                     'scope': 'Preparation options are not policy-specific execution eligibility'},
            'preparation': profile['preparation'],
            'securityRequirements': profile['securityRequirements'],
            'securityGuidance': security_guidance.requirements(profile['securityRequirements']),
            'templates': templates(ROOT / entry['profile']),
            'taskRequirements': {'source': str(DIRECTORY.with_name('task-requirements.md')),
                                 'content': repository_path(DIRECTORY.with_name('task-requirements.md')).read_text(),
                                 'assessmentStatus': 'not_assessed'}}


def copy_values(profile_path, name, task_code=None):
    matches = [item for item in templates(profile_path) if item['name'] == name]
    if len(matches) != 1:
        raise ValueError('Choose one template name from the selected workflow list')
    item = matches[0]
    source = Path(item['path'])
    content = source.read_bytes()
    if hashlib.sha256(content).hexdigest() != item['sha256'] or contract.sha(source) != item['sha256']:
        raise ValueError('Seeded source changed during copy preparation')
    profile = load_profile(profile_path, task_code)
    return {source.name: content, 'template-copy.json': {
        'status': 'working_copy', 'workflowCode': profile['workflowName'],
        'fsmTaskCode': profile['fsmTaskCode'], 'sourcePath': str(source),
        'sourceSha256': item['sha256'], 'workingFile': source.name,
        'nextAction': 'Fill or import the complete desired rules in this copy, generate the native ZIP, then supply that ZIP for upload and ESS'}}
