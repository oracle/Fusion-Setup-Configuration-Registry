# Native Project Priority maintenance

Select this contract for an explicit native package or native maintenance request
under PJF_PROJECT_PRIORITY_CODE. Ordinary single and bulk creates, sparse
standard edits, parent text edits, and lookup-code DFF use the task's Standard
Lookup workflow. Native input packages contain standard fields only.

Use the task's offline scripts/prepare_priority_request.py to prepare the
selected operation. Supported native requests include explicit FSM standard code
maintenance, qualified optional-field clears, a native parent Description
clear, and a separately authorized update_lookup_security. A security
change preserves all code values and other parent fields. Verify the selected
channel and language before planning. Use the existing service-default
language restriction and require the applicable qualified contract for clears.

Prepare using --source, --baseline, --snapshot, --project-root,
--environment, --output, --allow-provisional-fsm and either
--schema-from-baseline or an explicitly selected --template. Use
--parent-schema for parent-only native maintenance. Acquire original input
through Task Level Export and keep native files in the active project's
exports directory. Confirm complete, reconciled before-state and preserve all
omitted cells. An exact repeat produces no ZIP or write.

Use the public Data Loader and Task Hook workflow for the exact immutable ZIP,
artifact and active task context. Verify the ready task-rule plan, native
source and preparation contract, then present one native approval. Verify
terminal import status and independently read or export the exact business
values and preservation baseline. Record separate export, FSM and Data Loader
identities and reconcile uncertain outcomes before proposing any correction.

## Package and handoff checks

Require the original FND_APP_STANDARD_LOOKUP.csv,
ORA_FND_APP_STANDARD_LOOKUP_CODE.csv and ASM_SETUP_CSV_METADATA.xml members,
with exact headers, selected task, environment, release and LookupWS scope.
Use the preparer's documented member-order and ASM checks. Copy the selected
source's original metadata bytes. For a code create, emit only absent codes
and keep audit fields Fusion-managed. Update starts from each exact current
customer row and preserves every unspecified cell. Code changes preserve
parent bytes. A parent-only package has a header-only child member. Preserve
null, empty, zero and Y/N distinctions and the selected source's fingerprint.

Delegate the same immutable archive to Data Loader and the Task Hook. Run the
native branch of the task rules using the exact context and sequence. Retain the
Data Loader preflight and pass the verified Task Hook envelope through the
documented submission workflow. After submission, record row errors and the
FSM ProcessLog when applicable. Check saved customer values, omitted fields,
unrelated rows and fixed parent controls with same-target reads. A security
write requires a separately approved access change and its own verification.

## Native acquisition evidence

### Schema-source selection

| Selected mode | Required sources | Evidence and result |
|---|---|---|
| Baseline schema, normal FSM preparation | Fresh exact-task populated data export acquired through Task Level Export's data workflow, plus independent complete same-target Apps Common state | Require the ordinary successful owner outcome or the corroborating evidence below for eligible standard customer-code creates and explicit non-key updates, including qualified clears. Retain process/target/task binding and original ZIP hash. Use --schema-from-baseline with --baseline. Validate exactly one EXPORT and TASK_CSV_SERVICE metadata value, unique nonblank environment/release, exact schema and completed ASM. Reconcile the existing extensible parent and complete codes before using the original baseline ASM and parent bytes |
| Explicit header-only template | Fresh exact-task header-only template and independently acquired populated baseline, plus complete Apps Common state | Use --template with --baseline; require successful owner outcomes for both sources, subject only to the bounded explicit template-status exception below. Match target/release and preserve the template ASM |
| Source mode or artifact changes | New proposal with selected mode, original process identities, source hashes and current references | Invalidate prior preview/approval and re-evaluate all applicable checks. Never silently switch mode in response to an unresolved export |

The populated baseline supplies native schema and preservation state, never
requested business values or inferred defaults. A manual counterpart comparison
export cannot supply it. Codex retains acquisition evidence from the public owner
separately from the offline preparer's schema_source fingerprint. An unused
template retains its observed outcome and is outside the baseline-mode inputs.
Failed or incomplete baseline acquisition blocks both modes. An unknown
populated outcome blocks template mode. In baseline-schema mode it requires the
corroborating evidence below and an eligible customer-code operation.

| Observation | Interpretation | Required handling |
|---|---|---|
| Owner exit zero and recognized successful resolved status; exact native validation also passes | Acquisition prerequisite satisfied for that bound artifact | Retain binding, raw and resolved status, actual provenance and artifact hash; continue remaining task and Loader checks |
| Raw result StatusCode absent but owner resolves a successful outcome | Raw absence and owner resolution are different evidence | Retain both and the owner's actual resolution provenance; never invent StatusSource |
| Required source has ProcessCompletedFlag true, result rows absent, downloaded ASM COMPLETED, owner status unknown or exit nonzero | Completed acquisition process with unresolved owner outcome; not a proven failed or successful FSM import | Stop native preparation/import readiness for this proposal. Reconcile only the original bound process through Task Level Export's public result workflow |
| Result remains unresolved after supported same-process reconciliation | Export owner status remains unknown | Apply the corroborating evidence rule for an eligible populated baseline, or the explicit template-status exception for a qualifying template. Otherwise stop and report the missing evidence. Keep the original process and exporter |
| User explicitly requests continued use of the specific completed template despite its missing result status | A narrowly scoped task-rule exception may permit native processing; the exporter outcome remains unresolved | Apply the bounded exception below through the public Data Loader workflow. Preserve unknown/nonzero evidence and mark only the affected acquisition check overridden; never report exporter success |
| Owner reports failure or incomplete process | Actual owner result remains authoritative | Preserve the reported result and use its documented log/status recovery; no task-local outcome override |

Native validation independently requires exactly one ASM ProcessStatus=COMPLETED
in the populated baseline and any selected template. Artifact validation is separate
from acquisition evidence. Keep server export ProcessId separate from ASM
placeholder identifiers and from any later Data Loader/FSM import identifiers.
Use get_setup_task_csv_export_result.py with the known process, template-only
mode for templates and an output under the original bound project directory.
Use setup-data mode for a populated baseline. A CLI exit zero records retrieval
success and cannot establish the owner status. The offline preparer's
acquisition_outcome is limited to local preparation. Use only the public owner
workflows for export and status reconciliation.

### Corroborating evidence for a populated customer-code baseline

Apply this acquisition path only to a standard customer-code create or an
explicit non-key customer-code update, including clears allowed by the
customer-code rows in Native customer-code and parent Description clear
contracts. The request must use service-default language and
--schema-from-baseline without DFF intent. Template mode, parent operations,
and requests with DFF intent or a non-default language retain their existing
acquisition requirements and execution holds. An unqualified clear remains blocked.

1. Retain the original fresh Task Level Export setup-data result and FileContent
   ZIP for the exact task, project and configured target. Use the public Task
   Level Export result workflow to reconcile that same export ProcessId and
   retrieve its ProcessLog. Require zero exit codes for the original export and
   the reconciliation, successful retrieval of the ZIP and log,
   ProcessCompletedFlag true, exactly zero result rows at reconciliation, and
   owner status unknown due to the missing result row. Stop if any owner evidence
   reports failure, timeout, a conflicting result, or an incomplete process.
2. Require the ProcessLog retrieved from that same bound process to identify the
   target environment and release and unambiguously report terminal success of
   the underlying ESS request and Application Standard Lookup export. Require
   one successfully processed lookup business object, zero failed or warned
   objects, and zero failed or warned rows. The log's processed row count must
   equal the total data rows in the ZIP's parent and code CSVs, excluding
   headers. Missing, conflicting or ambiguous status, counts or binding stop
   the request. The ESS request ID and export ProcessId are separate.
3. Apply the existing exact-task, environment, release, archive and schema
   checks to the original hashed ZIP. Use the named Apps Common lookups to
   acquire a fresh independent same-target parent and complete code snapshot.
   After the owner and log checks above pass, run the documented provisional
   preparer against those exact inputs. Its existing native validation must
   succeed, including the exact extensible parent, complete identity set and
   managed-field reconciliation for every code. A mismatch or incomplete read
   stops preparation. For an update, verify each exact eligible customer identity
   and the requested non-key delta against current state, including merged date
   validation. For each changed clear, verify its field-specific native contract.
   Inspect the resulting package for changed rows only, exact preservation of
   omitted cells, and unchanged parent and ASM bytes.
4. After all checks pass, record the acquisition as accepted on corroborating
   evidence in the proposal and Task Hook evidence. Retain the actual exporter
   status as unknown, the completion flag and result count, the task, project,
   environment and release bindings, the export and ESS IDs, ZIP/log hashes,
   log and archive row counts, capture time and reconciliation result. Evaluate
   the normal Task Hook checks and approval for the exact immutable archive
   before Data Loader submission. A change to the source, target or reference
   state requires revalidation and any affected approvals.

### Bounded template-status exception

The public Data Loader task-rule workflow permits an explicit user waiver; see
core/data-loader/references/task-rule-registry-execution.md. This task recognizes
that workflow only for native_acquisition.template.owner_status when all of the
following facts are verified: the original bound template process completed,
its result status is absent rather than an explicit failure, its FileContent
ZIP passes every exact-task/environment/release/scope/schema check, and an
independently acquired populated baseline has a successful owner outcome and
passes reconciliation with complete current reference reads. Retain the exact
template hash, process identity, original owner exit/status and the user's
specific waiver reason. The waiver neither resolves nor repairs the exporter.

Do not solicit a general waiver as routine recovery. Honor an existing explicit
instruction only for its identical artifact, target and scope. A changed artifact
or target needs a new decision. Failed/incomplete exports, invalid artifacts,
missing execution owners, policy-prohibited writes and other failed checks do
not qualify for this exception. Held REST effects and unqualified native clears do not qualify for this exception.

Use the documented Data Loader Task Hook preview with literal
allowReadinessOverride: true only after that explicit waiver. Evaluate all checks;
record the owning reference resource as overridden with the original finding
and exact waiver reason, while retaining successful results for its other
checks. Dependent design/execution gates consume this qualified exception and
must not demand separate waivers for the same missing template status. Keep the
original issue visible in the owner's immutable preview and normal submission
approval; a task-rule waiver does not authorize upload/import. Without a qualified
exception the normal stop remains in force. Runtime must not edit these rules,
fabricate a successful node outcome, skip validation or replay an old approval.

Data Loader Task Hook evaluates the final immutable archive and the retained
native source evidence before approval. The same complete lookup snapshot proves absent create
identities or exact customer update identities and detects Meaning conflicts.
Creation never becomes an implicit update. Explicit native updates merge only
requested non-key values into reconciled native rows. Parent-only operations
emit the changed fixed parent and a header-only child member; code operations
preserve the native parent. Exclude no-op rows, and emit no package for a fully
satisfied request. No deletion, key replacement or unrequested child replay.


## Native customer-code and parent Description clear contracts

| Scope | Business fields | Native representation | Authority and conditions | Required verification |
|---|---|---|---|---|
| Existing customer code under the fixed standard lookup | Description, Tag, StartDateActive, EndDateActive, DisplaySequence | Empty cell in the existing ORA_FND_APP_STANDARD_LOOKUP_CODE.csv column for an explicitly requested null delta | The task service delegates to the migration helper's task CSV transform, which selects setupHub XmlCSVAMImpl and CSVXmlTransform. The active transform marks root and accessor view objects for explicit XML null output before writing XML. Require the original same-task LookupWS ASM with ProcessStatus COMPLETED from a baseline qualified under Native acquisition evidence, exact native field/type lists and reconciled complete current customer state; use no foreign-importer sentinel | After terminal native import independently read each exact record and complete collection; verify requested values are empty and every omitted field, unrelated record and fixed parent is preserved |
| Already-empty supported optional | Any of the five code fields above or fixed parent Description, represented as empty text or null in complete current state | No write for that field. If no other delta remains, emit no ZIP | Normalize only the comparison copy and retain the original native cell | Confirm complete matching state |
| Fixed extensible Project Priority parent | Description only, supplied as explicit null in update_lookup_type | Empty cell in the existing FND_APP_STANDARD_LOOKUP.Description column; copy all other reconciled parent cells and retain a header-only child member | Exact same-task LookupWS schema and original ASM required. Root explicit-null CSV/XML conversion and saved native import behavior qualified on release 11.13.27.01.0. Require writable nullable parent metadata, complete current state, normal acquisition and Data Loader approval; this contract does not cover Meaning, security, DFF or other scopes | Independently verify Description empty, all unrequested parent controls and every pre-existing code preserved; disclose concurrent changes and incomplete preservation checks |
| Unqualified scope | DFF segments or fields outside the separate customer-code and parent allowlists | No inferred native clear representation | Retain the relevant execution hold; an arbitrary column, sentinel or nullable describe attribute does not qualify a native import contract | Return the exact missing contract without dispatch |

On update, copy each omitted field from the independently reconciled native row
and write DisplaySequence zero as zero. On create, optional empty inputs follow
the create presence rules in the native request builder. The task-specific CSV/XML
conversion establishes the preparation mapping. Independent readback establishes
the saved result for the target release.

# Deployed DFF workflow
