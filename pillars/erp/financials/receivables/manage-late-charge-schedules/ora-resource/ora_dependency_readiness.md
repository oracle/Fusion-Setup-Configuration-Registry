# Manage Late Charge Schedules: dependency readiness

Dependency evaluation is request-specific. An executable rule can return MISSING for a named unresolved prerequisite; its readiness does not assert that a selected tenant reference has been verified.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| LCS-SET | Reference set | Conditional | Every included child row, including ancestor context | Verify | Selected approved workflow evidence; this skill defines no callable endpoint | resolve_reference_set | Import re-resolves unchanged keys | Supply exact bound verification or return MISSING | Exact selected SetCode and context; never infer Common/zero |
| LCS-BUCKET | Existing eligible tier | Conditional | Every included child row | Verify | Selected approved workflow evidence | resolve_interest_tier | Exported presence alone is not current eligibility | Supply exact bound verification or return MISSING | BucketName under exact selected set |
| LCS-TIER-LINE | Existing tier level | Conditional | Every line row | Verify | Selected approved workflow evidence | resolve_interest_tier_level | Sequence is meaningful only under the selected tier | Supply exact bound verification or return MISSING | Canonical integer sequence and full selected context |
| LCS-CHARGE-METHOD | Method semantics | Conditional | Explicit method selection or method change | Verify | Exact reviewed application/source mapping evidence | resolve_charge_method | No label-to-code or conditional-requiredness inference | Require qualified selected mapping or return MISSING | Explicit selected method and bounded validation evidence |
| LCS-STATUS | Status semantics | Conditional | Status supplied | Verify | Exact reviewed selected status contract | resolve_schedule_status | Java A comparison is not a complete status domain | Require qualified selected code or return MISSING | Explicit status and bounded validation evidence |
| LCS-DFF | Deployed configured fields | Conditional | Any DFF change requested | Verify | Selected entity deployment metadata | resolve_dff_context | Storage columns do not define configured semantics | Preserve all unrequested values; obtain requested deployment evidence | Exact context, segment, mandatory and value-set facts |
| LCS-LOOKUP-AUTHORITY | Qualified current read authority | Conditional | Child work has no independently reviewed selected workflow reference contract | Blocked | No callable public lookup route is qualified by this task's source register | resolve_interest_tier | An evidence-envelope shape does not establish an authoritative population source | Obtain the approved current read/export contract before producing satisfied reference evidence | Exact approved route/source, release applicability, current result and cardinality proof |
| LCS-CHOICE-SOURCE | Method/status mapping and enforcement | Conditional | Selected method/status cannot be qualified from reviewed source or approved application contract | Blocked | Full code/display mapping and accepted-domain enforcement remain unqualified | resolve_charge_method | Generic supplied text cannot resolve a missing source contract | Obtain bounded selected choice evidence; stop affected child request meanwhile | Exact selected code, business meaning and application-validation boundary |
| LCS-DFF-DEPLOYMENT | Deployment authority | Conditional | DFF change lacks exact deployed metadata | Blocked | No selected deployment authority has been captured | resolve_dff_context | Storage ownership is not deployed configuration evidence | Preserve unrequested DFFs and stop requested configured change | Selected entity/context/segment/value-set authority |

Root-only non-DFF create/description update uses no child reference resolver. A missing child method/status/reference contract blocks only affected child work. No dependency authorizes creating prerequisite setup. A complete rule graph remains distinct from source-contract completeness and current evidence satisfaction.

An explicit Rate-only or Amount-only column update preserving the existing method does not require a new method selection proof. Preservation does not establish business-label semantics. Stop an ambiguous plain-language request before normalization when its label-to-code or label-to-field conversion lacks qualified mapping evidence; do not invent a conditional method rule absent from the reviewed source.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCS-CHECK-DEPENDENCIES | decision | 20 | resolve_dependency | satisfied->LCS-VERIFY-REFERENCES;missing->LCS-RETURN-MISSING;failed->LCS-HANDLE-ERROR | LCS-VALIDATE-INPUT | stop | After input validation; skip inapplicable root-only dependencies and return missing affected prerequisite evidence |
