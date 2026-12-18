"""Learning OS support for private artifacts and contained child processes."""
from pathlib import Path
import sys

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'schemas/skill-manifest.schema.json').is_file())
sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
from learning_platform_support import *
