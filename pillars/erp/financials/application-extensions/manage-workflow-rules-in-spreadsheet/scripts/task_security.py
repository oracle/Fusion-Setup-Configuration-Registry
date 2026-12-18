"""Resolve product-task security metadata; never infer privileges from task names."""
import hashlib
import json
from pathlib import Path
import re


OWNER_TASK = 'ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET'


class TaskSecurityError(ValueError):
    failure_class = 'catalog_or_metadata_mismatch'


def resolve(entry, task_code, root):
    """Load one registered task's security contract and bind it to the caller."""
    root = Path(root).resolve()
    task_codes = entry.get('allowedOriginatingTaskCodes', [])
    if (not isinstance(task_codes, list)
            or any(not isinstance(c, str) or not re.fullmatch(r'[A-Z][A-Z0-9_]+', c)
                   for c in task_codes)):
        raise TaskSecurityError('Security requirements require explicit registered FSM task codes')
    if task_code not in task_codes:
        raise TaskSecurityError('Security requirements require a registered originating FSM task')
    relative = Path(entry.get('securityTask', ''))
    if (not entry.get('securityTask') or relative.is_absolute() or '..' in relative.parts
            or relative.name != 'security-requirements.json'):
        raise TaskSecurityError('Workflow requires a safe product-task security reference')
    path = root / relative
    if (any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file()
            or not path.resolve().is_relative_to(root)):
        raise TaskSecurityError('Product-task security reference is missing or unsafe')
    raw = path.read_bytes()
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get('schemaVersion') != 1
            or data.get('taskCode') not in task_codes
            or not isinstance(data.get('taskName'), str) or not data['taskName'].strip()):
        raise TaskSecurityError('Product-task security identity differs from the workflow registration')
    manifest = path.parent.parent / 'SKILL.md'
    if manifest.is_symlink() or not manifest.is_file():
        raise TaskSecurityError('Security reference must belong to an existing task skill')
    manifest_bytes = manifest.read_bytes()
    frontmatter = manifest_bytes.decode().split('---', 2)
    if (len(frontmatter) != 3 or not re.search(
            r'^task_code: "' + re.escape(data['taskCode']) + r'"$', frontmatter[1], re.M)):
        raise TaskSecurityError('Security reference task code differs from its owning skill')
    role = data.get('seededRole')
    privileges = data.get('configurationPrivileges')
    if not isinstance(role, dict) or not isinstance(privileges, list) or not privileges:
        raise TaskSecurityError('Product task must declare its seeded role and configuration privileges')
    codes = []
    for item in [role, *privileges]:
        if (not isinstance(item, dict) or not isinstance(item.get('code'), str)
                or not re.fullmatch(r'[A-Z][A-Z0-9_]+', item['code'])
                or not isinstance(item.get('name'), str) or not item['name'].strip()):
            raise TaskSecurityError('Product-task roles and privileges require exact names and codes')
        codes.append(item['code'])
    if len(set(codes)) != len(codes):
        raise TaskSecurityError('Product-task security contains duplicate roles or privileges')
    result = {'workflowCode': entry['workflowCode'], 'fsmTaskCode': task_code,
              'source': str(relative), 'sourceSha256': hashlib.sha256(raw).hexdigest(),
              'taskManifestSha256': hashlib.sha256(manifest_bytes).hexdigest(),
              'taskCode': data['taskCode'], 'taskName': data['taskName'],
              'seededRole': role, 'configurationPrivileges': privileges}
    result['sha256'] = hashlib.sha256(json.dumps(
        result, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return result
