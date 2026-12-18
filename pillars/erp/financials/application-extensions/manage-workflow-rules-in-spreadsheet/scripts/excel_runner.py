"""Local artifact checks and JSON projection shared with historical Excel evidence."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import src_contract as contract
from runtime_safety import load_helper, reject_links

HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parents[5]


def export_path(path, project_root):
    """Bind native outputs to an initialized project's exports, without writes."""
    if project_root is None or '..' in Path(project_root).parts or '..' in Path(path).parts:
        raise ValueError('An explicit initialized project and paths without traversal are required')
    project = Path(project_root).absolute()
    paths = load_helper('src_artifact_paths',
        REPOSITORY_ROOT / 'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py')
    paths.validate_artifact_path(project / 'artifacts' / '.src-native-preflight', project)
    output = Path(path).absolute()
    if project / 'exports' not in output.parents:
        raise ValueError('Native workbook, scratch and ZIP paths must be inside the selected project exports directory')
    reject_links(output)
    return output


def validate_project_paths(p):
    for key in ('runDirectory', 'workingWorkbook', 'scratchDirectory', 'combinedZip', 'temporaryZip', 'fallbackZip'):
        if key in p:
            export_path(p[key], p.get('projectRoot'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def macro_input(text, template):
    document = contract.parse_json(text)
    if not any('responseType' in rule.get('action', {}) for group in document.get('stageBlock', [])
               for stage in group.get('stages', []) for block in stage.get('ruleBlock', [])
               for rule in block.get('approvalRules', [])):
        return text, []
    from src_engine.fyi import import_payload
    return import_payload(text, contract.metadata(template))


def regular(path):
    p = Path(path).absolute()
    if any(x.is_symlink() for x in [p, *p.parents]) or not p.is_file():
        raise ValueError('Require a regular input file without symlink ancestors')
    return p
