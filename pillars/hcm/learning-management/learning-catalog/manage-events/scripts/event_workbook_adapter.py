"""Event preparation through Learning's private workbook adapter."""
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_workbook
import learning_processing


def buffered_zip(path):
    """Keep captured archive bytes independent of the source file's lifetime."""
    source = Path(path)
    return learning_processing.GuardedZip(learning_processing.read_source(source), source)


def core_writer():
    return learning_workbook


def write_sample_workbook(*args, **kwargs):
    return core_writer().write_sample_workbook(*args, **kwargs)
