# Payables lookup REST policy

Scope: AP_MANAGE_PAYABLES_LOOKUPS, Financials / Payables.
Code updates are unsupported and stop at intake before current-context resolution.
For supported operations, the task enforces policy using current configuration resolved
under the reference rules. New types use the separately selected customer User-type policy.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Supported operation, identity and business effect | Reject every code-update request before live operations; otherwise keep exact identity and require absence for new types or the selected existing parent |
| 2 | Configuration policy | Apply the rule for the actual requested change |
| 3 | Preview | Show current type values for type updates, requested changes, defaults and intended business effect |
| 4 | Approval and verification | Bind approval to the exact REST request and verify through a fresh GET |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Code update in any view or category | Error | | Lookup-code update is requested | Return CODE_UPDATE_UNSUPPORTED before authentication, live reads, preview or approval; receipts, approvals and optional flags cannot enable it | No REST, Core, FSM, create/upsert or category-switch workaround |
| Code create in resolved view 200 | Error | resolve_payables_lookup_parent_context | Direct lookup REST code creation is selected | Use references/fsm-code-create.md through core.data-loader for task validation, immutable approval and FSM submission | No REST-first attempt, alternate lookup API, direct Shared import, upsert, or fallback when FSM is blocked |
| View-200 code create under a verified existing parent | Error | resolve_payables_lookup_parent_context | Preparation requires an exported parent row solely because the parent is omitted from the export, or requires parent REST despite sufficient current export evidence | Continue code-only FSM package preparation with the resolved parent context. Include only code/translation data and metadata required by the selected task format. For FSM CSV, retain every CSV member and its exact headers from the current task package; keep parent and parent-translation files header-only when submitting no parent rows. Do not delete those files, recreate or synthesize the parent, or copy an unrelated parent row | Yes, prepare a candidate through the declared FSM preparation workflow; preparation is not CSV validation or import approval |
| Code-only FSM package validation | Error | | CSV field semantics, parent binding, set/language context, audit/blank treatment or treatment of omitted parent CSV members is unresolved | Qualify the candidate against the current task specification and Core Data Loader before approval. Report the exact missing contract if blocked; export omission alone does not prove importer-required parent inclusion | No guessed CSV mappings, arbitrary metadata changes, assumption that XML support proves CSV support, or Data Loader bypass |
| Evidence is used for package validation or saved-value verification | Error | | Evidence fails the exact composite match rules in ora_reference_lookups.md | Resolve correctly bound evidence before accepting it; another view's code cannot satisfy the selected parent's checks. Export-first parent resolution does not waive fresh post-import saved-value verification | No cross-view substitution or acceptance based on type name alone |
| Generic type create | Error | resolve_payables_lookup_type_absence | Exact pair exists or absence/visibility evidence is incomplete | Require complete current absence for the explicitly requested view, including 200 | No implicit upsert, fallback or view substitution |
| Generic type create | Error | resolve_payables_lookup_module | Module ownership is unresolved or not Payables; requested CustomizationLevel is not U | Use the exact validated Payables module and customer User configuration; this is selected task scope, not an Oracle schema prohibition | No guessed module, seeded-type authoring or security relaxation |
| Code create | Error | resolve_payables_lookup_parent_context | Parent configuration is not exact U or E | Use an eligible existing parent; view-200 code absence checks are excluded by the task policy | No assumed User level or unapproved payload changes |
| ModuleId change | Error | resolve_payables_lookup_type_read_context | Configuration is not U | Retain the existing value or select an eligible change; a changed ModuleId requires authoritative current module validation | No policy bypass |
| Type update | Error | resolve_payables_lookup_resource | Identity, configuration, security or unrelated values are changed | Keep a minimal type body and preserve the existing resource | No rename, reparent or technical-field override |
| Code create outside view 200 | Error | resolve_payables_lookup_resource | Requested code already exists, or visibility is insufficient to check | Report the conflict and obtain revised intent | No automatic conversion to update |
| Mutation | Error | | Exact environment/resource/body approval is missing or stale | Present the reviewed request before the write | No automatic replay |

CSV member preservation follows Oracle's
[Export and Import CSV File Packages guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html):
retain even empty CSV files with their heading row. This packaging rule does not
establish code-field defaults, audit/blank semantics or import success.

Code field and date validation applies to creation only. For view-200 code creation,
follow the [code absence policy](../SKILL.md#view-200-code-absence-checks).
Do not add an absence lookup, proof request or absence gate. An FSM create import
may match an existing row; that importer behavior does not enable intentional code
updates or permit relabeling a known existing-row edit as create.
For a ModuleId update, retain an authoritative evidence reference bound to the exact new ID;
do not guess a module from an application label. A schema permitting a field does not waive business policy.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_payables_lookup_type_absence | Generic type create | Complete exact absence and current query provenance | ora_reference_lookups.md |
| resolve_payables_lookup_module | Generic type create | Exact module and owning application evidence | ora_reference_lookups.md |
| resolve_payables_lookup_parent_context | Existing-parent or configuration-sensitive effect | Exact current parent context from the source selected by the reference rules | ora_reference_lookups.md |
| resolve_payables_lookup_type_read_context | REST parent context required by the reference rules | Exact existing parent configuration and applicable REST links | ora_reference_lookups.md |
| resolve_payables_lookup_resource | Type-update values or create collision check outside view 200 | Exact applicable resource identity and required current fields | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DESIGN | step | 50 | design_enforcement | satisfied->APLKP.GATE;blocked->APLKP.ERROR | APLKP.DEFAULTS | stop | Evaluate business policy for the selected REST effect or view-200 FSM package preflight; code-only preparation is not import readiness |
