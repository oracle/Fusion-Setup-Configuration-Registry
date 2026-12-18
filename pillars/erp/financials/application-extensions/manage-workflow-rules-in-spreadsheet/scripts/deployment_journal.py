"""Project-scoped durable checkpoints for SRC deployment and monitoring."""
import json
from pathlib import Path

from runtime_safety import ROOT, import_helper, reject_links, write_artifact

_usage = import_helper('token_usage_logger', ROOT / 'core/project-mgmt/scripts/token_usage_logger.py')
append_token_usage_log, utc_now = _usage.append_token_usage_log, _usage.utc_now


class Journal:
    """Exclusive fresh run directory; atomic, fsynced checkpoints; no replay."""
    def __init__(self, path):
        path = Path(path)
        resolved = reject_links(path)
        projects = (ROOT / "project").resolve()
        relative = resolved.relative_to(projects)
        if (len(relative.parts) != 4 or relative.parts[0] == "_template"
                or relative.parts[1:3] != ("state", "runs")
                or not resolved.parent.is_dir() or path.is_symlink()):
            raise ValueError("Use a fresh run directory under project/<id>/state/runs")
        resolved.mkdir(mode=0o700)  # Existing/partial runs must be reconciled, never replayed.
        self.path = resolved
        self.root = ROOT
        self.project_id = relative.parts[0]

    def save(self, state):
        state = {**state, "updated_at": utc_now(),
                 "token_usage": {"estimated_input_tokens": 0,
                                 "estimated_output_tokens": len(json.dumps(state)) // 4,
                                 "estimation_method": "chars/4 estimate of redacted checkpoint"}}
        write_artifact(self.path / 'checkpoint.json', json.dumps(state, indent=2), replace=True)
        append_token_usage_log(
            project_id=self.project_id,
            skill_id="erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet",
            task="Persist SRC checkpoint", trigger=state.get('stage', 'src-workflow'),
            activity_start_time=state["updated_at"],
            artifact_paths=[self.path / "checkpoint.json"],
            estimated_output_tokens=state["token_usage"]["estimated_output_tokens"],
            notes="Artifact-size estimate only; no model call or credential content counted.",
            root=self.root)
