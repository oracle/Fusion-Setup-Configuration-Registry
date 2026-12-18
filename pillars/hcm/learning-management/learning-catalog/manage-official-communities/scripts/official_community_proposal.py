"""Compatibility entry point for the shared community parent proposal."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import community_parent_proposal as _shared
sys.modules[__name__] = _shared
