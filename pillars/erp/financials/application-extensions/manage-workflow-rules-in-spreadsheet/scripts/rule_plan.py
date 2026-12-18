"""SRC-only readiness plan using the existing public Run Book resolver."""
import argparse
import hashlib
import json
from pathlib import Path

from runtime_safety import import_helper, load_helper, reject_links

ROOT = Path(__file__).resolve().parents[6]
TASK = Path(__file__).resolve().parents[1]
NAME = 'Manage Workflow Rules in Spreadsheet'
GUIDE = 'references/task-rule-execution.md'


def build():
    scripts = ROOT / 'core/runbook/scripts'
    import_helper('task_context', scripts / 'task_context.py')
    service = load_helper('src_rule_resolver', scripts / 'task_rule_execution.py')
    resolved = service.resolve_task_rules(repository_root=ROOT, skill_path=str(TASK), task_name=NAME)
    resources = reject_links(TASK / 'ora-resource')
    registry_path = reject_links(resources / 'ora_rule_registry.json')
    raw = registry_path.read_bytes()
    registry = json.loads(raw)
    tasks = [t for t in registry['tasks'] if t['task_code'] == resolved['taskCode']]
    if len(tasks) != 1:
        raise ValueError('SRC task registry identity is ambiguous')
    task = tasks[0]
    hashes = {'ora-resource/ora_rule_registry.json': hashlib.sha256(raw).hexdigest()}
    rows = {}
    for name in {n['source']['file'] for n in task['nodes']}:
        path = reject_links(resources / name)
        if path.parent != resources or path.suffix != '.md':
            raise ValueError('SRC rule source must stay in ora-resource')
        raw = path.read_bytes()
        hashes['ora-resource/' + name] = hashlib.sha256(raw).hexdigest()
        in_nodes = False
        for line in raw.decode('utf-8').splitlines():
            if line.startswith('#'):
                in_nodes = line.strip() == '## Task Nodes'
            if not in_nodes or not line.startswith('|'):
                continue
            cells = [s.strip() for s in line.strip().strip('|').split('|')]
            if len(cells) != 8 or cells[0] == 'Rule ID' or set(cells[0]) <= {'-', ':'}:
                continue
            if cells[0] in rows:
                raise ValueError('Duplicate SRC task-node row')
            rows[cells[0]] = (name, cells)
    if set(rows) != {n['id'] for n in task['nodes']}:
        raise ValueError('SRC registry and Markdown nodes differ')
    for node in task['nodes']:
        name, cells = rows[node['id']]
        transitions = {} if cells[4].lower() == 'none' else dict(
            tuple(s.strip() for s in entry.split('->')) for entry in cells[4].split(';'))
        prerequisites = [] if cells[5].lower() == 'none' else [s.strip() for s in cells[5].split(',')]
        if (name != node['source']['file'] or cells[:4] !=
                [node['id'], node['node_type'], str(node['sequence']), node['action_type']]
                or transitions != node['transitions'] or prerequisites != node['prerequisites']
                or cells[6:] != [node['on_failure'], node['applies_when']]):
            raise ValueError('SRC rule registry is stale against current Markdown')
    if any(hashlib.sha256((TASK / p).read_bytes()).hexdigest() != h for p, h in hashes.items()):
        raise ValueError('SRC rule source changed while planning')
    return {'status': 'planned', 'validation': {'status': 'ready'}, 'task': task,
            'sourceHashes': hashes, 'execution_guide': GUIDE, 'externalOperations': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        print(json.dumps(build(), indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError):
        print(json.dumps({'status': 'blocked', 'failure_class': 'input_validation',
                          'message': 'SRC rule plan could not be verified; reconcile source tables and registry'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
