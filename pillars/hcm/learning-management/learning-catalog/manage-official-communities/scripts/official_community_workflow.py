"""Compatibility entry point for the shared community parent workflow."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import community_parent_workflow as _shared
if __name__ == '__main__':
    raise SystemExit(_shared.main())
sys.modules[__name__] = _shared
