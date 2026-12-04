# Manage Late Charge Schedules: design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULES::ScheduleName, AR_CHARGE_SCHEDULE_HEADER::BucketName, AR_CHARGE_SCHEDULE_HEADER::EndDate, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::SetCode, AR_CHARGE_SCHEDULE_HEADER::StartDate, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_HEADER::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::BucketName, AR_CHARGE_SCHEDULE_LINE::BucketSequenceNum, AR_CHARGE_SCHEDULE_LINE::Rate, AR_CHARGE_SCHEDULE_LINE::SetCode, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.StartDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.EndDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.BucketName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.SetCode -->
<!-- fscr-update-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::Rate -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Input validation | Validate requested operation, exact field ownership, source types and required identity/input properties |
| 2 | Dependency evaluation | Skip inapplicable prerequisites and require qualified evidence for each applicable dependency |
| 3 | Reference evidence evaluation | Check exact bound selected workflow results locally; no task-owned network read |
| 4 | Explicit value/default evaluation | Apply no automatic business defaults; return precise missing required input |
| 5 | Atomic design enforcement | Check complete root intervals, requested values, exact necessary ancestors and preservation across all request rows |
| 6 | Central execution handoff | Defer preview, approval, submission and persistence verification to the active governed core workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Full identity | Error |  | Missing/ambiguous identity; key mutation; missing/JSON-null date component; unqualified target | Use exact one/five/eight-part source identity, retaining blank EndDate; never target opaque baseline rows | No silent correction |
| Child identity or ancestor context | Error | resolve_interest_tier | Selected approved workflow reference evidence absent or unqualified | Verify exact target/value/environment/release for every imported reference; generic override cannot waive identity | No fabricated authority |
| Required set | Error | resolve_reference_set | Exact set verification unavailable | Return missing affected evidence | No defaults |
| Required tier level | Error | resolve_interest_tier_level | Selected sequence verification unavailable | Return missing affected evidence | No resequencing |
| Method selected | Error | resolve_charge_method | Selected method mapping/applicability unqualified | Obtain qualified evidence or stop affected request | No guessed mapping |
| Status selected | Error | resolve_schedule_status | Selected status contract unqualified | Obtain qualified evidence or stop affected request | No guessed inactive code |
| DFF change | Error | resolve_dff_context | Selected deployment/context/value set unresolved | Preserve unrequested values; stop requested change pending evidence | No inferred segments |
| Active header design | Error |  | Duplicate starts, two open ends or strict interior overlap across the same complete affected root | Include baseline opaque headers when usable root/date/status context exists; source strict endpoints allow adjacent finite intervals | No automatic date shift |
| Child-only package | Error |  | Necessary qualified ancestor rows absent, ambiguous or modified | Carry exact existing ancestor business rows with cleared audits; new parents require explicit creates | No synthetic context |
| Candidate integrity | Error |  | Unrequested target, extra create business cell, modified ancestor dependency or changed metadata | Rebuild exact requested rows plus necessary ancestor context | No validation waiver |
| Reconciliation | Error |  | Changed unrequested business cells, missing/duplicated/altered opaque rows or mismatched environment/release/schema | Compare qualified identities and opaque business-value multisets; audit fields are service-owned | No fingerprint target keys |
| Release evidence | Warning |  | Maintenance release live qualification absent | Keep live qualification pending and distinguish offline/supplemental evidence | No release-equivalence claim |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_reference_set | Every imported header/line set | SetCode; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |
| resolve_interest_tier | Every imported header/line tier | BucketName, selected SetCode; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |
| resolve_interest_tier_level | Every imported line level | BucketSequenceNum and selected tier; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |
| resolve_charge_method | Explicit method selection or method change | Intended business method and selected code; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |
| resolve_schedule_status | Explicit status | Intended selected status; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |
| resolve_dff_context | Requested configured field change | Entity/context/segment/value; exact bound qualified evidence or return MISSING | ora_reference_lookups.md |

Known date-order/rate/input ownership predicates belong to ora_input_validation.md. This resource consumes their passed results. Source IDs: SRC-CS-ROOT-EO, SRC-CS-HDR-EO/IMPL, SRC-CS-LINE-EO, CODE-HOOK-CANDIDATE, SRC-CS-MIGRATOR-HELPER-FSCORE-1225 and SRC-CS-BO-REFERENCE-SEED.

Explicit Rate-only or Amount-only column updates preserve the existing method and do not imply a new method selection. Preserved exported method text is not business-label mapping evidence. Before normalization, return MISSING for an ambiguous instruction needing an unqualified label-to-code or label-to-field conversion.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCS-ENFORCE-DESIGN | decision | 50 | design_enforcement | valid->LCS-CENTRAL-HANDOFF-GATE;blocked->LCS-RETURN-MISSING;failed->LCS-HANDLE-ERROR | LCS-CHECK-DEFAULTS | stop | Check all requested rows, exact ancestor dependencies, integrity and request-applicable evidence before central handoff |
