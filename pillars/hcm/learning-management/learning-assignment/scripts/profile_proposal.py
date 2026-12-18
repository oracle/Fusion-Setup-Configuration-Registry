"""Versioned private business proposals; Core alone captures and approves writes.

Digests detect accidental/stale edits. They do not authenticate an observation,
authorize a Fusion action or replace Core immutable approval. Never persist these
objects in project workspaces: they may contain protected source/learner data.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from assignment_intake import AudienceDraft, ProfileIntake, _context as audience_context
import profile_item_defaults as item_defaults
import profile_values as values

STATES=frozenset({'Valid','Needs input','Blocked','Excluded','Already exists','Draft'})


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,
                                    separators=(',',':'),allow_nan=False).encode()).hexdigest()


def build_proposal(rows, *, context, previous=None, profile_intake=None):
    """Freeze source references, all business rules/origins, warnings and states.

    context must bind target/principal and the current catalog/default/security
    observations used by the host. This pure helper cannot attest their freshness.
    The host marks Valid only after all selected scope/task/native checks pass.
    Multi-profile intake retains the same ProfileIntake across all item contexts;
    each Valid row binds its own finished answers and explicit sharing provenance.
    """
    if not isinstance(context,dict) or any(not context.get(k) for k in ('environment','principal')):
        raise ValueError('Current environment and principal are required')
    if not isinstance(rows,(list,tuple)) or not rows: raise ValueError('Supply proposal rows')
    refs=[r.get('profile_reference') for r in rows]
    if any(not isinstance(ref,str) or not ref.strip() for ref in refs) or len(set(refs))!=len(refs):
        raise ValueError('Each proposal row needs a unique source Profile Reference')
    for row in rows:
        if row.get('state') not in STATES or not row.get('source'):
            raise ValueError('Preserve source references and row state')
        if row['state']=='Valid' and (row.get('issues') or row.get('duplicate_decision_required')):
            raise ValueError('Rows with unresolved issues cannot be Valid')
        if row['state']=='Valid' and 'profile' in row and not row.get('intake_review'):
            raise ValueError('Complete audience intake before preparing a create proposal')
    if profile_intake is not None and not isinstance(profile_intake, ProfileIntake):
        raise ValueError('INTAKE_PROFILE_ANSWERS_REQUIRED')
    if profile_intake is None and (any(row.get('profile_input_review') for row in rows)
            or len(rows)>1 and any('profile' in row and row['state']=='Valid' for row in rows)):
        raise ValueError('INTAKE_PROFILE_ANSWERS_REQUIRED')
    rows=deepcopy(list(rows))
    if profile_intake is not None:
        for row in rows:
            if row['state']=='Valid':
                row['profile_input_review']=profile_intake.review(row['profile_reference'])
    if previous is not None: verify(previous)
    body={'version':previous['version']+1 if previous else 1,
          'context':deepcopy(context),'rows':deepcopy(list(rows))}
    return dict(body,proposal_digest=digest(body))


def verify(proposal):
    body={k:v for k,v in proposal.items() if k!='proposal_digest'}
    if digest(body)!=proposal.get('proposal_digest'):
        raise ValueError('Proposal changed; rebuild and review the current proposal')


def select_for_core(proposal, references, *, expected_proposal_digest, audience_drafts=None,
                    current_context=None, learning_default_observations=None, now=None,
                    profile_intake=None):
    """Select exact independent Valid rows for Core capture, never live execution.

    The resulting digest covers selected content and context. A changed unrelated
    row can preserve an independent subset's content digest, while any change to
    the target/security/default observation context or selected row changes it.
    Core must independently bind native artifacts and final session approval.
    Prepared create rows also require the original live AudienceDraft, keyed by
    profile reference in audience_drafts. Edits reopen completion and invalidate
    the prior review even if this immutable proposal has not itself changed.
    Supply independently current_context, including the target origin/host, not
    a copy reconstructed from this proposal. No guard can authenticate host flags.
    Retain the original profile_intake when the proposal carries input reviews;
    edits or a changed profile set require a revised proposal before capture.
    """
    verify(proposal)
    if expected_proposal_digest!=proposal['proposal_digest']:
        raise ValueError('The displayed proposal is stale')
    if not isinstance(references,(list,tuple)) or not references or len(set(references))!=len(references):
        raise ValueError('Select a nonempty exact subset without repeated references')
    by_ref={r['profile_reference']:r for r in proposal['rows']}
    if any(ref not in by_ref or by_ref[ref]['state']!='Valid' for ref in references):
        raise ValueError('Only current Valid independent rows may enter Core capture')
    selected=[deepcopy(by_ref[ref]) for ref in sorted(references)]
    for row in selected:
        input_review=row.get('profile_input_review')
        if input_review is not None:
            if not isinstance(profile_intake, ProfileIntake):
                raise ValueError('INTAKE_PROFILE_ANSWERS_REQUIRED')
            profile_intake.check_review(input_review)
        elif len(proposal['rows'])>1 and 'profile' in row:
            raise ValueError('INTAKE_PROFILE_ANSWERS_REQUIRED')
        if row.get('related_materials') is not None or row.get('optional_children'):
            raise ValueError('OPTIONAL_CHILD_ADAPTER_REQUIRED')
        if 'profile' in row or 'intake_review' in row:
            if audience_context(current_context) != audience_context(proposal['context']):
                raise ValueError('INTAKE_AUDIENCE_CONTEXT_CHANGED')
            draft=(audience_drafts or {}).get(row['profile_reference'])
            if not isinstance(draft,AudienceDraft):
                raise ValueError('Retain the live audience draft through Core capture')
            draft.check_current(row.get('intake_review'),sources=row['audience'],context=proposal['context'])
        previous_defaults=row.get('learning_default_observation')
        if previous_defaults is not None:
            fresh=(learning_default_observations or {}).get(row['profile_reference'])
            binding=previous_defaults['body']
            item_defaults.validate_observation(fresh,catalog_item=binding['identity'],
                family=binding['family'],assignment_type=row['profile']['assignmentType'],
                context=current_context,now=now)
            if not item_defaults.same_defaults(previous_defaults,fresh):
                raise ValueError('ITEM_DEFAULTS_CHANGED_REVISE_PROPOSAL')
            # Carry the fresh unchanged observation through capture without
            # changing the already reviewed values or claiming execution consent.
            row['learning_default_observation']=deepcopy(fresh)
            preparation=row.get('configuration_preparation')
            if preparation is not None:
                import profile_configuration
                preparation['body']['learning_default_observation']=deepcopy(fresh)
                preparation['digest']=profile_configuration._digest(preparation['body'])
    selection={'context':deepcopy(proposal['context']),'rows':selected}
    return {'proposal_version':proposal['version'],'proposal_digest':proposal['proposal_digest'],
            'selection':selection,'selection_digest':digest(selection),
            'excluded_references':[r for r in by_ref if r not in references],
            'execution_route':'core_data_loader',
            'requires_core_capture_and_approval':True}


def duplicate_review(rows, existing):
    """Classify already resolved snapshots without choosing maintenance actions.

    Row contract: business_number/name, learning identity, audience definition and
    rules. Compare source intent, not learner overlap. Similar names alone warn.
    Exact/probable/repeated matches require a documented user disposition before
    a row can become Valid. No source number is treated as a server identifier.
    """
    reviewed=deepcopy(rows)
    def intent(row): return digest({k:(values.canonical_rules(row.get(k)) if k=='rules' else row.get(k))
                                   for k in ('learning','audience','rules')})
    intents=Counter(intent(r) for r in rows)
    for row in reviewed:
        findings=[]
        for old in existing:
            if row.get('business_number') and row['business_number']==old.get('business_number'):
                findings.append({'kind':'Exact business number','reference':old.get('reference')})
            elif all(row.get(k) is not None and old.get(k) is not None for k in ('learning','audience','rules')) and intent(row)==intent(old):
                findings.append({'kind':'Probable duplicate intent','reference':old.get('reference')})
            elif row.get('name') and row['name'].casefold()==str(old.get('name','')).casefold():
                findings.append({'kind':'Similar name','reference':old.get('reference')})
        if intents[intent(row)]>1 and all(row.get(k) is not None for k in ('learning','audience','rules')):
            findings.append({'kind':'Repeated input intent'})
        row['duplicate_findings']=findings
        row['duplicate_decision_required']=any(x['kind']!='Similar name' for x in findings)
    return reviewed


def resolve_duplicate_choice(row, choice, *, selected_existing_reference=None):
    """Record captured business intent, never authorize execution or maintenance."""
    result=deepcopy(row)
    if choice not in ('use_existing','skip','create_distinct'):
        raise ValueError('Choose use_existing, skip or create_distinct')
    if choice=='use_existing':
        matches={x.get('reference') for x in result.get('duplicate_findings',[]) if x.get('reference')}
        if not selected_existing_reference or selected_existing_reference not in matches:
            raise ValueError('Select an exact resolved existing reference')
        result['state']='Already exists';result['selected_existing_reference']=selected_existing_reference
    elif choice=='skip': result['state']='Excluded'
    else:
        if any(x['kind']=='Exact business number' for x in result.get('duplicate_findings',[])):
            raise ValueError('A distinct profile needs a unique or system-generated business number; revise and rerun duplicate checks')
        result['state']='Draft' # Current checks must establish Valid again.
    result['duplicate_disposition']=choice
    result['duplicate_decision_required']=False
    return result
