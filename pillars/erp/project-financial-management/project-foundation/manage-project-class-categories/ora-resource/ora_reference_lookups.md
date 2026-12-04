# Project Class Category Reference Lookups

The owning runbook/export workflow obtains complete fresh native template and populated exports for the selected target. These rules inspect prepared artifacts; the owning core services make external calls. A failed, partial or stale read never proves absence. Read/export-only requests use the owning export capability without running a create plan.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_project_class_category_artifacts | Create preparation and preservation readback | Exact target/task, completed current template/data export receipts, category/code names and requested dates | Bind PJF_MANAGE_CLASS_CATEGORIES and target; validate ZIP safety, unchanged metadata, all five CSV headers, widths and parent keys. Exact category name must be absent across the complete export, including other ObjectType values. Retain every baseline row and parse all accounting-source ranges | Confirmed new identity, schema/digests, baseline and accounting-source ranges | Missing/incomplete export blocks. Existing name holds create; duplicate names are conflicts; no upsert |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_project_class_code_sets | Each requested code/set | Exact requested SetCode values and selected target | GET /fscmRestApi/resources/11.13.18.05/setIdSetsLOV?onlyData=true&limit=500 through core.fusion-api.rest-api-client | SetCode, SetName, Description and pagination | Follow every page; exact code resolves to one distinct set. Reuse complete collection for all codes. Do not demand a SetId from this LOV or infer an enabled/effective-date field it does not expose | Canonical SetCode and SetName with current membership receipt; importer resolves internal SetId | Zero, conflicting matches, missing fields or failed/incomplete pages block; never create a set or substitute another code |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Baseline | A template establishes schema only; completed populated data establishes absence and preservation expectations |
| Freshness | Recheck target/task/name absence and references before immutable preview. Target/reference/current-state changes invalidate approval |
| Seeded sets | A reference-data-set migration export can omit seeded sets; use the complete set LOV for eligibility instead of treating that omission as absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.ARTIFACTS | step | 20 | reference_lookup | verified->PJFCC.SETS;issues->PJFCC.ERROR | PJFCC.INPUT | stop | Inspect native artifacts through inspect_project_class_category_artifacts |
| PJFCC.SETS | step | 30 | reference_lookup | resolved->PJFCC.DEPENDENCIES;issues->PJFCC.ERROR | PJFCC.ARTIFACTS | stop | Resolve every requested set through resolve_project_class_code_sets |
