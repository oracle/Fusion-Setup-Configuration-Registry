"""Use the assignment skill's public native-package and project-path contracts."""
from pathlib import Path
import sys

SIBLING = Path(__file__).resolve().parents[2] / 'manage-expense-report-audit-and-receipt-rule-assignments'
if any(p.is_symlink() for p in (SIBLING, *SIBLING.parents)):
    raise ValueError('The declared sibling skill must be a trusted regular repository path.')
for helper_name in ('fsm_snapshot.py', 'create_workbook.py'):
    helper = SIBLING / 'scripts' / helper_name
    if any(p.is_symlink() for p in (helper, *helper.parents)) or not helper.is_file():
        raise ValueError('Sibling helpers must be regular repository files without symlink ancestors.')
sys.path.insert(0, str(SIBLING / 'scripts'))
import fsm_snapshot
import create_workbook as assignment_workbook_generator
if (Path(fsm_snapshot.__file__).resolve() != SIBLING / 'scripts/fsm_snapshot.py'
        or Path(assignment_workbook_generator.__file__).resolve() != SIBLING / 'scripts/create_workbook.py'):
    raise ValueError('Unexpected module origin for the declared sibling contract.')
read_snapshot = fsm_snapshot.read_snapshot
artifact_paths = assignment_workbook_generator.artifact_paths
