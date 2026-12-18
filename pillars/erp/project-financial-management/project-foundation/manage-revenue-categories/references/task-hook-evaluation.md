# Task-local preparation, evaluation and readback

Use `scripts/evaluate_revenue_categories.py` as the Revenue Categories business
mapper/evaluator in the declared workflow. It uses Python's standard library and
local project artifacts only. It never imports framework code, authenticates,
contacts Fusion, creates a Run Book, or approves/submits a load. Core services
retain their own validation, authentication, limits and approval responsibilities.

The agent gathers evidence and runs these steps. Do not ask end users to choose
an evaluation method, prepare evidence, approve internal checks, or provide
technical identifiers that the selected workflows can resolve. Ask only for a
required business decision, an owning approval, or genuinely unavailable input.

## Execution sequence

1. Through the active routed workflow, retain the original business request and
   the selected target/profile. Capture the declared parent and every code page
   through Apps Common / the public REST client; keep disabled and dated rows.
   Store only the task fields needed below, with the actual invocation binding.
2. Inspect existing async downloads first. Obtain the selected baseline and,
   only in explicit template mode, its template through Task Level Export.
   Retrieve the original process log through the owner's documented public
   `get_setup_task_csv_export_result.py --download-log --process-id ...` when
   needed. Never resubmit the export to obtain evidence. Keep original captures
   immutable under project exports and protected baselines.
3. The agent writes the internal request/evidence bindings described below from
   those actual artifacts, computes their SHA-256 values, and runs `prepare`.
   Do not fill in validation statuses, role certifications, process success, or
   synthetic snapshots. A failed capture is a failure, not an empty result.
4. `prepare` validates the whole batch and derives native rows itself. It
   preserves parent/schema bytes and omitted update cells. All-no-op returns
   ALREADY_CONFIGURED without a ZIP; validate-only returns VALIDATED_NO_IMPORT.
   Neither case produces preview input. PREPARED means local preparation only.
5. Run normal Data Loader preflight on the prepared ZIP and let Data Loader
   verify its persisted envelope. Finish authentication through its owner when
   required. Do not invoke Task Hook while owner preflight is incomplete.
6. Invoke public Task Hook `data-load`; retain its actual ready result. Add the
   preflight and Hook result references to the evidence bindings. Refresh the
   declared parent/full code reads before evaluation if stale; this is an agent
   step within the selected read workflow, not a user evidence question.
7. Run `evaluate` on the exact final artifact identified by owner preflight.
   It recomputes the expected rows from the original business request and raw
   sources, checks all reachable task gates, and compares every output cell.
   Only READY_FOR_OWNER_PREVIEW can emit `--preview-input`. Forward that file
   unchanged to public Hook `build-data-load-preview --input-stdin`. Do not write
   `ruleResults` yourself or edit an evaluator result to force success.
8. Use the owner's normal preview, approval, archive-verification and one-time
   submission workflow. The helper output is caller input, never an approval,
   preflight, Hook preview or taskValidationEnvelope. Do not rebuild/re-evaluate
   the approved artifact or refresh its preparation sources after approval.
9. After the owner establishes terminal import completion and the workflow
   reaches independent readback, capture fresh parent/full code responses.
   Run `verify` against the retained evaluation report and its digest from the
   approved preview. It compares requested/defaulted, omitted and every unrelated
   business row plus parent controls. It does not reopen preparation sources or
   rerun approval-time business rules. READBACK_MATCHED is saved-state comparison,
   not a replacement for owner job status or consumer-availability evidence.

Run from this task skill folder. All file arguments below, except project root,
are paths relative to the active project. Use a new output name on each run.
The runtime must support directory-relative open/mkdir and no-follow directory
flags. The helper checks that capability before reading project evidence or
writing outputs and returns transport_or_environment when absent. There is no
path-based fallback or containment waiver. Use a compatible authorized runtime;
do not ask the user to approve an unsafe evidence method or substitute a route.

```bash
python3 scripts/evaluate_revenue_categories.py prepare \
  --project-root <active-project> \
  --request artifacts/<run>/business-request.json \
  --evidence artifacts/<run>/evidence.json \
  --archive artifacts/<run>/native-input.zip \
  --report artifacts/<run>/preparation.json

python3 scripts/evaluate_revenue_categories.py evaluate \
  --project-root <active-project> \
  --request artifacts/<run>/business-request.json \
  --evidence artifacts/<run>/evidence.json \
  --archive artifacts/<run>/final-owner-artifact.zip \
  --report artifacts/<run>/evaluation.json \
  --preview-input artifacts/<run>/hook-input.json

python3 scripts/evaluate_revenue_categories.py verify \
  --project-root <active-project> \
  --evidence artifacts/<run>/post-import-evidence.json \
  --evaluation-report artifacts/<run>/evaluation.json \
  --evaluation-sha256 <evaluationSha256-from-approved-preview> \
  --report artifacts/<run>/readback.json
```

`prepare --dry-run` checks without writing any artifact. The default maximum
lookup age is 900 seconds; the agent can select a documented operational bound
with `--max-read-age-seconds`. This is local evidence freshness, not an input
policy for category dates. Outputs are new private project artifacts; traversal,
symlinks, source overwrite and project/_template are rejected. Keep all raw
captures, protected Loader material and original business data untracked.

## Internal business request

A JSON object contains run_id, operation, intended_use_date and records. Each
record uses exact LookupCode and only the supported non-key fields. Presence
of a property means supplied; absence means omitted. For an explicit update,
clear_fields is an optional per-record list containing unique names from
Description, Tag, StartDateActive, EndDateActive and DisplaySequence. A named
field must be absent or JSON null; any simultaneous value, including blank text,
is a conflict. Null, empty or whitespace-only values without this directive are
ambiguous and block. Never derive clear_fields from blank business-table cells.
For example, {"LookupCode": "CUSTOMER_CODE", "clear_fields": ["Description"]}
removes only Description, preserving all other baseline cells. A supplied zero
DisplaySequence remains zero. Create cannot use a nonempty clear_fields list;
required fields, keys and protected fields cannot be listed. Preview must disclose
the explicit removals, and readback must establish their saved empty state.
Use ISO YYYY-MM-DD and JSON integer sequence values. For validate, include
intended_operation. Include approved_spaced_codes only after the documented
business decision. Do not infer an acknowledgment from import approval.

## Internal evidence bindings

The agent constructs these bindings from actual owner outputs; the user is not
asked to provide them. File references are exactly `{path, sha256}`. Paths are
project-relative; hashes bind the actual bytes, not copied assertions. JSON
with duplicate keys is rejected. No passed, verified, approved, ruleResults or
readiness-override input is accepted.

| Binding | Required facts |
|---|---|
| schema_version / run_id | 1.0 and the original business request's run identifier |
| target | origin, environment, profile, release; selected HTTPS origin, environment name, nonsecret selected-profile identity/fingerprint, and actual compatible target/native release; no credentials or OAuth properties |
| parent | Read capture for the exact parent path, with empty query |
| code_pages | Ordered captures for the exact child collection; query limit 100 and offsets beginning at 0, advancing by actual returned count; terminal hasMore false; no enabled/date filters |
| schema_source | baseline normally, template only when explicitly selected before acquisition |
| baseline | Acquisition binding below for the populated exact-task source |
| template | Same acquisition binding for the selected header-only template; absent in baseline mode |
| preflight | File reference to the actual owner-produced, owner-verified persisted preflight; evaluate only |
| hook_plan | File reference to the public Task Hook data-load result; evaluate only |

A **read capture** has response (file reference to the task-required JSON fields
from the actual response), origin, profile, observed_at (timezone timestamp),
path, query, method GET and the actual public client exit_code. Preserve items,
hasMore and supplied offset/count. Preserve returned links for destination checks;
never remove contradictory metadata. The parent response supplies LookupType,
Meaning, Description, CustomizationLevel, ModuleId and RestAccessSecured. Every
code supplies LookupCode plus all seven supported business fields. Retain
CreatedBy and LastUpdatedBy when returned. Do not derive completeness from a
caller-authored `complete: true` snapshot. Raw pagination establishes it.

An **acquisition binding** has zip, download and process_log file references;
actual process_id, origin and profile; and log_retrieval with process_id,
task_code, origin, profile, output (the process_log reference) and the actual
owner retrieval exit_code, and optionally receipt (a file reference to its public
CLI output). A status-only nonzero log retrieval requires that receipt to bind
the process and actual log output, retain unknown status and exclude other errors.
The download capture must bind the original process and output path; the native
metadata supplies exact task identity. Both the orchestration output and public
result helper ProcessId/StatusCode/Wrote format are accepted. Explicit contrary
task/enclosure evidence is rejected. Originals stay under exports/.
Use the owner's returned evidence and actual invocation binding; do not invent
or relabel a log from another process. Do not confuse an ASM sentinel, request
identifier or task code with a successful process status.

The evaluator reads the process log, including escaped line endings, and checks
terminal package success, environment/release and zero failed/warning counts.
It retains an unknown outer status as accepted_process_evidence when the full
acquisition checks pass. No user waiver or readiness override is needed for
that resolved condition. A ZIP or COMPLETED XML alone cannot establish success.

Bindings are an index of trusted workflow captures, not cryptographic proof of
server origin. The evaluator verifies content, consistency, hashes and mapping;
it cannot establish that fabricated source captures are authentic. The host
must supply genuine outputs from the selected owners. Preflight parsing is
limited to the task-declared binding facts; Data Loader retains envelope
verification and privilege/authentication checks. Successful lookup GETs never
prove write privileges.

## Generated evidence and failures

Every reached node records its source, declared outcome, actual observations
and artifact hashes. Later nodes are not_executed after a blocker. Mapping
receipts compare every child field by digest; the report retains expected saved
business-state hashes for all rows and parent controls. Audit-only differences
are counted separately and remain available in their protected source captures.
Neither audit text equality nor unrelated unknown provenance blocks an absent
code create. Requested updates still require both known authoritative customer
markers; credible seeded or unknown provenance blocks the update. Live and
native-fallback markers use the same interpretable-username check: nonblank
ASCII username syntax beginning with a letter, followed by letters, digits,
dot, underscore, at-sign or hyphen; seeded sentinel, long hexadecimal identities
and migration/marker/unknown text are not customer provenance. Do not trim,
coerce or replace an explicit opaque live value with a favorable export value.
Fallback is considered only when the live property is absent/null or empty and
a reconciled native baseline is already required. This applies to update intent,
including validate-only and no-op requests; absent-code create does not depend
on unrelated row ownership. An omitted
negative saved sequence is preserved.

`evaluate` alone aggregates the actual node results into ordered ruleResults.
Its Hook input contains the original business proposal, final artifact hash,
evaluation report reference and evaluationSha256. Do not edit any of those
files after approval. Preparation, validate-only and no-op do not emit import
ruleResults. On failure, return the concrete blocker and diagnostic evidence;
no preview input is written. Resolve internal capture/format/auth issues through
the selected owners without asking users to approve the evidence method.
Do not force readiness overrides or replace a failure with synthetic results.

Post-import evidence contains only schema_version, run_id, target, parent and
code_pages, with fresh captures from the same selected target/profile. `verify`
uses the evaluationSha256 retained in the approved owner preview and checks
both changed and unrequested business rows. A readback mismatch remains a
verification failure even when the import job reports success. Preserve all
records; no cleanup, rollback, direct REST mutation or automatic replay.

### HTTPS origin matching

The local evaluator compares parsed HTTPS authorities. An omitted port and explicit
port 443 identify the same origin; DNS hostname case is ignored. Explicit nondefault
ports must match the selected origin exactly. This applies to returned links,
read captures, export/log bindings, Run Book, preflight and readback target evidence.
HTTP, userinfo, malformed authorities and different hosts/ports remain rejected.
Only authority comparison is canonicalized: original captures, environment/profile/
release identity, paths, freshness, process bindings, hashes and business values
remain unchanged. Relative links resolve against the selected HTTPS task URL.

### Saved DisplaySequence representation

Fusion read captures may return DisplaySequence as a JSON integer or its exact
base-10 integer string (optional minus sign, no leading zeros except zero,
maximum 18 digits). The saved-state decoder compares these numerically for
baseline reconciliation, no-op detection and independent readback. Null and empty
saved cells retain their existing absent-value semantics. Reject booleans,
fractional values, decimal/exponent/whitespace text and out-of-range values.
This decoding applies only to existing saved-state evidence, including negative
saved sequences. It does not relax customer-input rules: supplied DisplaySequence
still requires a JSON integer and the existing nonnegative input policy. Omitted
update cells remain byte-for-byte equivalent to the native baseline cell; no raw
capture or omitted native value is rewritten to normalize its representation.

Owner export process identifiers may be positive JSON integers or their canonical
positive decimal-text representation. Reconcile them as the exact same numeric
identity across source, download and log-retrieval bindings. Do not alter the raw
owner capture, accept booleans/fractions/zero/sign or whitespace aliases, invent
an identifier, or relax task, target, path, status or process-log checks.

### Data Loader preflight binding

Consume the actual persisted Data Loader schemaVersion 1.0 envelope. Its
preflight.eligible field is a list of sourceName/businessObject objects, never a
boolean. For this task's single native ZIP, require one eligible FSM Setup source
whose sourceName matches the single sourcePaths entry's basename. A bulk category
batch still occupies that one ZIP and does not imply multiple eligible objects.
Require taskRouted and mappingComplete to be true, sourceType FSM, selected
host/environment and archiveSha256 matching the exact evaluated bytes. Extra
owner routing metadata remains owned by Data Loader. Do not rewrite its envelope,
replace the eligible list with a flag, manufacture a fingerprint, or infer approval
from eligibility. Data Loader retains envelope-integrity verification, privilege,
authentication and submission controls; this task checks its declared bindings.
