"""Read-only association-removal acceptance; no write route or arbitrary URL input."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote
from datetime import datetime, timezone

import community_parent_operations as O
from community_parent_proposal import require, subtype, fingerprint
from catalog_identity import IdentityError
import community_create_handoff as H

import community_learning_target as targets

TARGETS = targets.TARGETS


def safe_path(link, host, prefix, item=False):
    require(isinstance(link, str), 'Missing returned link.', 'catalog mismatch')
    u, origin = urlsplit(link), urlsplit(host)
    require(not u.netloc or (u.scheme == 'https' and u.hostname == origin.hostname
            and (u.port or 443) == (origin.port or 443)), 'Returned link has wrong origin.', 'catalog mismatch')
    require(not u.username and not u.password and not u.query and not u.fragment,
            'Returned link has unsupported URL components.', 'catalog mismatch')
    path = unquote(u.path)
    # Compare decoded paths on both sides; Fusion can encode the comma in a
    # composite Community key. Preserve the original returned URL for reads.
    prefix = unquote(prefix)
    require('\\' not in path and all(ord(c) >= 32 for c in path)
            and not any(x in ('', '.', '..') for x in path.split('/')[1:]), 'Unsafe returned path.', 'catalog mismatch')
    suffix = path[len(prefix):] if path.startswith(prefix) else None
    require(suffix is not None and (suffix.startswith('/') and len(suffix)>1 and '/' not in suffix[1:] if item else suffix == ''),
            'Returned path differs from selected resource.', 'catalog mismatch')
    return u.path


def matches(row, expected):
    return all(str(row.get(k)) == str(v) for k, v in expected.items())


def community_children(reads, target):
    """Retain child content while changing only its containing relationship."""
    parent_path = O.safe_link(O.returned_link(target, 'self'), reads.host)
    path = safe_path(O.returned_link(target, 'child', 'communityLearningCatalogItems'),
                     reads.host, parent_path + '/child/communityLearningCatalogItems')
    rows = reads.pages(path)
    require(isinstance(rows, list) and all(isinstance(r, dict) and r.get('learningItemNumber')
            and r.get('learningItemId') is not None for r in rows), 'Incomplete child Community content.')
    require(len({str(r['learningItemId']) for r in rows}) == len(rows)
            and len({r['learningItemNumber'] for r in rows}) == len(rows), 'Ambiguous child Community content.')
    return [{k: r.get(k) for k in ('learningItemId', 'learningItemNumber', 'associationId',
            'associationNumber', 'featuredStartDate', 'featuredEndDate')} for r in rows]


def validate_case(case):
    from community_association_contract import selector
    require(case['task'] in O.R.TASKS, 'Unknown community task.')
    require(case['target_task'] in TARGETS, 'Unsupported target owner.')
    require(case['parent']['learningItemSubType'] == subtype(case['task']), 'Wrong parent subtype.')
    targets.compatible(case['task'], case['target_task'])
    targets.owner_identity(case['target_task'], case['target'])
    for obj in [case['parent'], case['target'], *case.get('retained', [])]:
        # Readback accepts the same exact numbers as association intake, including
        # configured numbers with hyphens/underscores. Query delimiters stay invalid.
        selector({'number': obj.get('learningItemNumber')})
        require(str(obj.get('learningItemId', '')).isascii()
                and str(obj.get('learningItemId', '')).isdecimal(), 'Exact baseline ID and number required.')


def owner_identity(case):
    return targets.owner_identity(case['target_task'], case['target'])


def authorize(reads, task, number):
    task = targets.read_task(task)
    req = {'task': task, 'operation': 'read', 'environment': reads.environment,
           'host': reads.host, 'runbook_ref': reads.runbook_ref, 'principal': '',
           'selector': {'number': number}, 'inputs': {}, 'scope': {}, 'execution_route': 'direct_rest'}
    try:
        bound, ev = O.foundations.collect(req, reads.project)
    except IdentityError:
        raise O.ContractError('Shared identity verification unavailable; resume core authentication or identity assessment.', 'auth/authz') from None
    result = O.preflight.assess(bound, ev)
    blockers = [b for b in result['blockers'] if b['requirement'] != 'final_artifact']
    require(not blockers, '; '.join(b['requirement'] + ': ' + b['next_action'] for b in blockers), 'auth/authz')
    return {'principal_binding': fingerprint(bound), 'status': 'read_authorized'}


class Reads(O.LiveProvider):
    def __init__(self, project, case):
        super().__init__(project, task=case['task'])
        self.target_task = case['target_task']
        self.target_resource = TARGETS[self.target_task][0]
        self.read_roots = self.read_roots + (f'/hcmRestApi/resources/{O.R.VERSION}/{self.target_resource}',)

    def parent(self, case):
        authorize(self, case['task'], case['parent']['learningItemNumber'])
        parent = O.find(self, {'number': case['parent']['learningItemNumber']})
        require(matches(parent, case['parent']), 'Parent baseline identity or subtype differs.', 'catalog mismatch')
        return parent

    def associations(self, parent):
        parent_path = O.safe_link(O.returned_link(parent, 'self'), self.host)
        expected = parent_path + '/child/communityLearningCatalogItems'
        link = O.returned_link(parent, 'child', 'communityLearningCatalogItems')
        path = safe_path(link, self.host, expected)
        rows = self.pages(path)
        require(isinstance(rows, list) and all(isinstance(x, dict) for x in rows), 'Malformed association collection.')
        keys = [str(x.get('learningItemId')) for x in rows]
        require(all(x != 'None' for x in keys) and len(keys) == len(set(keys)), 'Ambiguous or duplicate association rows.')
        return rows

    def target(self, case):
        authorize(self, self.target_task, case['target']['learningItemNumber'])
        root = f'/hcmRestApi/resources/{O.R.VERSION}/{self.target_resource}'
        number = case['target']['learningItemNumber']
        query = ({'q': "learningItemNumber="+O.quote(number)+" AND learningItemSubType="+O.quote(targets.COMMUNITY_SUBTYPES[self.target_task])}
                 if self.target_task in targets.COMMUNITIES else
                 {'finder': 'findByLearningItemNumber;learningItemNumber='+number})
        expected = owner_identity(case)
        rows = self.pages(root, query)
        require(len(rows) == 1 and matches(rows[0], expected), 'Target identity is missing, ambiguous or changed.', 'catalog mismatch')
        path = safe_path(O.returned_link(rows[0], 'self'), self.host, root, item=True)
        item = self.get(path)
        require(matches(item, expected), 'Target item read differs from baseline.', 'catalog mismatch')
        return item


def verify(case, reads):
    validate_case(case)
    require(case['host'] == reads.host and case['environment'] == reads.environment,
            'Case evidence belongs to another target.', 'catalog mismatch')
    result = {'case': case['case'], 'checked_at': datetime.now(timezone.utc).isoformat(),
              'environment': reads.environment, 'checks': {}, 'errors': [], 'external_mutations': False}
    try:
        parent = reads.parent(case)
        result['checks']['parent_preserved'] = True
        rows = reads.associations(parent)
        result['checks']['selected_link_absent'] = not any(
            str(x.get('learningItemId')) == str(case['target']['learningItemId']) or
            x.get('learningItemNumber') == case['target']['learningItemNumber'] for x in rows)
        result['checks']['unrelated_links_preserved'] = all(any(matches(x, expected) for x in rows) for expected in case.get('retained', []))
        result['retained_baseline_count'] = len(case.get('retained', []))
        result['collection_complete'] = True
        result['association_fingerprint'] = fingerprint([{k:x.get(k) for k in ('learningItemId','learningItemNumber','associationId','associationNumber')} for x in rows])
    except Exception as exc:
        result['errors'].append({'stage':'parent_and_associations','failure_class':getattr(exc,'failure_class','transport/environment'),'message':str(exc) if isinstance(exc,O.ContractError) else 'Read incomplete; no absence or permission denial inferred.'})
    try:
        target = reads.target(case)
        result['checks']['target_preserved'] = True
        result['target'] = {k:target.get(k) for k in owner_identity(case)}
        result['target_catalog_baseline'] = case['target']
        result['target_observed_status'] = target.get('learningItemStatus')
        if 'target_retained' in case:
            current = community_children(reads, target)
            result['checks']['child_content_preserved'] = all(any(matches(r, old) for r in current)
                                                            for old in case['target_retained'])
    except Exception as exc:
        result['errors'].append({'stage':'target','failure_class':getattr(exc,'failure_class','transport/environment'),'message':str(exc) if isinstance(exc,O.ContractError) else 'Target read incomplete; disappearance is not inferred.'})
    checks = result['checks']
    result['status'] = ('failed' if any(v is False for v in checks.values()) else
                        'passed' if len(checks) == 4 + int('target_retained' in case) and not result['errors'] else
                        'partial' if checks.get('selected_link_absent') else 'inconclusive')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('project-root','input','output'):parser.add_argument('--'+arg,required=True,type=Path)
    args=parser.parse_args();project=args.project_root.resolve(strict=True)
    require(H.inside(project,O.R.REPO/'project') and all(H.inside(p,project) for p in (args.input,args.output)), 'Use selected project paths.')
    require(not args.output.exists(), 'Output already exists.')
    case=H.read_json(args.input);validate_case(case)
    result=verify(case,Reads(project,case))
    with args.output.open('x') as stream:json.dump(result,stream,indent=2)
    print(json.dumps({'status':result['status'],'case':result['case'],'output':str(args.output)}))
    return 0 if result['status']=='passed' else 2

if __name__=='__main__':raise SystemExit(main())
