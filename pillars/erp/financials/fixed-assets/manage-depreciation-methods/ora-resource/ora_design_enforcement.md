# Design Enforcement

Before mutation, require exact identity, compatible method design, complete
applicable evidence, current schema, and parent/Data Loader gates. Propose only
confirmed changes; exclude verified no-ops. One blocked method stops the batch.
Import mappings and lookup contracts belong to ora_reference_lookups.md.

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| DEPM-DESIGN.001 | A definition would be updated | Blocker | | Existing-method updates are outside this create-only pass | Stop before lookup/packaging without an eligibility claim; preserve existing records | No automatic change of action or identity |
| DEPM-DESIGN.002 | Existing definition is selected | Blocker | resolve_existing_depreciation_method | Evidence is partial, an explicitly requested Enabled/Disabled state is unresolved, or requested parent values differ | Show Existing-Identical, Existing-Different, or Comparison-Incomplete with exact business differences; apply Disabled State Verification in ora_defaulting_rules.md to an omitted state choice | No silent reuse/update |
| DEPM-DESIGN.003 | Table, Flat-rate, or Formula is selected | Blocker | resolve_method_child_configuration | Children are incomplete, mapped to a different parent, or unsupported by the current import metadata | Resolve all applicable child fields and ownership before design approval | No guessed CSV members or endpoints |
| DEPM-DESIGN.004 | Depreciation Basis Rule is supplied | Blocker | resolve_depreciable_basis_rule | Method type is not Flat-rate or label is not a fixed choice; for an applicable import the exact selected-label serialization is unresolved | Validate the Flat-only label locally, then require its proven import mapping before packaging | No automatic substitution, numeric-ID guessing, or UI option-token mapping |
| DEPM-DESIGN.005 | Request includes book/category assignment of an annuity method | Blocker | | This method-definition task is being asked to certify or change feature opt-in, book options, calendars, or category assignments | Return the assignment requirement to the owning Manage Asset Books / Manage Asset Categories workflow; method definition does not certify assignment readiness | No implicit book lookup, opt-in, assignment or book update |
| DEPM-DESIGN.006 | Annuity option is enabled | Blocker | | Method Type is not Formula | The annuity method option requires Formula. Validate the actual target-supported basis/formula combination. | No silent conversion to Formula |
| DEPM-DESIGN.007 | Formula creation is proposed | Blocker | resolve_method_formula_design | Internal representations cannot be resolved from the approved business formula by the maintained profile or an eligible exact bundle, or current target mappings conflict | FSCR prepares supported expressions internally. Report unsupported conversion as a framework gap; never request customer-authored parsed expressions or JSON. Evaluate supplied/requested examples locally and verify stored representations after import. No separate Fusion calculation-test receipt or invented parsing API | No unsupported expression generation, unapproved depreciation runs or business-formula rewriting |
| DEPM-DESIGN.008 | A table schedule is proposed | Blocker | | Duplicate or missing required rate coordinates, unconfirmed rate units, or incompatible intended prorate-period structure | Confirm the complete approved schedule and intended calendar compatibility. A partial first fiscal year can extend the number of fiscal-year rows beyond the nominal whole-year life. | No invented rates or forced sum-to-one rule |
| DEPM-DESIGN.009 | Calculated is selected | Blocker | | Straight-Line Method is not fixed Yes, an override is offered, or the package requires invented FA_RATES rows | Keep Straight-Line Method fixed Yes and serialize StlMethodFlag as YES; reject an explicit No. Calculated rates are derived from life; FA_RATES is not the straight-line rate store | No flag override or synthetic rate matrix |
| DEPM-DESIGN.011 | An FSM package is proposed | Blocker | | Fresh same-task metadata, exact field mapping, parent/child keys, a maintained rates/flags serialization policy, or required artifact approval is missing | Use the parent/shared export and core Data Loader contracts. The maintained Annuity `Y`/`N` create policy satisfies its flag encoding; do not add a separate live verification or donor requirement. Database definitions do not establish an import schema | No database DML or direct BOSS mutation |
| DEPM-DESIGN.012 | An artifact is being prepared or validated | Blocker | resolve_method_export_metadata | CSV header bytes/BOM, metadata task/batch mapping, or member-specific types differ from the reviewed same-task contract | Use the current CSV Member Contract and XML Attribute Types from ora_reference_lookups.md; align by field name rather than XML-list position | No header reordering, BOM insertion, or metadata reconstruction |
| DEPM-DESIGN.013 | Flat or formula child rows are present | Blocker | resolve_method_child_configuration | Child keys are unqualified, use the other subtype's prefix, or do not match one approved parent identity | Preserve the exact qualified parent triple for the applicable child; table rate-service keys are unqualified | No inferred IDs or cross-method donor joins |
| DEPM-DESIGN.014 | Table-rate rows are present | Blocker | resolve_method_child_configuration | Matrix rows are put in ORA_FA_TABLE_DEPRECIATION_RATE.csv, or a rate-service row has a different approved parent or method-type/period count | Put header values in the table member and matrix values in ORA_FA_DEPRECIATION_RATE_SERVICE.csv; validate supplied RateSourceRule and ProratePeriodsPerYear consistently with its header | No invented matrix layout |
| DEPM-DESIGN.015 | A creation package is requested | Blocker | | A MarkForDelete value would request deletion, or a requested method is populated into every overlapping subtype header | Keep each method in its confirmed subtype batch and only approved changes in scope | No implicit delete, duplicate subtype row, or complete-baseline re-import |
| DEPM-DESIGN.016 | An immutable ZIP is supplied for validation | Blocker | resolve_method_export_metadata | Validation would modify, regenerate, normalize, or default the supplied archive | Validate the supplied bytes and report exact findings; any proposed repair is a separately reviewed artifact | No in-place mutation |
| DEPM-DESIGN.017 | New-definition readiness or immutable create-ZIP validation | Blocker | resolve_method_flexfield_design | Configured required DFF values are missing, supplied values are invalid/unverified, header and rate contexts are mixed, or serialized values differ from the reviewed map | Complete Method DFF Resolution before design/package readiness. NO_CONFIGURED_DFF with blank fields is not a blocker | No guessed context, invented required value, flexfield deployment or value-set change |

## Straight-Line Control by Method Type

Calculated fixes Straight-Line Method to Yes. Flat-rate and Formula
fix it to No. Match these disabled UI controls: do not ask for an override,
accept a conflicting choice, or silently replace an explicit incompatible value.
Table defaults to No and permits an explicit Yes or No because its UI control
is enabled. Apply the verified serialization profile in ora_reference_lookups.md.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_existing_depreciation_method | Create or exact-match verification | Exact identity, existing parent state, any explicitly requested Enabled/Disabled state, completeness | ora_reference_lookups.md |
| resolve_method_child_configuration | Child configuration applies | Complete rate/formula inventory and serialization mapping | ora_reference_lookups.md |
| resolve_depreciable_basis_rule | Flat-rate rule name supplied | Exact packaged fixed display label; import serialization is checked through resolve_method_export_metadata | ora_reference_lookups.md |
| resolve_depreciable_basis_rule_import_value | Selected Flat rule would be imported | Fixed Flat-Method Basis Rules mapping in ora_reference_lookups.md; report explicit target conflicts | ora_reference_lookups.md |
| resolve_method_formula_design | Formula create | Approved business expression and maintained preparation result, or eligible exact bundle; internal source/profile provenance | ora_reference_lookups.md |
| resolve_formula_calculation | Formula calculation examples supplied or testing requested | Per-example confirmed inputs, expected rates where supplied and local-check results | ora_reference_lookups.md |
| resolve_method_flexfield_design | Every new definition and immutable create-ZIP validation | Batch-current DFF resolution, per-owner required-field maps and validated values, or NO_CONFIGURED_DFF | ora_reference_lookups.md |
| resolve_method_export_metadata | Package design, immutable artifact validation, export shape discovery | Exact member/header/type/keys/batch/encoding and metadata identity | ora_reference_lookups.md |

## Customer-Facing Preview Rules

Use the same business labels in input, reference, design, final artifact and
post-import previews. Show each applicable business field as a separate row,
with its value, business source/default and review result. Present Yes/No
choices as Yes or No and rates in the customer's stated units.

Show Method Code, Description, Method Type, Calculation Basis, Reference Data
Set, useful life, applicable method options, requested rates and displayed
formula. Show Additional Information using configured DFF business prompts.
Keep the Flat Depreciable Basis Rule name visible; its numeric ID is internal.
For requested Formula tests, also show the sample inputs and expected/calculated
rate as a separate Local calculation result. Never label it Fusion-tested.

Remove fields marked `Internal: Yes` and prose describing their values,
derivation, omissions or validation exceptions before rendering any preview.
Keep numeric IDs, set codes, normalized month counts, parent join keys, CSV
members/headers, XML/batch details, endpoint names, actual/parsed formula
expressions and audit fields internal unless diagnostics are requested.

Show one summary: `Technical validation: Passed` or `Technical validation:
Unresolved`. Do not list optional technical fields left blank, raw mapping
failures, source-specification history or empty-DFF status codes. Report an
unresolved check using the affected business request and next action; retain
the detailed findings and exceptions in project validation records.

Keep the target, requested operation, reviewed ZIP/hash and request/process
identifiers visible where needed for approval or tracking. Preserve the parent
preview and Data Loader approval gates.

## DFF Artifact and Readback Checks

Validate the final package against the reviewed per-owner DFF field maps.
A resolved NO_CONFIGURED_DFF scope stays blank on create and does not block
readiness. Require fresh parent verification of every approved header and
rate-row context/value before completion; apply the preview rules above.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.ENFORCE_DESIGN | decision | 50 | design_enforcement | pass->DEPM.IMPORT_GATE;blocked->DEPM.HANDLE_DESIGN | DEPM.SELECT_PACKAGE_SOURCE | stop | Current package source selected; enforce every applicable method/design policy. |
