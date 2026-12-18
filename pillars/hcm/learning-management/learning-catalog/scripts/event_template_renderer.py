"""Events business-template renderer; no workbook/cache orchestration imports."""
from pathlib import Path

def write_spec(spec, path, *, render=False):
    """Learning-owned renderer for a current owner-qualified business spec."""
    import json
    import os
    import subprocess
    import sys
    import tempfile
    from community_create_handoff import REPO
    runtime = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    node = Path(os.environ.get('DATA_LOADER_ARTIFACT_NODE', runtime / 'bin' / ('node.exe' if os.name == 'nt' else 'node')))
    env = os.environ.copy()
    env['LEARNING_SPREADSHEET_PYTHON'] = sys.executable
    env['NODE_PATH'] = os.environ.get('DATA_LOADER_ARTIFACT_NODE_MODULES', str(runtime / 'node_modules'))
    with tempfile.NamedTemporaryFile('w', suffix='.json', encoding='utf-8', delete=False) as handle:
        json.dump(spec, handle)
        source = Path(handle.name)
    try:
        subprocess.run([str(node), str(REPO / 'pillars/hcm/learning-management/learning-catalog/scripts/artifact_intake_template.cjs'),
                        str(source), str(Path(path).resolve()), *(['--render'] if render else [])],
                       env=env, check=True)
    finally:
        source.unlink(missing_ok=True)
