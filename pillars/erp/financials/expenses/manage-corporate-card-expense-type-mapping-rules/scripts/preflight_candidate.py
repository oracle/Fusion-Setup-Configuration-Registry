"""Offline lookup preflight for the exact ZIP presented to Task Hook."""
import argparse
import json
from pathlib import Path
from workbook_intake import (CODE, TYPE, TARGET, lookup_issue, read_package, references, sha,
                             source_scope, workspace_path, workspace_project)


class TranslationQualificationError(ValueError):
    """The import's translated-field effects are not qualified for execution."""


def governed_forward_candidate(resolved_scope, source_lookup_type):
    if not source_lookup_type or {'ordinaryReverse', 'descriptionReverse'} & resolved_scope.keys():
        return False
    if 'createState' in resolved_scope or 'ordinaryState' in resolved_scope:
        return True
    state = resolved_scope.get('descriptionState')
    if state is None or 'descriptionInputs' not in resolved_scope:
        return False
    language = state['requestedEdit']['language']
    return all(before == after or after['targetKey']['Language'] == language
               for before, after in zip(state['baselineTranslations'], state['finalTranslations']))


def check(candidate,baseline,snapshot,environment,blueprint=None):
    candidate,baseline=Path(candidate).absolute(),Path(baseline).absolute()
    candidate_hash,baseline_hash=sha(candidate),sha(baseline)
    types, codes, mapping_targets, dated = references(snapshot, environment, baseline_hash)
    scope = source_scope(snapshot)
    before=read_package(baseline,environment)
    after=read_package(candidate,environment)
    old={ (r['FromLookupType'],r['MapTypeCode']):r for r in before[TYPE] }
    old_names={r['MapTypeCode'].casefold():key for key,r in old.items()}
    selected={}
    selected_names=set()
    for row in after[TYPE]:
        key=(row['FromLookupType'],row['MapTypeCode'])
        name=row['MapTypeCode'].casefold()
        if key in selected or name in selected_names or row['FromLookupType'] not in types:
            raise ValueError('Candidate has duplicate identity or unavailable source lookup type')
        if scope and key[0] != scope:
            raise ValueError('Candidate rule is outside the verified source lookup type')
        if name in old_names and old_names[name]!=key:
            raise ValueError('Candidate attempts a rule rename or source-type change')
        selected[key]=row
        selected_names.add(name)
        for field in ('FromApplicationShortName','ToApplicationShortName'):
            if (key in old and row.get(field)!=old[key].get(field)) or (key not in old and row.get(field)!='EXM'):
                raise ValueError('Application ownership is derived and cannot be edited')
        default=row['DefaultLookupCode']
        if default:
            issue = lookup_issue(default, codes[TARGET], dated[TARGET], 'Candidate default card type', 'Fusion application date')
            if issue:
                raise ValueError(issue)
        if key not in old and row['ToLookupType']!=TARGET:
            raise ValueError('New rule target domain must be the supported card type domain')
        if key in old and row['ToLookupType']!=old[key]['ToLookupType']:
            raise ValueError('Existing target domain must be preserved')
    seen=set()
    for row in after[CODE]:
        parent=(row[TYPE+'.FromLookupType'],row[TYPE+'.MapTypeCode'])
        key=parent+(row['FromLookupCode'],)
        if key in seen or parent not in selected or (row['FromLookupType'],row['MapTypeCode'])!=parent:
            raise ValueError('Candidate has duplicate, orphan or inconsistent mapping identity')
        seen.add(key)
        issue = lookup_issue(row['FromLookupCode'], codes[parent[0]], dated[parent[0]], 'Candidate source code', 'Fusion database date')
        if issue:
            raise ValueError(issue)
        if row['ToLookupCode'] and row['ToLookupCode'] not in mapping_targets:
            raise ValueError('Candidate card type is missing, ambiguous or disabled')
    translation=TYPE+'_TRANSLATION'
    if blueprint is not None:
        import fsm_task_adapter as adapter
        contract=adapter._load_contract(Path(__file__).resolve().parents[1]/'e2e-adapter.json')
        plan=adapter._read_json(Path(blueprint))
        resolved_scope = plan.get('resolvedScope', {})
        ordinary = 'ordinaryState' in resolved_scope
        description = 'descriptionState' in resolved_scope
        create = 'createState' in resolved_scope
        if not (ordinary or description or create or resolved_scope.get('translationState')):
            raise TranslationQualificationError('Exact candidate requires the complete translation restoration plan')
        current=adapter._read_package(Path(baseline),contract)
        package=adapter._read_package(Path(candidate),contract)
        metadata=contract['package']['metadataMember']
        if package.member_bytes[metadata]!=current.member_bytes[metadata]:
            raise TranslationQualificationError('Candidate metadata must be byte-identical to the current baseline')
        expected=contract['package']['schemaFingerprint']
        if any(adapter._schema_fingerprint(contract,p)!=expected for p in (current,package)):
            raise TranslationQualificationError('Candidate or baseline schema differs from the qualified task contract')
        try:
            adapter._validate_blueprint(contract,plan,current)
            issues=adapter._semantic_issues(contract,package,current,plan,adapter._requirements(contract,plan))
        except ValueError as exc:
            raise TranslationQualificationError(str(exc)) from exc
        if issues:
            raise TranslationQualificationError('Exact candidate differs from its complete translation restoration plan')
        if create:
            proof=adapter._verify_create_inputs(contract,plan,current)
            if proof.get('serverReadCapabilityObserved')is not True or proof.get('providerTransport')!='core_standard_rest':
                raise TranslationQualificationError('Create workflow preflight requires actual verified server inventory capture; synthetic capture integrity is not environment authority')
        if (sha(candidate),sha(baseline))!=(candidate_hash,baseline_hash):
            raise TranslationQualificationError('Candidate or baseline changed during exact preflight')
        result = {'status':'passed','taskCode':snapshot['taskCode'],'candidateSha256':candidate_hash,'baselineSha256':baseline_hash,'lookupPreflight':'passed','completeTranslationState':'passed','ordinaryPreservation':ordinary,'createCompleteClosure':create,'governedForwardEligible':governed_forward_candidate(resolved_scope, scope),'networkRequests':0}
        if create:
            from create_state import create_coverage
            result['createCoverage'] = create_coverage(plan['resolvedScope']['createState'])
        return result
    audit={'CreationDate','CreatedBy','LastUpdateDate','LastUpdatedBy','LastUpdateLogin'}
    logical=lambda row: {k:v for k,v in row.items() if k not in audit}
    retained=[logical(row) for row in before[translation]]
    for row in after[translation]:
        if logical(row) not in retained:
            raise ValueError('Translation creation or editing is outside the workbook task scope')
    # Description belongs to the language-resolved view, rather than the base
    # table. Even parent context emitted for a child-only operation carries it.
    # A matching value is not proof that the imported setter has no effects.
    # No caller-supplied locale, override, or receipt can waive this boundary.
    if after[TYPE]:
        raise TranslationQualificationError(
            'Translation preservation is unqualified: the root CSV carries '
            'Description, including unchanged parent context. Candidate execution '
            'requires an exact qualified complete-translation restoration '
            'blueprint. A root-only package, user-session language or successful '
            'process status does not establish translation preservation.'
        )
    return {'status':'passed','taskCode':snapshot['taskCode'],'candidateSha256':sha(candidate),'baselineSha256':sha(baseline),'lookupPreflight':'passed','networkRequests':0}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('candidate','baseline','references'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--environment',required=True)
    p.add_argument('--blueprint',type=Path,help='Exact normalized complete-translation restoration blueprint; no locale override')
    p.add_argument('--require-governed-forward', action='store_true',
                   help='Require an eligible forward Create or Update for the native Data Loader route')
    a=p.parse_args()
    try:
        project = workspace_project(a.candidate)
        if project.parent != Path(__file__).resolve().parents[6] / 'project':
            raise ValueError('Select an initialized project from this repository')
        candidate = workspace_path(a.candidate, project, ('artifacts',), existing=True)
        baseline = workspace_path(a.baseline, project, ('exports', 'artifacts'), existing=True)
        snapshot = workspace_path(a.references, project, ('artifacts',), existing=True)
        blueprint = (workspace_path(a.blueprint, project, ('artifacts', 'blueprints'), existing=True)
                     if a.blueprint else None)
        result = check(candidate, baseline, json.loads(snapshot.read_text()), a.environment, blueprint)
        if a.require_governed_forward and not result.get('governedForwardEligible'):
            raise TranslationQualificationError('Forward execution requires verified scoped lookups and a supported Create or Update. Description edits must be workbook-bound and affect only the selected language.')
        print(json.dumps(result))
    except TranslationQualificationError as exc:
        print(json.dumps({'status':'blocked','failureClass':'input_validation','stage':'translation_preservation','message':str(exc),'networkRequests':0}))
        return 2
    except (OSError, ValueError):
        print(json.dumps({'status':'blocked','failureClass':'input_validation','stage':'exact_candidate_preflight',
                          'message':'Check same-project inputs and candidate lookup or package validation','networkRequests':0}))
        return 2
    return 0


if __name__=='__main__':raise SystemExit(main())
