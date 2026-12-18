"""manage-categories parent workflow; no upload or mutation command."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from community_parent_workflow import main
if __name__ == '__main__':
    raise SystemExit(main(task='manage-categories'))
