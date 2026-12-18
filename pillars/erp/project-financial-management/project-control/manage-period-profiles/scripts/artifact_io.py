"""Bindings to the owning Planning native-package producer; no Core implementation copy."""
from pathlib import Path
import importlib.util

_path = Path(__file__).resolve().parents[2]/'scripts/planning_package_evidence.py'
if _path.resolve() != _path:
    raise ValueError('PLANNING_PRODUCER_PATH_MUST_BE_TRUSTED')
_spec = importlib.util.spec_from_file_location('planning_package_evidence', _path)
_producer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_producer)
PlanningEvidence = _producer.PlanningEvidence
read_private_bytes = _producer.read_private_bytes
read_private_text = _producer.read_private_text
write_private_bytes = _producer.write_private_bytes
# Compatibility for existing adversarial tests of the producer's OS boundary.
os = _producer.os
