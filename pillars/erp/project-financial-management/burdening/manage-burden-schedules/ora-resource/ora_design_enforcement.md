# Burden Schedule Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Scope | Blocker | inspect_burden_schedule_artifacts | Existing create name or operation outside the manifest's released Firm, bounded Provisional, description-only or held Actual-copy scope | Preserve existing operation boundaries | No automatic upsert or scope expansion |
| Dates | Blocker | inspect_burden_schedule_artifacts | Invalid dates, end before start, version outside header interval or overlapping new Firm versions | Preserve requested coherent dates; native server remains authoritative | No automatic adjustment |
| Structure/code | Blocker | resolve_burden_schedule_structure | Known missing, inactive or ambiguous structure/code from complete available evidence | Correct the requested reference through its owner | No invented prerequisites |
| Organizations | Blocker | resolve_burden_schedule_organization | Required native identity missing, known inactive/invalid reference or ambiguous match | Use exact supported evidence and delegate unexposed eligibility to Fusion | No guessed names, IDs or dates |
| Lines | Blocker | inspect_burden_schedule_artifacts | Duplicate keys, detached child or invalid decimal/readiness values | Preserve every intended line with exact parent keys | No aggregation or silent rounding |
| Native package | Blocker | inspect_burden_schedule_artifacts | Wrong metadata/member/header, unsafe path, unintended mutation or internal-ID column | Validate exact final archive against the target template | No schema invention |
| Execution disclosure | Blocker | verify_burden_schedule_contract | Preview claims independently verified compiled rates, isolated builds or zero pending effects without supporting evidence | Disclose native business-layer delegation and unverified global build effects before normal approval | No fabricated verification result |
| Saved result | Blocker | verify_burden_schedule_native_result | Observed process errors or exported values differ from the approved request/baseline | Preserve errors and reconcile the original import | No automatic retry or compensating mutation |

## Business-layer ownership

Fusion owns active-version/classification validation, hierarchy eligibility,
compiled-rate calculation, descendant inheritance, rounding and compilation.
Retain lightweight local input checks and available standard reference checks.
Do not recreate the calculation engine, require predicted descendant grids or
block native execution because a custom BIP report is unavailable.

The importer can compile other eligible versions and commit them separately.
Its standard status and exported configuration do not independently establish
global pending scope or compiled preservation. Disclose this before approval;
never claim those effects are isolated or verified. If proven isolation is
itself required by the request, explain the standard route's limitation rather
than silently changing that requirement.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_burden_schedule_artifacts | Every preparation | Exact native shape, complete baseline and requested identities | ora_reference_lookups.md |
| verify_burden_schedule_contract | Execution disclosure and handoff | Supported operation, passed local checks and explicit verification-limit disclosure | ora_reference_lookups.md |
| resolve_burden_schedule_structure | Referenced structure/code | Available current standard evidence and known invalid findings | ora_reference_lookups.md |
| resolve_burden_schedule_organization | Referenced hierarchy/organization | Exact supplied identities, available standard evidence and delegated checks | ora_reference_lookups.md |
| verify_burden_schedule_native_result | After execution | Original status/errors plus fresh standard exported configuration comparison | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.DESIGN | step | 60 | design_enforcement | passed->PJFBSC.HANDOFF;blocked->PJFBSC.ERROR | PJFBSC.DEFAULTS | stop | Enforce supported operation, package, known-reference and honest outcome/disclosure rules; delegate calculation and compilation to Fusion |
