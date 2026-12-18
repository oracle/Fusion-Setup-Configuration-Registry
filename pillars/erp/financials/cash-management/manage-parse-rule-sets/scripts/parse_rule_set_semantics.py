"""Compatibility entrypoint for the task's authoritative adapter semantics."""
import importlib.util
from pathlib import Path
import sys

_path = Path(__file__).with_name('fsm_task_adapter.py')
_spec = importlib.util.spec_from_file_location('_prs_compatibility_adapter', _path)
if _spec is None or _spec.loader is None:
    raise RuntimeError('Cannot load the task adapter')
_adapter = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _adapter
_spec.loader.exec_module(_adapter)

PARENT = _adapter._PRS_PARENT
CHILD = _adapter._PRS_CHILD
JOIN = _adapter._PRS_JOIN
validate_design = _adapter._prs_validate_design
install = _adapter._prs_install


if __name__ == '__main__':
    install(_adapter)
    raise SystemExit(_adapter.main())
