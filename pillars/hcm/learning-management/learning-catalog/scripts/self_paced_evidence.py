"""SPL-only compact independent evidence; no Core session/approval persistence."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re

from catalog_access import fingerprint
from community_create_resolver import REPO
from self_paced_run_state import persist

FORMAT = 'spl.evidence.v1'
REF = '$spl_evidence_ref'
STORE = 'artifacts/pillars/hcm/learning-management/learning-catalog/evidence-store'
METADATA = frozenset({'describe', 'restAttributes', 'loaderAttributeDetails', 'registration_contract',
                      'attributes', 'serialized_sections'})
FORBIDDEN = frozenset({'access_token', 'refresh_token', 'client_secret', 'clientsecret', 'password',
                       'authorization', 'private_key', 'previewid', 'approval', 'captured_inputs', 'nativesources'})


def independent(value):
    """Reject session/credential containers; callers still own data minimization."""
    if isinstance(value, dict):
        if (any(not isinstance(k, str) or k.lower() in FORBIDDEN or k == REF for k in value)
                or value.get('sourceContentIsUntrusted') is True):
            raise ValueError('SPL-EVIDENCE: persist only independent sanitized evidence')
        for child in value.values():
            independent(child)
    elif isinstance(value, list):
        for child in value:
            independent(child)
    elif value is not None and type(value) not in (str, int, float, bool):
        raise ValueError('SPL-EVIDENCE: JSON-shaped evidence required')


class EvidenceStore:
    """Shared immutable metadata, with unchanged per-observation times/bindings.

    Hydration must precede all business validators. This is storage deduplication,
    not an evidence cache: no reader, timestamp, expiry or fingerprint is changed.
    """
    def __init__(self, project):
        self.project = Path(project).resolve(strict=True)
        self.project.relative_to(REPO / 'project')
        if self.project == REPO / 'project':
            raise ValueError('SPL-EVIDENCE: select one project')
        self.root = self.project / STORE

    def path(self, value):
        path = Path(value)
        if not path.is_absolute():
            path = self.project / path
        resolved = path.resolve()
        resolved.relative_to(self.project)
        if resolved == self.project or path.is_symlink():
            raise ValueError('SPL-EVIDENCE: regular project file required')
        return resolved

    def blob(self, value):
        digest = fingerprint(value)
        path = self.path(self.root / (digest + '.json'))
        if path.exists():
            if fingerprint(json.loads(path.read_text())) != digest:
                raise ValueError('SPL-EVIDENCE: existing metadata digest mismatch')
        else:
            persist(path, value, self.project)
        return {REF: path.relative_to(self.project).as_posix()}

    def save(self, path, evidence):
        independent(evidence)
        json.dumps(evidence, allow_nan=False)
        destination = self.path(path)
        def pack(value):
            if isinstance(value, dict):
                return {k: self.blob(v) if k in METADATA and isinstance(v, (dict, list))
                        and len(json.dumps(v)) >= 4096 else pack(v) for k, v in value.items()}
            if isinstance(value, list):
                return [pack(v) for v in value]
            return value
        if destination.exists():
            if self.load(destination) != evidence:
                raise ValueError('SPL-EVIDENCE: preserve original observation; select a new path')
            return destination
        document = {'format': FORMAT, 'content_sha256': fingerprint(evidence), 'payload': pack(evidence)}
        persist(destination, document, self.project)
        return destination

    def load(self, path):
        document = json.loads(self.path(path).read_text())
        if not isinstance(document, dict) or document.get('format') != FORMAT:
            return document  # historical full evidence remains untouched
        if set(document) != {'format', 'content_sha256', 'payload'}:
            raise ValueError('SPL-EVIDENCE: invalid compact evidence envelope')
        def hydrate(value):
            if isinstance(value, dict):
                if REF in value:
                    name = value[REF]
                    if (set(value) != {REF} or not isinstance(name, str)
                            or not re.fullmatch(re.escape(STORE) + r'/[0-9a-f]{64}\.json', name)):
                        raise ValueError('SPL-EVIDENCE: invalid metadata reference')
                    selected = self.path(name)
                    selected.relative_to(self.root.resolve())
                    data = json.loads(selected.read_text())
                    independent(data)  # blobs cannot recursively reference other files
                    if fingerprint(data) != selected.stem:
                        raise ValueError('SPL-EVIDENCE: modified metadata block')
                    return data
                return {k: hydrate(v) for k, v in value.items()}
            if isinstance(value, list):
                return [hydrate(v) for v in value]
            return value
        result = hydrate(document['payload'])
        if fingerprint(result) != document['content_sha256']:
            raise ValueError('SPL-EVIDENCE: observation fingerprint mismatch')
        return result


def source_check(expected, current):
    """Record digests/differences against the one retained phase snapshot."""
    before, after = expected.get('files', {}), current.get('files', {})
    return {'expected_sha256': fingerprint(expected), 'observed_sha256': fingerprint(current),
            'matches': expected == current,
            'changed_files': sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)),
            'head_changed': expected.get('head') != current.get('head'),
            'index_changed': expected.get('index_fingerprint') != current.get('index_fingerprint')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    store = EvidenceStore(args.project)
    value = store.load(args.input)
    store.save(args.output, value)
    print(json.dumps({'status': 'stored', 'content_sha256': fingerprint(value),
                      'path': str(store.path(args.output))}))


if __name__ == '__main__':
    main()
