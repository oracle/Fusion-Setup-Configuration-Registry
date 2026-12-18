---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-journal-line-rules"
name: "Manage Journal Line Rules Setup Task Guidance"
description: "Browse, retrieve, prepare, create, update, delete, and verify Subledger Accounting Journal Line Rules (JLR), their Conditions and server-generated accounting-attribute source assignments. Not Account Rules, event-class Accounting Attributes assignments, journal transactions, or JERS assignment maintenance."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_JOURNAL_LINE_RULE"
task_name: "Manage Journal Line Rules"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingJournalLineRules"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.4.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "requested_operation"
  - "journal_line_rule_definition_or_search"
  - "setup_data_artifacts"
  - "target_fusion_environment"
  - "execution_approval"
outputs:
  - "validated_journal_line_rule_definition"
  - "journal_line_rule_search_results"
  - "data_loader_artifact_or_preview"
  - "operation_result"
  - "verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.lookups"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-journal-line-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-journal-line-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Reads target REST and Data Loader metadata."
  - "Mutates JLR only through core.data-loader with its exact-artifact approval gates."
  - "JLR changes can reset child sources and invalidate dependent journal entry rule sets."
required_privileges:
  - "Read access to selected Fusion resources and registered accountingJournalLineRules metadata."
  - "Operation-specific JLR and Data Loader permissions for an approved mutation."
---

# Manage Journal Line Rules

## Purpose and routing

Maintain Subledger Accounting Journal Line Rule definitions under Accounting
Transformation, using read-only Fusion REST for discovery and verification and
`core.data-loader` for every mutation. The REST resource is
`/fscmRestApi/resources/11.13.18.05/accountingJournalLineRules`; the normalized
Data Loader business object is `accountingJournalLineRules`, not the URL.

| Intent | Route |
|---|---|
| Browse/search/retrieve JLR or its accounting attributes | Bounded GET, or complete pagination when the request needs all records, exact identity or absence |
| Prepare/create a JLR | Validate parent definition and server-generated child expectations; use the core sample/preview route |
| Update header, Conditions or an existing child source | Exact-state GET, operation-specific design checks, then core Data Loader |
| Delete a JLR | Exact parent, known protections and backend-enforced usage/lock checks; no prerequisite unavailable JERS REST or automatic dependency cleanup |
| Add/delete a JLR accounting-attribute child | Unsupported REST operation; children are generated by the parent service |
| Change an event-class source/default | Route to Manage Accounting Attributes, not the JLR child |
| Maintain account derivation priorities | Route to Manage Account Rules |
| Assign JLR to JERS, activate JERS, or run Create Accounting | Separate setup/business task; do not perform here |

An unqualified create/configure request follows core Data Loader's safe sample
workflow. Creating this skill is never authorization to create Fusion data.
Do not force exports or FSM import merely because catalog CSV support is Y.

## Authoring status and evidence limits

This package provides source-grounded CRUD rules and explicit read-and-defer
contracts for evidence not exposed by the reviewed REST services. The user
approved JLR backend enforcement of unavailable mode capabilities, specialized
source/Conditions eligibility and target validity/enablement of seed-mapped or
explicitly supplied technical lookup codes. Standard labels, including MPA class,
can resolve through the packaged catalog when live code catalogs are confirmed
unavailable. These are named, disclosed checks, not passed prechecks.
Unknown/custom labels still need a resolvable lookup or an explicit technical code.
Known incompatibility, failed supported reads, ambiguous identity, missing
technical inputs and unsupported operations/loader mappings still block.

Current user policy excludes Offset insertion and limits explicit balance choices
to Actual/Encumbrance. It intentionally omits the UI Business flow hiding check.
See design enforcement for operation scope; do not rewrite existing values or
waive the remaining PRIOR_ENTRY restrictions.

The compiled graph must be ready without an override before task preparation.
Any newly incomplete resolver or Markdown/registry drift still stops planning.
Graph readiness is not Data Loader readiness or proof of live CRUD acceptance.

**Neither unavailable JERS REST nor omitted BalanceType is an authoring blocker.**
Per developer instruction, JLR REST owns usage/lock enforcement until
`accountingJournalEntryRuleSets` is available; do not require that precheck.
BalanceType is optional in user input and may remain absent for the documented
backend defaulting. Live describe marks it inputRequired=true; omission has not
been POST-tested. Verify the current loader preserves omission and stop on any
backend rejection instead of inventing a value. RoundingClassCode defaults to
the same resolved or explicitly supplied AccountingClassCode in the payload.

The selected BO name is user-supplied. The 2026-09-26 read-only environment
review inspected live parent/child describe, 100 parent samples and their 1,441
expanded children, Conditions, the complete 116-attribute catalog, scoped
event-class assignments and source membership. Parent sampling was bounded;
it does not establish global absence or uniqueness. Child PATCH only, opaque
keys, nullable Boolean fields and insert-only MPA behavior were confirmed by
metadata/GET, not mutation. See the reference resource's Live Contract Evidence.

The six published XLA lookup types were visible but their code lists were empty.
Source item 404s have a supported exact-collection/expanded-membership fallback.
Follow both normal links and REST v9 @context.links with complete pagination.
Data Loader registration, child mappings, null/omission conversion and end-to-end
loads remain unverified; check them for the actual requested operation. No
Fusion mutation ran. Historical observations must be rechecked for the selected
target and must not be presented as current validation.

Local validation uses the native FSCR manifest schema and the resource compiler
and planner. The lookup helper translates labels and enforces its narrow
selection guards; it is not a complete business-rule engine. The generic Codex
frontmatter schema is not the FSCR manifest schema. Report actual validation
results and blocked checks separately; no Data Loader smoke-test or new/changed
Conditions acceptance claim follows from graph/GET validation.

## Core Data Loader artifact contract for 26D

Use the installed `core.data-loader` file-based preflight and approval workflow.
Read `core/data-loader/SKILL.md`, `core/data-loader/task-hook/SKILL.md`, and
`core/data-loader/references/task-rule-registry-execution.md` before loading.

Core must first finish source conversion, mapping and validation, persist the
final immutable upload archive and its preflight envelope, and verify
`taskRouted: true`, `mappingComplete: true` and the matching archive SHA-256.
Then invoke Task Hook's `data-load` with the selected task context, exact task
name and positive sequence. Evaluate its returned graph against records read
from that exact prepared archive, using verified live field and key mappings.
Compare every action, identity, value, omission and parent/child relationship
with the validated request; proposed rows alone are not artifact evidence.

Return ordered `ruleResults` through `build-data-load-preview`, with
`finalData.archiveSha256` identifying the inspected archive. Display core's
official preview and follow its contextual approval policy, including only its
explicit same-request exceptions. After approval, use Task Hook's
`approve-data-load-preview` and `verify-approved-data-load-archive`; persist the
returned `taskValidationEnvelope` unchanged. Submit using the retained preflight
and verified task envelope through core's `--approved-preflight-envelope`,
`--task-validation-envelope` and `--approve-upload` interface.

Keep archives and internal preflight/preview/approval artifacts in the selected
project's permitted directories under core's storage and redaction rules.
Never handcraft or modify an envelope or perform task-local submission.
A changed source, mapping, target, task context or archive invalidates the
pending validation/approval and requires fresh preflight and Task Hook checks.
After approval, submit the retained exact archive without reopening original
sources, regenerating payloads or repeating live validation. Retain confirmed
request receipts and follow core's recovery and transient-artifact cleanup rules.

## Runtime workflow and preflight

Apply diagnostic redaction throughout this workflow as required by the owning
[error-handling contract](ora-resource/ora_error_handling.md); never retain
credentials, tokens, authorization headers or sensitive response payloads.

1. Load the repository's
   `core/data-loader/references/task-rule-registry-execution.md`
   in full, this manifest, the task registry and its current execution plan.
   Stop on incomplete readiness or known Markdown/registry drift.
2. Classify intent, preserve supplied values, and resolve only needed context.
   Application is mandatory for mutations. An omitted event class may be
   resolved to the application's sole class only after exhaustive current-target
   evidence; never replace an invalid explicit class.
3. Read the six owning resources below. Use the core authentication/REST services
   with `REST-Framework-Version: 9`. No direct REST writes, private OAuth client,
   direct SQL/DML, UI automation, or custom loader executor.
   Retain available identity/eligibility evidence and explicitly list approved
   backend-enforced checks. Never represent a deferred check as validated.
   For new/changed lookup-coded fields, use the packaged resolver contract in
   reference lookups, retaining live/seed/supplied provenance. No internal source-code access is required or permitted by this runtime fallback.
4. For mutation/sample work, read the current `core/data-loader/SKILL.md`.
   Pass offering Fusion Accounting Hub, functional area Accounting Transformation,
   task Manage Journal Line Rules, code `XLA_MANAGE_JOURNAL_LINE_RULE`, and BO
   `accountingJournalLineRules`. Obtain its current editable sample,
   attribute-details and key-fields workbooks together.
5. Prepare only supported live-template columns/actions. The child REST
   accessor is `AccountingAttributesAssignments`; do not assume it is a
   separately registered BO or its loader discriminator. If the registration
   lacks child PATCH or a usable key, block that requested operation.
6. After core prepares and retains the immutable final ZIP/preflight, invoke
   Task Hook data-load and validate the exact archive records using current
   mappings and this task's business rules. Reconcile all actions, identities,
   parent/child links, values, defaults and null/omission semantics with intent.
   Return ordered ruleResults and finalData.archiveSha256 through
   build-data-load-preview. Unsupported layout, linkage or ordering blocks.
7. Display core's official preview and follow its contextual approval contract.
   Then obtain Task Hook approval and verified archive envelope, persist that
   returned envelope unchanged and submit through core's approved preflight.
   Submit the retained exact archive; do not regenerate or revalidate it after
   approval. Changed source, mapping, target, task context or archive requires
   fresh preflight, Task Hook validation and approval.
8. After accepted initiation, return core's complete prescribed report and
   Request ID immediately. No polling, JLR GET or success claim in that request.
9. On a later explicit status/verification request, require core's matching
   terminal-success receipt for the exact artifact, environment, BO and operation.
   Then verify semantic JLR state. Failed, partial or uncertain results require
   reconciliation, not automatic replay, cleanup or compensation.

For a new JLR followed by custom child mappings, use parent-first staging.
Parent creation generates the child set; after a later successful-load check,
retrieve that set and prepare a separate child PATCH artifact and approval.
Do not nest child POST rows, invent absent children, or assume an unverified
single-archive parent/child PATCH ordering is atomic.

## Identity and payload boundaries

For parent POST, accept Name, AccountingLineCode, either, or neither. Derive
only omitted values through resolve_jlr_create_naming in
[reference lookups](ora-resource/ora_reference_lookups.md) and the
[create naming procedure](ora-resource/ora_defaulting_rules.md#create-naming-procedure)
before final required-field validation. Generate event class + accounting class
+ side + JLR, without application text, and advance collision suffixes. Show generated
values in the protected core preflight/preview artifacts without a separate naming
question. Preserve explicit values; do not generate Description or an accounting
class, rename an existing rule, or apply Account Rules' application-only identity
scope to JLR. Exact GET/PATCH/DELETE and core Data Loader approval are unchanged.

The parent entity key includes ApplicationId, AmbContextCode, EventClassCode,
AccountingLineTypeCode, AccountingLineCode and EntityCode. The parent-child
association uses the first five, **not EntityCode**; a child adds
AccountingAttributeCode. Follow returned complete self/canonical links and opaque
navigation keys. Never invent a numeric surrogate or copy the Accounting
Attributes assignment-ID/attribute-code URL pattern into JLR.

At the REST boundary:

- Parent ApplicationId, EventClassCode, AccountingLineCode and BalanceType are
  insert-only. EntityCode is derived/read-only; AccountingLineTypeCode is
  read-only and defaults from the backend user profile, not a writable C field.
  Only customer-owned C mutations are in scope; do not convert S to C.
- MultiperiodOptionFlag is insert-only in the reviewed live contract;
  do not promise PATCH just because a field is exposed.
- TransactionCOAId, GlTransferModeCode, CrossLedgerBalancingFlag,
  ObjectVersionNumber and AmbContextCode are hidden. Do not send them as ordinary
  REST body fields. Loader-only key values require current registered mappings.
- Child identity fields and EventClassDefaultFlag are insert-only.
  SourceApplicationId, SourceTypeCode, SourceCode and SourceOriginCode are the
  source fields available for update, subject to eligibility/parent protection.
  Under effective parent BusinessMethodCode=PRIOR_ENTRY, design enforcement
  blocks child PATCH for ENTERED_CURRENCY_CODE, EXCHANGE_RATE,
  EXCHANGE_RATE_TYPE, EXCHANGE_DATE, PARTY_ID and PARTY_SITE_ID, including clear
  and origin-only updates. This does not prohibit reads or unrelated parent edits.
- Normalize Boolean values semantically. Use loader Y/N only when the live
  column expects it; Y/N is not the REST JSON Boolean type.
- Distinguish absent, explicit null, blank and false. A blank spreadsheet cell
  must not accidentally clear a field. Use the registered null/omission encoding.

The precise required/writable/default checks belong to the canonical tables,
not an alternate inline payload validator.

## Critical differences from Accounting Attributes and Account Rules

`EventClassDefaultFlag` is a server-created child inheritance marker, not
event-class `DefaultFlag`. Do not apply the “first new source becomes default”
policy here, send DefaultFlag on a child, or PATCH EventClassDefaultFlag. The
marker also does not prove that the child's current source is the upstream
default; compare the complete source tuple to the actual event-class assignment.
Overriding an eligible existing child source is distinct from changing the
event-class default assignment.

For new or changed Conditions source operands only, use sources from the
owning JLR application or application `602`.
Restrict lookup and fallback searches to that scope; reject any other supplied
source application even when it contains a matching source. Do not offer a
cross-application choice or use the Account Rules `(APPNAME,"S","S")`
condition qualifier. Existing event-membership, datatype, source-kind, formula
origin and unchanged-PATCH rules still apply. Child accounting-attribute
source-assignment resolution is unchanged by this Conditions-only restriction.

`Conditions` is one transient parent scalar, not Account Rules' prioritized
detail conditions. Omission preserves it; explicit null/blank clears existing
conditions. Clearing requires explicit intent and a loader mapping that preserves
that distinction. Preserve unchanged expressions verbatim. The Conditions contract
retains the 200-predicate limit and uses JLR rule type L and event-class context. Resolve ordinary operands and require
complete classified advanced tokens; unexposed specialized eligibility and
target parser acceptance are backend-enforced under the approved policy. Do not
copy AR-wide formula/source scope or imply that GET proves new-expression
acceptance. Read the Conditions source contract in reference lookups.

Changing BusinessMethodCode across the PRIOR_ENTRY boundary clears all child
source tuples and recalculates assignments. SAME_ENTRY to PRIOR_ENTRY can also
remove dependent line account-rule assignments. Multiperiod class activation can
add child rows. Do not combine these header changes with child source overrides
in one unverified load; preview all side effects, stage and reread where supported.
Do not silently reset conflicting user choices to whatever the server accepts.

JLR changes, including Conditions-only changes, can invalidate JERS. Absence of
the JERS REST service alone does not block PATCH/DELETE/deactivation, nor prove
the rule unused/unlocked. Report checks as backend-enforced and honor actual
JLR failures. Disclose potential SAME_ENTRY-to-PRIOR_ENTRY line-account-rule
removal in the preview even when affected rows cannot be enumerated. Do not
automatically complete, compile, activate, detach or repair downstream JERS.

## Archive-record and verification contract

For a new or changed named child source, use resolve_jlr_assignment_source in
reference lookups. It selects the dedicated accountingSourcesLOV finder
findJournalLineRuleAccountingAttributeSources with the owning application,
event class and existing accounting attribute. A unique exact Name supplies the
returned source application/type/code/origin and JLR-context eligibility; do not
ask for a technical formula code merely because accountingSetupSources has no
ordinary-source match. Preserve the existing upstream-tuple, datatype, ownership
and PRIOR_ENTRY checks. Do not reuse the generic Accounting Attributes finder.

For formulas, inspect_jlr_formula_definition uses accountingFormulas only for
requested metadata or supplemental identity diagnosis. A complete eligible JLR
finder tuple is sufficient without a second definition lookup; a definition alone
does not prove assignment eligibility. Keep Conditions on their own resolver.

After core preflight, reconcile semantic intent with the exact retained
archive records and current verified mappings before Task Hook preview:

- One intended operation per exact parent or parent/attribute identity; reject
  duplicate/conflicting, extra, missing or wrong-component rows.
- Match registered action, discriminator, full keys and parent linkage. Preserve
  long identifiers as text. Loader-only surrogates must not leak into REST bodies.
- For a changed named source, reconcile the prepared archive tuple with the exact-name
  JLR finder receipt, its owning attribute context and complete pagination. A
  structural loader pass cannot replace this name-to-code evidence. Retain any
  verified supplemental formula identity conflict as a blocker.
- Reject unsupported child POST/DELETE, insert-only changes and hidden payload
  fields. Retain omitted PATCH values and exact source-tuple provenance.
- Recheck PRIOR_ENTRY protected child rows against current parent state and the
  prepared archive records, including source-origin-only and null/clear changes.
- Compare generated/deferred defaults, Conditions including clear-vs-omit, source changes,
  expected server-generated children and disclosed downstream effects.
- Reconcile prepared archive Name, AccountingLineCode and Description against the naming
  receipt. Repeat effective length, generated-code
  format, scope and batch-reservation checks; omitted Description stays absent or
  blank. A mismatch or newly occupied generated candidate requires correction
  and a fresh core preflight and Task Hook validation and approval; never modify a retained archive.
- Unknown keys, null encoding, ordering or archive-record mismatches block preview.
  Correct through core preparation and a fresh preflight and Task Hook validation; never fabricate
  a Task Hook envelope or require pre-approval generated DAT/ZIP readback.

After matching terminal load success, verify parent identity and requested
values, server-derived BalanceType/ownership/entity, Conditions and complete relevant child state.
Check unchanged PATCH fields too. Confirm automatic source resets/additions
against the preview; unexpected changes are failures, not permission to fix.
DELETE requires successful complete-scope absence evidence; a failed GET,
400/403 or truncated scan is not absence. Report loader completion, semantic
verification and unproved downstream/UI behavior separately.

## Task-local resources

Read owning tables in this order; run only operation-applicable rules:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)

For mapped header labels, the reference resource invokes the read-only
[lookup helper](scripts/resolve_lookup_code.py) and
[packaged English lookup catalog](assets/jlr-lookup-catalog.json).
These implement the lookup contract only; authentication, live discovery,
payload preparation, approval and execution stay with core. Do not read the
whole catalog into context or ask a user for a code already resolved by the helper.

For Merge Matching Lines (MergeDuplicateCode), accept natural phrases such as
“Merge All Matching Lines”, “Merge No Matching Line” and “Merge Debit or Credit
Lines” through the field-specific phrase contract in reference lookups. Preserve
the three choices and normal catalog/conflict checks; do not demand an exact UI
label when the intended choice is unambiguous under that contract.

The current task registry and runtime plan must agree with the owning resources.
A ready plan does not prove business predicates, deployed REST behavior, Data
Loader acceptance or UI parity. Validate operation-specific behavior separately.

Run the maintained offline lookup regressions from the repository root:

```text
python -m unittest discover -s pillars/erp/fusion-accounting-hub/accounting-transformation/noship/offline-tests/manage-journal-line-rules -p "test_*.py"
```

The task-local `noship/tests/test_noship_suite.py` wrapper runs the same suite.
These tests validate the executable lookup helper and its packaged catalog;
they do not prove live Data Loader registration, mutation acceptance or Fusion
verification. Actual Data Loader integration coverage remains separate.

## Evidence limits

The packaged catalog translates labels to codes; it does not establish current
target enablement or eligibility. Historical read-only observations in reference
lookups do not prove write acceptance. Recheck the selected target through the
core runtime workflow and preserve each explicitly disclosed backend-enforced
check. Internal source-code access is not a runtime prerequisite.

## Examples

- “List Journal Line Rules for application DEMO_SUBLEDGER.”
- “Prepare a debit JLR for the application's only event class, using the
  Receivable accounting class; show the validated preview.”
- “Change the source of Entered Amount on this existing JLR.”
- “Clear this JLR's conditions; leave its sources unchanged.”
- “Can this JLR be deleted without changing any JERS?”

Use the parent functional-area skill for sequencing. Preserve its project/artifact
and token-usage conventions; core Data Loader's report/state contract takes
precedence during loader execution.
