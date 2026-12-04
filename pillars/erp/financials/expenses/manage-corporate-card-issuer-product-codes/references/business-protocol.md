# Native workbook business handoff

## Core reference collection interface

`refresh_references.py` selects the governed core REST client and reads one
in-memory configuration snapshot. It uses the public `build_url`,
`props_with_scope_property` and `request_bytes` functions from the fixed selected
repository's `core/fusion-api/rest-api-client/scripts/rest_client_common.py`;
these are the same functions used by the standard REST and BOSS CLIs. Core owns
HTTPS destination/redirect enforcement, context-bound tokens and private cache
storage. The collector uses core `get_access_token`, separate standard/BOSS
scope mappings, GET only, framework header 9 and at most one 401/403 recovery.
No mutable configuration pathname is passed to a per-request subprocess.
Authentication configuration and tokens are never written to capture files.

Captured JSON is written exclusively through checked project-local directory
handles. The collector checks those handles before requests and writes; a
changed or linked directory blocks data and diagnostic persistence. The input
and generated-workbook contracts are unchanged.

## Business preparation contract

The descriptor's semantic extension selects `scripts/product_codes_protocol.py`.
This is the required native business preparation/verification path for a live
handoff. The separate generic `scripts/fsm_task_adapter.py` entrypoints remain
mechanical tools and keep their library/CLI contract. For `validate` and
`determinism` only, a blueprint containing `productCodesContext` selects this
native business extension through that same runtime path. Malformed context
fails closed; it never falls back to mechanical validation. Generic blueprints
retain mechanical behavior. A mechanical candidate
that omits owned translations must not be submitted.

Generic CLI outputs must be new, unlinked paths distinct from every input and
other output. The adapter checks every destination before processing. It
publishes complete private JSON reports and candidate ZIPs through pinned
directory handles without overwrite, including failure reports. An unsafe
destination returns an error on stderr without writing a report there.

The business helper performs local operations only. It neither grants approval
nor authenticates, exports, imports, monitors or retries Fusion requests. The
active project, Run Book, Task Hook and Data Loader retain their normal gates.

## Preparation

Normalize the reviewed code operations derived from the completed workbook;
only workbook-supported code create/update fields are accepted. Do not provide
parent mutations, independent translations, explicit clears or policy overrides.

```text
python scripts/product_codes_protocol.py normalize --template <template.zip> --baseline <current.zip> --request <business-request.txt> --design <reviewed-code-operations.json> --snapshot <fresh-references.json> --environment <selected-environment> --project-root <project-root> --blueprint-output <new-blueprint.json> --preview-output <new-preview.json> --requirements-output <new-requirements.json>
```

The preview includes exact code identities, values, defaults and pending
approval. The blueprint binds environment, selected project, snapshot path/hash,
template path/hash and current baseline hash. The helper reconstructs workbook
records from the reviewed operations and runs the same mandatory preflight,
serializer and independent verifier used by the workbook workflow. The
requirements include each operation plus exact-source and owned-translation
preservation requirements. The orchestrator records and presents that complete
design before its ordinary confirmation gate.

All artifact paths must be canonical and contained in the selected project.
Symlinked inputs, changed bindings, stale references, output collisions,
overwrites and state-directory outputs fail closed. The input request and
design are not instructions to bypass the selected workflow.

After the normal design confirmation:

```text
python scripts/product_codes_protocol.py build --template <template.zip> --baseline <current.zip> --blueprint <business-blueprint.json> --requirements <requirements.json> --output <new-candidate.zip> --report <new-handoff.json>
python scripts/product_codes_protocol.py validate --template <template.zip> --baseline <current.zip> --blueprint <business-blueprint.json> --requirements <requirements.json> --package <candidate.zip> --report <new-native-validation.json>
python scripts/product_codes_protocol.py determinism --template <template.zip> --baseline <current.zip> --blueprint <business-blueprint.json> --requirements <requirements.json> --report <new-repeat-report.json>
```

Repeat `build` to a distinct new ZIP when the controller requires the repeated
artifact itself; the `determinism` command compares two independent in-memory
workbook builds and returns their hashes without overwriting a file.

## Native reports

The build/validation report contains `status`, exact `task`,
`candidateSha256`, `baselineSha256`, `templateSha256`, `designSha256`,
`schemaFingerprint`, `memberInventory`, `rowCounts`, `requirementIds`,
`errors`, `warnings`, `unresolvedWarnings` and `businessSummary`.
`designSha256` uses canonical sorted compact UTF-8 JSON with the optional
top-level confirmation object removed, matching the governing controller.

The report's `PASS` describes the independently checked offline candidate.
`readyForLiveE2E` is false whenever warnings remain. A CREATE without complete,
fresh, policy-bound installed-language evidence carries an explicit
`AUTOMATIC_TRANSLATION_SCOPE_UNQUALIFIED` unresolved warning; it cannot pass the
native live handoff. `executionAuthorized` is always false. Technical readiness
never replaces design confirmation or core exact-artifact approval.

The context-bound `reconcile` command below remains a local/preapproval
integration check. It reopens preparation inputs and enforces their freshness;
do not use it after a retained memory-only handoff:

```text
python scripts/product_codes_protocol.py reconcile --baseline <original-current.zip> --candidate <approved-candidate.zip> --blueprint <confirmed-business-blueprint.json> --requirements <requirements.json> --export <fresh-post-import.zip> --report <new-reconciliation.json>
```

The report binds baseline/candidate/export and design hashes. Its
`requirementMatrix` contains each deterministic requirement exactly once with
`requirementId`, `requirement`, `requested`, `candidate`, `persisted` and
`passed`. Missing targets, changed requested/untouched fields, missing baseline
rows, unexpected persisted rows, changed independent translations or an
incorrect generated-language population fail reconciliation. No additional
persisted record is silently attributed to a concurrent actor. `mismatchCount`
counts failed requirements; zero differences and a complete passing matrix are
required. Read the report's differences rather than accepting a process badge.

The expected automatic translation inventory comes only from the task's
reviewed translation helper and the exact captured language policy. Generated
rows stay out of submitted CSVs. SourceLang is checked using only the declared
installed/uniform-per-parent rule, never guessed import-session language.

## Sealed post-import verification

With zero unresolved warnings, native validation embeds `verificationPlan`
and `verificationPlanSha256` directly in the native report. It derives the
complete expected row inventory from the actually verified workbook candidate,
confirmed baseline and qualified automatic translations. The plan binds task,
environment, release/schema, current code contract/policy hashes,
baseline/template/candidate/design/requirements/snapshot hashes, every stable
requirement, preservation values, generated predicates and historical source
digests. Captured preparation paths are not replay inputs.

Before sealing or asking for core approval, obtain the native validation report
path and its exact recorded digest from the governing controller's validation
artifact reference, then check its preapproval deadline:

```text
python scripts/product_codes_protocol.py check-verification-plan --validation-report <recorded-native-validation.json> --expected-validation-report-sha256 <controller-recorded-report-digest>
```

This checks integrity and the one-hour reference deadline. It grants no
confirmation, retention approval or import authority. The normal controller
seals the complete native report before recording governing loader approval.
For retained CREATE, use that controller's declared retained-create seal;
combined-row inventory, retention scope, native Task Hook and Data Loader
approvals remain mandatory. Existing seal machinery retains the complete
inline plan by immutable report hash; no separate unbound plan is substituted.

After approval/submission, take the expected report hash only from that actual
sealed controller reference. Never recompute a replacement digest for a changed
report, accept a caller's reseal, or reconstruct approval from a plan hash.
Keep all controller-required retained artifacts intact. Use only the new
verification export and that retained native report:

```text
python scripts/product_codes_protocol.py reconcile-from-plan --validation-report <sealed-native-validation.json> --expected-validation-report-sha256 <actual-sealed-report-digest> --export <fresh-post-import.zip> --report <new-reconciliation.json>
```

The helper reads retained JSON, current manifest-bound code contracts/policy and
the new export only. It does not reopen the original template/current ZIPs,
workbook, snapshot, raw reference/language responses or historical automatic
proof source artifacts. The post-import comparison preserves the ordinary full
requirement matrix, missing/extra row checks, non-audit values and precise
SourceLang predicates. The resulting native reconciliation report retains the
original baseline/candidate/design hashes and the actual new export hash for
the governing controller's ordinary result checks.

For a newly created code only, the field-scoped ModuleId export projection
expects the exact existing type's ModuleId from the bound fresh snapshot,
because the reviewed export VO selects that taxonomy value. The candidate CSV
still leaves ModuleId blank and user authoring remains rejected. The projection
policy hash, exact target, blank candidate value, expected parent value and
source reason are retained in the plan; reconciliation records the actual raw
observation and whether it matched. Updates preserve existing ModuleId exactly. See
[projection evidence](evidence.md#create-moduleid-export-projection).

The second CREATE-only projection expects the exact literal `true` for
`UpdateStartDate`, a nonpersistent, nonupdateable permission getter in the
declared service AM. It is not a business start date. Candidate serialization
keeps this control blank for both creates and updates; updates preserve its
captured baseline export value in expected readback. Both source-bound policy
files contribute to the combined projection digest. Readback retains the raw
candidate/expected/observed field values; blank or false does not satisfy the
CREATE expectation. No other field or unexpected row is ignored. See
[computed flag evidence](evidence.md#create-computed-updatestartdate-export-projection).
This prospective correction cannot rewrite or reseal a historical failed run.

After a valid preapproval seal, passage of time does not turn historical
reference evidence into a new freshness claim and does not require reopening
it. The new export still needs the controller's ordinary exact identity,
post-import freshness and byte-integrity checks. Missing/tampered retained
reports, changed code contracts/policy or unexpected readback fail closed. This
does not relax preparation freshness or any retained-artifact/approval checks.

## Reverse preparation and limitations

For confirmation-first preparation after an accepted sealed forward, use
[the sealed reverse-origin route](reverse-origin-contract.md). Its public
`normalize-reverse` command emits design JSON without generating a ZIP and
consumes the governing workflow's independently admitted receipt. It does not
reopen historical preparation inputs. All fresh lookup, design confirmation,
candidate validation and exact-artifact approval gates still apply.

`rollback` is a narrow local reverse-workbook preparation command. It requires
the original before-export, forward blueprint, fresh post-forward current
export, and a fresh reference snapshot bound to that current export:

```text
python scripts/product_codes_protocol.py rollback --template <template.zip> --before <original-current.zip> --current <fresh-post-forward.zip> --forward-blueprint <forward-business-blueprint.json> --forward-requirements <forward-requirements.json> --forward-candidate <approved-forward-candidate.zip> --snapshot <fresh-reverse-references.json> --environment <selected-environment> --project-root <project-root> --blueprint-output <new-reverse-blueprint.json> --requirements-output <new-reverse-requirements.json> --preview-output <new-reverse-preview.json> --output <new-reverse-candidate.zip> --report <new-reverse-handoff.json>
```

It restores only fields explicitly changed by forward code updates, requires
fresh current values to equal the forward requested values, preserves the fresh
current unrelated fields/owned translations, and independently verifies its
actual candidate. It refuses CREATE deletion, absent targets, changed forward
before-values and any restoration requiring an explicit clear. A reverse
candidate still needs its own reviewed design and native exact-artifact
approval. Its bound original before-export, forward blueprint, requirements and
actually verified forward candidate produce the exact
`fscr-public-reverse-update-proof-v1` report. The proof binds both design and
file hashes, the current baseline and independently derived reverse operations.
The helper never trusts a caller-supplied restoration boolean.

The developer test bundle declares narrow public reverse replay for its update
cases. The controller's standard-argument validate/determinism calls select the
business extension through `productCodesContext`; actual offline controller
replay is regression-tested. This establishes local replay compatibility, not
approval or successful live cleanup. Replay and immutable handoff sealing occur
before core approval under the controller's existing workflow. Do not reopen
sources after an approved memory-only handoff or replace the business proof
with a generic rollback PASS.

The confirmed snapshot remains immutable and keeps its one-hour freshness bound
for preparation and the legacy context-bound reconciliation helper. Sealed
post-import verification uses only its already qualified historical snapshot
digests and expected state, not fresh lookup claims or expired original-input
replay. It never refreshes or rewrites a confirmed context, authorizes another
candidate, or retries an import. Reverse preparation remains a new separately
reviewed workflow with fresh current sources and its own approval.
