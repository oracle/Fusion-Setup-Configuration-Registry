"""Project-bound local candidate preparation. Never authenticates or imports."""
import argparse
import json
import os
from pathlib import Path
import stat

from assignment_bridge import artifact_paths
from definition_package import prepare_candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    for name in ('model', 'template', 'baseline', 'references', 'raw-ui', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('environment', 'request-id', 'request-started-at'):
        parser.add_argument('--'+name, required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    report = args.output.with_suffix('.report.json')
    paths = {}
    for name in ('model', 'template', 'baseline', 'references', 'raw_ui'):
        paths[name], output = artifact_paths(args.project_root, getattr(args, name), args.output)
        artifact_paths(args.project_root, paths[name], report)
    # O_NONBLOCK prevents a replaced FIFO from waiting for a writer; O_NOFOLLOW
    # prevents a final symlink. Project ancestors have been checked by the
    # established sibling path contract. No remote side effects exist here.
    def read(path):
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= 20_000_000:
                raise ValueError('Inputs must be regular nonempty files, at most 20 MB.')
            content = stream.read(20_000_001)
            if len(content) > 20_000_000:
                raise ValueError('Input grew beyond the 20 MB limit.')
            return content
    raw, manifest = prepare_candidate(json.loads(read(paths['model'])), paths['template'], paths['baseline'],
        json.loads(read(paths['references'])), read(paths['raw_ui']), environment=args.environment,
        request_id=args.request_id, request_started_at=args.request_started_at)
    if not args.dry_run:
        output.parent.mkdir(parents=True, exist_ok=True)
        # Recheck the output against project path policy immediately before
        # exclusive writes; do not overwrite an earlier candidate or report.
        artifact_paths(args.project_root, paths['model'], output)
        artifact_paths(args.project_root, paths['model'], report)
        with output.open('xb') as stream:
            stream.write(raw)
        with report.open('x') as stream:
            json.dump(manifest, stream, indent=2)
    print(json.dumps({'dry_run': args.dry_run, **manifest}, indent=2))


if __name__ == '__main__':
    main()
