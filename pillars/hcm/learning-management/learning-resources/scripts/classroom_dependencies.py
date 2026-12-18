"""Plan the conditional Location task through FSCR's canonical generator."""
import copy
import importlib.util
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
sys.path.insert(0, str(ROOT / 'core/project-mgmt/project-workspace-initializer/scripts'))
import initialize_project_workspace as initializer
import create_project_runbook as generator

_spec = importlib.util.spec_from_file_location('learning_canonical_task_context', ROOT / 'core/runbook/scripts/task_context.py')
canonical_context = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(canonical_context)

CURRENT = Path('artifacts/shared/runbook/current')
LOCATION = 'PER_MANAGE_LOCATIONS'
CLASSROOM = 'CUSTOM_MANAGE_CLASSROOMS'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def create_local_plan(project, candidate, *, dry_run=False, refresh_artifacts=False):
    """Use core's canonical effective-catalog resolver without module-name collisions.

    Only local Learning project artifacts are written. The server Run Book and
    core generators/modules are never modified or monkey-patched.
    """
    mapping = read(Path(candidate))
    generator.validate_offering_contexts(mapping)
    tasks = generator.mapping_tasks(mapping)
    plan = canonical_context.build_setup_task_plan(ROOT, {'plan': {
        'offering': tasks[0]['offering'], 'functional_area': tasks[0]['functional_area'],
        'tasks': [{'name': t['name'], 'sequence': t['sequence'], 'offering': t['offering'],
                   'functional_area': t['functional_area']} for t in tasks]},
        'taskNotesHtml': ['<p>Learning resource dependency.</p>' for _ in tasks]})
    by_sequence = {t['sequence']: t for t in tasks}
    for task in plan['tasks']:
        task.update({k: by_sequence[task['sequence']][k] for k in ('offering', 'functional_area')})
    context = canonical_context.build_task_context_from_setup_task_plan(plan)
    resolved = [t for t in context['tasks'] if t.get('task_code')]
    offerings = list(dict.fromkeys(t['offering'] for t in resolved))
    areas = list(dict.fromkeys(t['functional_area'] for t in resolved))
    offering = offerings[0] if len(offerings) == 1 else generator.MULTI_CONTEXT_OFFERING
    functional_area = areas[0] if len(areas) == 1 else generator.MULTI_CONTEXT_FUNCTIONAL_AREA
    plan['offering'], plan['functional_area'] = offering, functional_area
    original_by_name = {t['task_name']: t for t in mapping['tasks']}
    runbook_tasks = []
    for task in resolved:
        dependencies = original_by_name[task['task_name']].get('Depends On', [])
        if not isinstance(dependencies, list) or any(not isinstance(code, str) or not code for code in dependencies):
            raise ValueError('Learning task dependencies must be a list of task codes')
        runbook_tasks.append({'task_id': task.get('task_code'), 'name': task['task_name'],
            'sequence': task['sequence'], 'skill_path': task.get('skill_path'),
            **({'pillar': by_sequence[task['sequence']]['pillar']} if by_sequence[task['sequence']].get('pillar') else {}),
            'offering': task['offering'], 'functional_area': task['functional_area'],
            'business_objects': task.get('business_objects', []),
            'depends_on': list(dict.fromkeys(dependencies)), 'execution_mode': 'assisted',
            'taskType': 'ORA_CHK_DATA_LOADER' if task.get('skill_path') else None, 'load_method': 'manual'})
    runbook = {'project_id': read(Path(project) / 'state/project-state.json')['project_name'],
        'tasks': runbook_tasks, 'sequence_status': 'draft',
        'offering': offering, 'functional_area': functional_area,
        'project_metadata': {'contexts': [{'offering': o, 'functional_area': a} for o, a in dict.fromkeys((t['offering'], t['functional_area']) for t in resolved)]},
        'created_at': datetime.now(timezone.utc).isoformat(), 'planning_notes': []}
    result = {'setup_task_plan': plan, 'task_context': context, 'runbook_plan': runbook}
    if not dry_run:
        for key, name in [('setup_task_plan', 'setup-task-plan.json'), ('task_context', 'task-context.json'), ('runbook_plan', 'runbook-plan.json')]:
            (Path(project) / CURRENT / name).write_text(json.dumps(result[key], indent=2) + '\n', encoding='utf-8')
    return result


def ensure_location_task(project, *, dry_run=False):
    """Idempotent local planning; never updates the server Run Book or its binding."""
    project = Path(project).resolve()
    mapping_path = project / CURRENT / 'identified-task-mapping.json'
    original = read(mapping_path)
    mapping = copy.deepcopy(original)
    tasks = mapping['tasks']
    def code(row):
        return row.get('Matched Task Code') or row.get('ID')
    rooms = [t for t in tasks if code(t) == CLASSROOM or t.get('task_name') == 'Manage Classrooms']
    locations = [t for t in tasks if code(t) == LOCATION or t.get('task_name') == 'Manage Locations']
    if len(rooms) != 1 or len(locations) > 1:
        raise ValueError('Require one Classroom task and at most one Location task')
    classroom = rooms[0]
    if not locations:
        locations = [{'ID': LOCATION, 'task_name': 'Manage Locations', 'Offering': 'Global Human Resources',
                      'Pillar': 'HCM', 'Functional Area': 'Locations', 'Source Task Name': 'Manage Locations',
                      'Source': 'User-selected new reusable classroom Location', 'Phase': 'Setup', 'Data Paths': []}]
        tasks.insert(tasks.index(classroom), locations[0])
    location = locations[0]
    if tasks.index(location) > tasks.index(classroom):
        tasks.remove(location)
        tasks.insert(tasks.index(classroom), location)
    classroom['Depends On'] = list(dict.fromkeys(classroom.get('Depends On', []) + [LOCATION]))
    if any('Resolver Sequence' in t for t in tasks):
        for i, task in enumerate(tasks, 1):
            task['Resolver Sequence'] = i
    with tempfile.TemporaryDirectory() as directory:
        candidate = Path(directory) / 'mapping.json'
        candidate.write_text(json.dumps(mapping), encoding='utf-8')
        mapping = initializer.validate_identified_task_mapping(str(candidate), ROOT)
        candidate.write_text(json.dumps(mapping), encoding='utf-8')
        preview = create_local_plan(project, candidate, dry_run=True)
    context = preview['task_context']
    selected = {t['task_code']: t for t in context['tasks'] if t.get('task_code') in (LOCATION, CLASSROOM)}
    if set(selected) != {LOCATION, CLASSROOM} or selected[LOCATION]['sequence'] >= selected[CLASSROOM]['sequence']:
        raise ValueError('Canonical planner did not resolve Location before Classroom: ' + repr(
            [(t.get('task_code'), t.get('sequence'), t.get('match_status'), t.get('match_reason')) for t in context['tasks']]))
    context_path = project / CURRENT / 'task-context.json'
    current = read(context_path) if context_path.exists() else None
    changed = mapping != original or current != context
    if changed and not dry_run:
        paths = [mapping_path] + [project / CURRENT / n for n in
                                 ('task-context.json', 'setup-task-plan.json', 'runbook-plan.json')]
        before = {path: path.read_bytes() if path.exists() else None for path in paths}
        state_path = project / 'state/project-state.json'
        state = state_path.read_bytes()
        try:
            mapping_path.write_text(json.dumps(mapping, indent=2) + '\n', encoding='utf-8')
            create_local_plan(project, mapping_path, refresh_artifacts=True)
            if state_path.read_bytes() != state:
                raise ValueError('Canonical regeneration unexpectedly changed the Run Book binding')
        except Exception:
            for path, data in before.items():
                if data is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(data)
            state_path.write_bytes(state)
            raise
    return {'changed': changed, 'dryRun': dry_run, 'taskContextPath': str(context_path),
            'locationSequence': selected[LOCATION]['sequence'],
            'classroomSequence': selected[CLASSROOM]['sequence']}
