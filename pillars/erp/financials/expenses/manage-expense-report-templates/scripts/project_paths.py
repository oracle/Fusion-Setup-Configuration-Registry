"""Validate Expense Report Templates I/O against the selected project."""
import argparse
import base64
import json
from pathlib import Path
import sys

TASK_SCRIPTS = Path(__file__).resolve().parent
EXPENSES_SCRIPTS = TASK_SCRIPTS.parents[1] / "scripts"
sys.path.insert(0, str(EXPENSES_SCRIPTS))
sys.path.insert(0, str(TASK_SCRIPTS))
from artifact_publication import MAX_STDIN, publish_files
from ebs_artifacts import validate_artifact_path


class ProjectPaths:
    def __init__(self, project):
        self.root = Path(project).absolute()
        self.artifacts = validate_artifact_path(
            self.root / "artifacts", self.root, new=False
        )
        self.exports = self.root / "exports"

    def input(self, value, *, export_only=False):
        source = Path(value).absolute()
        roots = (self.exports,) if export_only else (self.artifacts, self.exports)
        if (".." in source.parts or not any(root in source.parents for root in roots)
                or any(part.is_symlink() for part in (source, *source.parents))
                or not source.is_file()):
            raise ValueError("Input must be a regular, unlinked file in the selected project.")
        return source

    def output(self, value):
        return validate_artifact_path(value, self.root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "publish"))
    parser.add_argument("--project-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        paths = ProjectPaths(args.project_root)
        data = sys.stdin.buffer.read(MAX_STDIN + 1)
        if len(data) > MAX_STDIN:
            raise ValueError("Workbook request exceeds the supported size.")
        request = json.loads(data)
        if args.mode == "check":
            for source in request["inputs"]:
                paths.input(source)
            for dest in request["outputs"]:
                paths.output(dest)
        else:
            files = {}
            for entry in request["files"]:
                dest = paths.output(entry["path"])
                if dest in files:
                    raise ValueError("Artifact destinations must be distinct.")
                files[dest] = base64.b64decode(entry["data"], validate=True)
            publish_files(files)
        return 0
    except (OSError, ValueError, TypeError, KeyError):
        print("Use files in the selected project and new output paths under its artifacts directory.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
