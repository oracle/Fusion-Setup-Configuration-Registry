"""Exact existing ancestor replay required by the FSM CSV-to-XML converter."""
from copy import deepcopy

ROOT = 'ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE'
CONTEXT, GROUP, QUERY = ROOT+'_CONTEXT', ROOT+'_QUERY_GROUP', ROOT+'_QUERY'


def required_rows(contract, baseline_rows, blueprint):
    """Return only known existing context/group parents; never create prerequisites.

    SRC-FSM-CSV-XML817-830 resolves parent key -> imported parent row ID;
    prefixed columns do not synthesize missing parent records.
    """
    queries=[o for o in blueprint.get('operations',[]) if o.get('entity')==QUERY]
    if not queries:
        return {}
    entities={e['name']:e for e in contract['package']['entities']}
    result={}
    for name, expected in (
        (CONTEXT, {'ApplicationId':'10455','ContextName':'VRM_POL_ASE_RULE'}),
        (GROUP, {CONTEXT+'.ApplicationId':'10455',CONTEXT+'.ContextName':'VRM_POL_ASE_RULE','QueryGroupName':'VRM_POL_ASE_QG'}),
    ):
        if any(o.get('entity')==name for o in blueprint['operations']):
            raise ValueError('Seeded context/group dependencies cannot be customer operations.')
        matches=[r for r in baseline_rows.get(name,[]) if all(str(r.get(k))==v for k,v in expected.items())]
        if len(matches)!=1:
            raise ValueError('Existing exact task ancestor dependency is missing or ambiguous: '+name)
        row=deepcopy(matches[0])
        for audit in entities[name].get('auditFields',[]):
            row[audit]=''
        result[name]=[row]
    return result


def validation_issues(contract, baseline_rows, blueprint, candidate_rows):
    """Independently verify the complete ancestor inventory and preserved fields."""
    expected=required_rows(contract,baseline_rows,blueprint)
    issues=[]
    for name,rows in expected.items():
        if candidate_rows.get(name)!=rows:
            issues.append({'code':'DEPENDENCY_REPLAY_MISMATCH','message':'Candidate must replay exactly the current non-audit ancestor values and blank audit fields: '+name})
    return expected,issues
