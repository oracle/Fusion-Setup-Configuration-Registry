# Released creation routes and requirements compliance

## Route selection

Preserve the established administrator-create routes while delivering requirements
improvements. This contract supersedes blanket pre-submit population blocking
in the business preparation references for **Direct reports and full Org
criteria, alone or combined with supported Person/FILE criteria in one profile**. It changes the supported consumer
policy, not Core task readiness or approval. No new external service is selected.

Use the released Fusion-expanded hierarchy route for an ordinary supported
hierarchy create when no advance-population requirement was requested and no
population preview has been attempted. If the user specifically requires an
eligible count/list before submission, or asks for strict requirements compliance, use
`audience_policy='fdd_strict'`. Do not silently downgrade that requirement.

| Audience/scenario | Preparation | requirements audience status |
| --- | --- | --- |
| Individual or multiple Person criteria | Existing scoped person resolution and complete current evaluation of those exact IDs | Satisfied when current secured evidence passes |
| Person-list file | Existing complete scoped roster resolution, retained attachment/baseline and exact evaluation | Satisfied when current secured evidence passes |
| One Direct reports or full Org criterion, ordinary create | Fresh scoped manager reference; native Fusion criterion; complete after-processing reconciliation | Partial: advance eligible population/count remains unverified |
| Hierarchy with explicit advance-count/strict requirement | Complete secured population evaluation required | Blocked until its qualified reader exists |
| Existing User Groups, alone or mixed with Person/FILE/Directs/Org | Exact name/number discovery, current processed membership/count/private management checks, retained native group criteria, exact capture and full initial learner-union readback under user-group-contract.md | Current group participants verified; assignment eligibility/future Continuous cycles are separate; strict secured evaluation retains its own checks |
| Mixed Person/FILE/Directs/Org | Retained mixed context, fresh scoped source observations, exact whole Core capture and combined native-union readback; see mixed-audience-contract.md | Partial with hierarchy; exact static union without hierarchy |
| Existing Worker assignment filtered list, alone or mixed | Fresh exact accessible list plus observed audience-selection permission; native dynamic reference and complete post-processing union readback under [worker-filtered-list-contract.md](worker-filtered-list-contract.md) | Advance eligible population/count unverified; strict requirements retain the secured provider gate |
| Existing Learning assignments filtered list, alone or mixed | Fresh exact accessible list plus observed audience-selection permission; native dynamic reference and complete post-processing union readback under [learning-filtered-list-contract.md](learning-filtered-list-contract.md) | Advance eligible population/count unverified; strict requirements retain the secured provider gate |
| Existing analysis reports, alone or mixed | Fresh exact catalog identity under [the report contract](analysis-report-qualification.md); retained native name, unchanged catalog metadata, complete processing/union readback | Partial: report execution and advance eligible population/count unverified; strict secured provider remains required when selected |
| Lifecycle or native Records | Existing operation-specific gates | Not released by this compatibility policy |

The released matrix still permits Required/Voluntary, Once/Continuous and
Course/Learning Path/Self-Paced Learning under their existing rules, plus
Events under [their Once-only contract](event-create-contract.md). Historical
live hierarchy acceptance is narrower: voluntary Once course creates verified
five Directs and 27 Org assignment records. Local matrix coverage does not extend
that live acceptance. Assess current target incidents under the canonical
[target incident and requalification policy](target-incident-requalification.md).
A historical self-paced learner-readback failure alone is not a blanket block.
Applicable unresolved incidents hold affected submissions; verified matching
deployment permits one isolated post-fix verification through normal prerequisites
and Core approval, with release limited to complete verified learner results.

## Connected preparation

Call `profile_preparation.review_for_proposal` with the normal current schema,
independent catalog identity, native criteria and defaults. For the released
hierarchy route supply `population=None` and `manager_observation` containing:

- `owner='resolve_assignment_person'`, `status='resolved'`;
- the exact current `context` (environment, principal, effective Evaluate As and
  selected learning), `observed_at` and independently returned `person`;
- the exact current PersonId and PersonNumber from the declared Learning Audience
  reader. Core and the host must actually perform and bind that authorized read;
  a dictionary cannot attest security or access.

The helper verifies criterion type/ID/number, reference age and context. It returns
`Native hierarchy prepared`, **not** `Evaluated`; eligible_member_count is null,
there is no expected learner roster, and the warning
`PRE_SUBMIT_POPULATION_UNVERIFIED` survives proposal/subset selection. Strict
`validate_evaluation` deliberately rejects this result. Reprepare immediately
before Core capture if the observation is stale or scope/context changes.

A supplied population result always takes the secured-evidence path. Empty,
denied, incomplete, stale or failed previews cannot fall back to native expansion.
Never drop such a result or substitute None to evade its finding. A known-empty
cohort remains a draft. Missing/ambiguous manager or item identity, required due
rules, unsupported requested fields and applicable unresolved target incidents
under the canonical requalification policy still block submission. Preserve the
selected hierarchy type and omit the generated criterion ID as before.

For mixed profiles, follow [one-profile mixed preparation](mixed-audience-contract.md).
Supply `mixed_context` and current `reference_observations` for every selected
source; keep the entire population atomic. Static Person/FILE union is retained
independently. A hierarchy mix has no advance dynamic count, with the same warning
and strict-mode distinction. Complete mixed readback replaces the single-criterion
count comparison; overlapping criterion counts cannot be added.

## Review, execution and outcome

Show this business statement alongside Core's unchanged immutable preview:
"Fusion will determine the reports during processing. The eligible learner count
is not verified before creation; I will check the resulting assignments afterward."
Disclose partial requirements audience compliance. Do not add a second waiver/approval or
claim a preview count, independent hierarchy roster, or complete requirements compliance.
All ordinary Core rules, current metadata/LOVs, privileges, duplicate checks,
source capture and contextual execution approval remain mandatory.

After the load, follow the selected single-hierarchy or mixed contract for full profile, criterion and
learner-record readback. Check all pages, exact manager/item/type links and unique
records against the single-criterion count or combined native union and retained
static learners. Zero is NO_WORK; missing, duplicate,
pending and error results remain incomplete/partial as defined by the existing
adapter. Do not claim independent workforce membership verification. Continuous
readback proves the observed snapshot only. No replay to repair missing records;
processing, search ingestion and ESS results retain their separate checks.

## Remaining requirements work

requirements v7 explicitly requires a supported pre-submit preview or equivalent secured
validation with count and time. The released native hierarchy route does **not**
satisfy that portion. The source-discovered worker-list preview needs complete
extraction, unique-person counting, manager assignment/person equivalence and
Learning/Evaluate As security qualification before it can satisfy strict mode.
See [source findings](profile-source-contract.md#located-preview-service-and-qualification-limits).
