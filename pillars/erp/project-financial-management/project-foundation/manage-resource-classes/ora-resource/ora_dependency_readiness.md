# Resource Class Dependency Readiness

## Dependency Rules

A spread-only request does not depend on changing expenditure rows, material references or other defaults. Require current baseline, exact spread identity/date shape, explicit current-eligibility ownership and verified native update contract. With no qualified caller date, spread current eligibility is deferred to native FSM and not claimed verified. A separate additive seeded-class request requires the four owning reference packages and resolver below; no spread change or lookup is needed. Material changes, existing child changes/removals remain outside scope. Registry readiness certifies preparation/approval handoff only.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFRC.BASELINE | Current target schema and seeded defaults | Yes | Every change | Verify | Authoritative completed native task artifacts | inspect_resource_class_artifacts | Update must preserve current state and use the target schema | Refresh missing/stale artifacts through the owning export workflow | Exact parent/child baseline and schema |
| PJFRC.SPREAD | Exact spread identity and eligibility owner | Conditional | Requested spread-curve change | Verify identity/date shape; native eligibility pending if caller date absent | Complete authorized owning Spread Curves task export; existing native FSM resolver | inspect_resource_class_spread_curve_artifact | New selection must resolve uniquely; native SpreadCurvePVO enforces SYSDATE eligibility | Retain supplied qualified date and reject invalid values; with no caller date disclose deferred_to_fusion, never guess a clock | Exact curve name/code, dates and explicit eligibility ownership |
| PJFRC.ADD | Additive seeded-class reference eligibility | Conditional | One new seeded-class/unit pair | Verify | Four complete native owning exports and current Resource Classes baseline | resolve_expenditure_association | Resolve active implemented unit, organization date identity, exact transaction set and class-appropriate type membership | Hold any missing/ambiguous reference; no default/COMMON substitution or master creation | One resolved child and complete reference qualifiers |
| PJFRC.SCOPE | Disjoint operation boundary | Yes | Every request | Verify | Request shape compared with complete native baseline | inspect_resource_class_artifacts | Spread helper supports one to four unique seeded-class assignments; additive helper supports exactly one association | Reject duplicate classes, mixed shapes, material changes, existing-pair update/remove and unrequested parent changes; any invalid batch entry blocks preparation | Requested parent Name changes/no-ops in one batch or one additive seeded-class child |
| PJFRC.NATIVE | Native preserving keyed update | Yes | Automated import | Verify | Complete current owning-task export and selected-class proposal | inspect_resource_class_artifacts | Submit each changed spread parent/all its unchanged children in one ZIP; exclude no-op groups; alternatively one additive parent group; preserve metadata | Hold missing child, changed key, extra changed cell or altered metadata; all-no-op means no artifact/import; no clear/delete/replace | Exact parent/child preserving comparison plus selected delta; native group outcomes may be partial |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied for preparation | Schema, exact references/date shape, explicit eligibility ownership, applicable usage and native contract checked; native eligibility may remain pending | Validation and immutable preview preparation only; no completion claim |
| Blocked | Missing, ambiguous, stale, failed or unresolved dependency | No import, UI initialization or prerequisite creation |
| Downstream | Planning resources, RBS, budget or forecast use | Separate task after verified configuration; this task does not update transaction/planning assignments |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFRC.DEFAULTS;blocked->PJFRC.ERROR | PJFRC.REFERENCES | stop | Require only selected spread or additive seeded-class dependencies plus complete preserving native contract |
