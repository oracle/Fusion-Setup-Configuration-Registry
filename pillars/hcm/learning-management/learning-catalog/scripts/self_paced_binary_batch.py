"""Prepare a private multi-item SPL DAT for one Core Data Loader live session.

The output DAT contains inline bytes or a verified tracker reference and stays private.
Core's interactive session snapshots it in memory before its own approval.
"""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path

import self_paced_binary_contract as binary
import self_paced_content_contract as content
import self_paced_state as state
from community_create_resolver import REPO


def _encoded(rows, column_order=None, *, preserve_headers=False):
    out = io.StringIO(newline='')
    writer = csv.writer(out, delimiter='|', lineterminator='\n')
    for section in (column_order if column_order is not None else (state.ROOT, 'content', 'contentBinaries')):
        selected = [row for name, row in rows if name == section]
        used = set(k for row in selected for k in row)
        if column_order is not None:
            template = column_order[section]
            if not used <= set(template):
                raise ValueError('SPL-BATCH: prepared fields absent from live template')
            columns = [name for name in template if name in used] if selected and not preserve_headers else list(template)
        else:
            columns = list(dict.fromkeys(k for row in selected for k in row))
        writer.writerow(('METADATA', section, *columns))
        for row in selected:
            writer.writerow(('MERGE', section, *(row.get(key, '') for key in columns)))
    return out.getvalue().encode('utf-8')


def build(members):
    """Validate every row before writing any source; return bytes only locally."""
    if not isinstance(members, list) or not members:
        raise ValueError('SPL-BATCH: one or more request/evidence members required')
    if len(members) > 1 and any(state.create_linkage.generated(m['request']) for m in members):
        from self_paced_batch import build as combined
        return combined(members)
    rows, identities, classes, binding, registration_contract = [], set(), set(), None, None
    for member in members:
        if not isinstance(member, dict) or set(member) != {'request', 'foundations'}:
            raise ValueError('SPL-BATCH: exact member request and foundation evidence required')
        request, facts = member['request'], member['foundations']
        if not content.binary_applies(request):
            raise ValueError('SPL-BATCH: every member must be an uploaded-file create')
        current = (request['environment'], request['host'], request['runbook_ref'], request['principal'])
        if binding is not None and current != binding:
            raise ValueError('SPL-BATCH: one target, Run Book and principal required')
        binding = current
        parent = state.create_linkage.parent_row(request, state.proposed(request))
        selected = content.assess(request, facts.get('child_eligibility'))
        snapshot = state.assess(request, facts.get('self_paced_snapshot'))
        if selected['status'] != 'satisfied' or snapshot['status'] != 'satisfied':
            raise ValueError('SPL-BATCH: current parent and uploaded-child evidence required for every item')
        current_registration = facts['child_eligibility']['registration_contract']
        if registration_contract is not None and any(
                current_registration.get(key) != registration_contract.get(key)
                for key in ('fingerprint', 'businessObjectId', 'templateId', 'serialized_sections', 'keys', 'binaryParentLinkage')):
            raise ValueError('SPL-BATCH: all rows must use one exact registration/template')
        registration_contract = current_registration
        child, attachment = binary.child_rows(selected)
        identity = (request['row_id'], parent.get('learningItemNumber'), selected['import_key'], selected['parent_import_key'])
        if any(identity[i] is not None and identity[i] in {x[i] for x in identities} for i in range(4)):
            raise ValueError('SPL-BATCH: duplicate row ID, item number or import key')
        identities.add(identity)
        classes.add(selected['ess_content_type'])
        rows.extend(((state.ROOT, parent), ('content', child), ('contentBinaries', attachment)))
        if 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import row as evaluation_row
            rows.append(('learnerFeedback', evaluation_row(request, facts['child_eligibility'].get('evaluation'))))
    data = _encoded(rows, {name: entry['headers'] for name, entry in registration_contract['serialized_sections'].items()},
                    preserve_headers=state.create_linkage.generated(request) and
                    registration_contract.get('qualification', {}).get('source') !=
                    'self_paced_registration_audit.observe_deployed')
    parsed = content.artifact_rows(data)
    if len(parsed) != len(rows) or any(action != 'MERGE' for action, _, _ in parsed):
        raise ValueError('SPL-BATCH: round-trip DAT validation failed')
    return {'data': data, 'sha256': hashlib.sha256(data).hexdigest(), 'itemCount': len(members),
            'processingClasses': [value for value in ('ORA_VIDEO_CONTENT_TYPE', 'ORA_OTH_CONT_TYPE') if value in classes],
            'binding': binding, 'itemNumbers': [row.get('learningItemNumber') for section, row in rows if section == state.ROOT]}


def private_source(result, output_dir):
    folder = Path(output_dir)
    resolved_parent = folder.parent.resolve(strict=True)
    roots = binary.staging_roots()
    allowed = any(root in folder.parents
                  and (resolved_parent == root.resolve() or root.resolve() in resolved_parent.parents)
                  and not any(parent.is_symlink() for parent in folder.parents if root in parent.parents)
                  for root in roots)
    if (not folder.is_absolute() or folder.is_symlink() or folder.exists()
            or not allowed or REPO.resolve() in resolved_parent.parents or resolved_parent == REPO.resolve()):
        raise ValueError('SPL-BATCH: use a new private directory under the system temporary directory')
    folder.mkdir(mode=0o700, parents=True)
    path = folder / 'learningSelfPacedItems.dat'
    with path.open('xb') as output:
        os.chmod(path, 0o600)
        output.write(result['data'])
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True,
                        help='JSON list of {requestPath,evidencePath}; source files stay private')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    project = args.project_root.resolve(strict=True)
    if not project.is_dir() or REPO / 'project' not in project.parents:
        raise ValueError('SPL-BATCH: selected project must be a repository project workspace')
    if args.manifest.is_symlink():
        raise ValueError('SPL-BATCH: manifest must be a regular selected-project file')
    manifest_path = args.manifest.resolve(strict=True)
    if not manifest_path.is_file() or project not in manifest_path.parents:
        raise ValueError('SPL-BATCH: manifest must be retained in the selected project')
    manifest = json.loads(manifest_path.read_text())
    if not isinstance(manifest, list) or not manifest:
        raise ValueError('SPL-BATCH: nonempty manifest list required')
    members = []
    for entry in manifest:
        if not isinstance(entry, dict) or set(entry) != {'requestPath', 'evidencePath'}:
            raise ValueError('SPL-BATCH: exact manifest entry paths required')
        raw_paths = (Path(entry['requestPath']), Path(entry['evidencePath']))
        if any(path.is_symlink() for path in raw_paths):
            raise ValueError('SPL-BATCH: request and evidence cannot be symlinks')
        request_path, evidence_path = (path.resolve(strict=True) for path in raw_paths)
        if any(not path.is_file() or project not in path.parents for path in (request_path, evidence_path)):
            raise ValueError('SPL-BATCH: request and evidence must belong to the selected project')
        request = json.loads(request_path.read_text())
        evidence = json.loads(evidence_path.read_text())
        members.append({'request': request, 'foundations': evidence['foundations']})
    result = build(members)
    path = private_source(result, args.output_dir)
    print(json.dumps({'sourcePath': str(path),
                      'itemCount': result['itemCount'], 'processingClasses': result['processingClasses']}))


if __name__ == '__main__':
    main()
