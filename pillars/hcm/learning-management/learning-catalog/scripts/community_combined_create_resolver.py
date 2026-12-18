"""Read-only combined creation readiness; existing-parent checks are not reused."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone

import community_combined_create_contract as C
import community_parent_operations as O
import community_parent_proposal as P
import community_association_operations as A
import community_association_workflow as W
import community_combined_create_readback as readback


def source_fingerprint(task):
    files = list(O.AREA.glob('scripts/community_combined_create_*.py')) + [O.AREA/'references/combined-community-create-contract.md']
    return P.fingerprint({'parent': O.source_fingerprint(task), 'association': A.source_fingerprint(task),
                          'combined': {f.name: f.read_text() for f in files}})


def project_evidence(provider, loaded):
    if C.complete_api_mapping(loaded):
        return None
    # Use a fixed project-owned decision, never a caller-selected external path.
    from pathlib import Path
    project = Path(provider.project).resolve()
    path = project / 'decisions/community-import-key-evidence.json'
    if not path.exists():
        return None
    P.require(path.resolve().is_relative_to(project), 'Deployment evidence must remain inside the project.', 'input_validation')
    doc = W.H.read_json(path)
    P.require(isinstance(doc, dict) and doc.get('schema_version') == 1 and isinstance(doc.get('records'), list),
              'Malformed project deployment evidence.', 'input_validation')
    return doc['records']


class Provider(A.Provider):
    def topic_links(self, target):
        parent_path=O.safe_link(O.returned_link(target,'self'),self.host)
        collection=A.V.safe_path(O.returned_link(target,'child',C.CHILD),self.host,parent_path+'/child/'+C.CHILD)
        rows=self.pages(collection)
        P.require(all(isinstance(r,dict) and r.get('learningItemId') is not None and r.get('learningItemNumber') for r in rows),
                  'Incomplete existing Topic association baseline.','catalog mismatch')
        return sorted([{'learningItemId':str(r['learningItemId']),'learningItemNumber':r['learningItemNumber']} for r in rows],
                      key=lambda r:(r['learningItemId'],r['learningItemNumber']))

    def resolve_parent(self, request):
        row = P.normalize({'rows': [{'row_id': request['parent']['row_id'], 'operation': 'create',
                                    'inputs': request['parent']['inputs']}]}, self.task)['rows'][0]
        P.validate_row(row, self.task)
        result = O.resolve_row(row, self)
        result.update(row_id=row['row_id'], operation='create', retained_row=row)
        # Creation permission is assessed by the existing parent route. There is
        # no persisted parent on which an active-manager lookup could be valid.
        loaded = self.loader(); describe = self.get(O.R.ROOT+'/describe')
        if C.generated(request):
            O.validate_fields(result['intended_fields'], describe, loaded[0], 'create', self.task)
            P.require(not {'learningItemNumber', 'learningItemId'} & result['loader_fields'].keys(),
                      'Parent defaults unexpectedly supplied an identity.', 'catalog mismatch')
            result['loader_fields'][C.IMPORT_KEY] = request['parent']['import_key']
        else:
            number = request['parent']['number']
            collisions = self.pages(O.R.ROOT, {'q': 'learningItemNumber='+O.quote(number)})
            P.require(isinstance(collisions, list) and not collisions, 'New parent number already exists or lookup is ambiguous; never reuse it.', 'catalog mismatch')
            O.validate_fields({**result['intended_fields'], 'learningItemNumber': number}, describe, loaded[0], 'create', self.task)
            result['loader_fields']['learningItemNumber'] = number
            result['intended_fields']['learningItemNumber'] = number
        return result


def resolve(value, provider):
    request = C.normalize(value)
    P.require(request['task'] == provider.task, 'Wrong task provider.')
    parent = None; children = []; blockers = []; mapping = None
    try:
        parent = provider.resolve_parent(request)
        P.require(parent['status'] == 'ready_for_preparation', 'Parent creation is not ready.')
        loaded = provider.loader()
        evidence = project_evidence(provider, loaded) if C.generated(request) else None
        mapping = C.assess_mapping(loaded, provider.get(O.R.ROOT+'/describe'), request, {k: getattr(provider,k) for k in ('environment','host')}, evidence)
        P.require(parent['metadata_fingerprint'] == mapping['metadata_fingerprint'], 'Metadata changed during resolution.', 'catalog mismatch')
    except (P.ContractError, O.R.ResolutionError) as exc:
        blockers.append({'row_id': request['parent']['row_id'], 'failure_class': exc.failure_class, 'message': str(exc)})
    seen_ids = set(); seen_numbers = set()
    for row in request['rows']:
        result = {'row_id': row['row_id'], 'request_row': deepcopy(row), 'status': row['disposition']}
        if row['disposition'] == 'include':
            try:
                target = provider.find_target(row)
                identity = {k: target.get(k) for k in (*A.IDENTITY, 'learningItemTitle', 'learningItemStatus')}
                key, number = str(identity['learningItemId']), identity['learningItemNumber']
                P.require(key not in seen_ids and number not in seen_numbers, 'Multiple rows resolve to the same target.')
                seen_ids.add(key); seen_numbers.add(number)
                if not C.generated(request):
                    P.require(number != request['parent']['number'], 'Target number collides with new parent.')
                fields = C.assess_child_features(row, request['task'], provider.loader(), provider.get(O.R.ROOT+'/describe')) if C.child_feature_fields(row) else {}
                result.update(status='resolved', target=identity, featured_fields=fields)
                if request['task']=='manage-categories':result['retained_target_links']=provider.topic_links(target)
            except (P.ContractError, O.R.ResolutionError) as exc:
                result.update(status='blocked', failure_class=exc.failure_class, message=str(exc))
                blockers.append({k: result[k] for k in ('row_id','failure_class','message')})
        children.append(result)
    baseline = None
    if C.generated(request) and parent is not None:
        try:
            baseline = readback.candidates(parent, provider)
        except (P.ContractError, O.R.ResolutionError) as exc:
            blockers.append({'row_id': request['parent']['row_id'], 'failure_class': exc.failure_class, 'message': str(exc)})
    now = datetime.now(timezone.utc)
    result = {'schema_version': 1, 'workflow': 'combined_community_create', 'task': provider.task, 'request': request,
              'parent': parent, 'readback_baseline': baseline, 'rows': children, 'mapping': mapping, 'blockers': blockers,
              'status': 'blocked' if blockers else 'ready_for_preparation', 'write_eligible': False,
              'binding': {k: getattr(provider,k) for k in ('host','environment','runbook_ref')},
              'checked_at': now.isoformat(), 'expires_at': (now+timedelta(minutes=5)).isoformat(),
              'source_fingerprint': source_fingerprint(provider.task),
              'warnings': ['Nested POST source support is established; deployed combined creation remains subject to approved live acceptance.',
                           'Do not assume atomic rollback or replay a parent after a partial/uncertain result.']}
    return W.sealed(result)
