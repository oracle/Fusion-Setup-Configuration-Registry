# Learning Assignment delivery status

Assessment: 13 November 2026, current worktree. requirements: implementation requirement version 7,
Manage Learning Assignment Profiles.
This is a component-level delivery assessment, not a claim that the complete requirements
or every target scenario is accepted. Existing requirements additions were retained;
the native hierarchy route is retained, and Person/FILE/Directs/Org/User Groups can be
combined within one profile under the mixed-audience contract.

## Fixed or implemented within the stated scope

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.

The [guided intake guard](friendly-intake.md#retain-and-check-the-complete-audience)
retains multiple entries and mixed methods, including when the host supports only
single-choice questions. Add another / Edit or remove / Done is part of the
conversation state, and connected preparation requires completion plus complete
native bindings. Proposal selection checks the original live draft so later edits
cannot silently reuse an earlier audience. Missing-answer batching keeps learning
family separate from title text, reuses known answers and avoids duplicate pending
questions. Aggregate outcome wording separates confirmed creation and learner
successes from unresolved audience coverage and search checks.

These are local guard and scripted conversation tests, not a measured live host
optimization or mixed-audience Fusion acceptance. The host must record actual
user answers and invoke the documented helpers. Existing Core checks, target
readiness, native audience validation and immutable approval remain authoritative.

Existing [Worker assignment filtered lists](worker-filtered-list-contract.md) now
support exact name/native number selection, backend selection-access assessment
from current exact-user SCIM roles and the reviewed JAZN chain or an attributable
security-owner audit, current object/subscriber/active validation, retained native
dynamic single/mixed criteria, exact Core capture and complete learner-union
checks. The workbook exposes the choice and List name/List number inputs.
Advance population and future Continuous outcomes remain unverified; current
target metadata and normal Core approval remain mandatory.
Learning UI access is not required. Role-based assessments retain unverified
effective-grant/deployment warnings; custom/unmapped roles require current audit
evidence. Offline tests do not establish the target user's current permissions.

Existing [Analysis report criteria](analysis-report-qualification.md) now support exact name or full catalog-path input restricted to the configured folder, native single/mixed creation, capture and processing readback. Catalog access does not establish execution rights or advance learner counts. Strict population preview retains its separate provider gate; no live report-profile acceptance is claimed.

Existing [User Group audiences](user-group-contract.md) now support exact
name/number selection, title/number/available participant count, complete processed
membership, profile-level nonempty validation and private-manager checks. Single/mixed native source
preparation, current reference review, exact Core capture and initial learner-union
readback are connected. Once/Continuous retain the group ID/number rather than
serializing current people. Missing groups return their Learning Audience / Manage
User Groups dependency, with no creation fallback. Synthetic regression evidence
does not establish target deployment, a live group-profile load or future cycles.

| Area | Current behavior and evidence |
| --- | --- |
| Previously working Directs/Org creates | Ordinary single native hierarchy creates can reach the Core proposal/capture route using a fresh scoped manager reference. They no longer require an unavailable advance-population reader. No count/roster is invented. The warning and partial requirements status survive exact proposal selection. See released-create-compatibility.md. |
| Intake and identity | Plain-language follow-ups for unresolved learner/manager identity; supplied IDs/email/numbers and verified matches are reused. Ambiguity, no-match and failed lookup remain distinct. Assignment Name is user-provided. No extra approval for routine defaults or native expansion. |
| LAP-01 workbook/CSV intake | Business Profiles/Audience and optional Processing/Renewal sheets, source-row provenance, blank/date handling, unreadable-cell findings and cross-sheet validation are implemented and locally tested. Unsupported extraction formats require the host's readable-content capability. |
| LAP-02 precedence and provenance | Explicit user > resolved identity > selected learning > tenant > delivered observations; product-context date, origin tracking and stale inherited-field cleanup. Explicit conflicts remain visible. Missing optional/default readers do not invalidate already supplied supported choices. |
| LAP-03 assignment matrix and scalar rules | [Events](event-create-contract.md) support Required/Voluntary Once creates with specific Required deadlines (source and local regressions; live acceptance pending). Course/Path/Self-Paced, Required/Voluntary and Once/Continuous remain supported in the released audience shapes. Name/start, notes, date ordering, due-duration bounds, conditional minimum days and inapplicable-field checks are implemented. Generated fields and cancellation/record-operation controls on create are rejected. |
| Profile cancellation through Data Loader | Active administrator Once/Continuous cancellation uses one root PATCH under Core's capture, preview and single approval. Current reason eligibility, Withdrawn/Incomplete, history preservation or explicit exclusion, full assignment/history readback and no-replay recovery are implemented with synthetic Core workbook/ZIP regressions. Current root registration and successful import/product readback remain mandatory; live tenant cancellation acceptance is unverified. See [cancellation workflow](../learning-assignment-profiles/references/data-loader-cancel.md). |
| Mixed native audiences | One-profile Person/FILE/Directs/Org composition, retained per-source observations, exact whole-population Core capture and combined native learner-union readback are implemented. Overlap remains native; counts are not added as an expected roster. Source and local tests support the adapter; live mixed acceptance remains pending. See mixed-audience-contract.md. |
| Event title discovery | Assignment-owned exact-title Core GET, complete bounded pagination, explicit duplicate selection and independent Events finder/item verification are implemented and locally tested. Current Describe/read access and Event eligibility remain mandatory; live title-query acceptance is pending. See event-title-lookup.md. |
| LAP-04 Person/file preparation | Existing exact scoped identity owner, multiple-Person source construction/readback, readable roster normalization and retained FILE baseline/capture/readback remain available. Errors are not dropped and no hierarchy is flattened into a file. |
| LAP-06 configuration preparation | All three structured renewal groups, independent validity/prior-completion settings, current choices/native-schema binding, calendar/nonoverlap checks, Core-capture comparison and saved-setting reconciliation are implemented. This establishes configuration preparation, not future renewal fulfillment. |
| LAP-07 proposal and batch safeguards | Versioned proposals, exact independent subsets, duplicate-intent disposition, source integrity and separate loads for repeated recipient keys/items remain. Same-item processing barriers are retained because runtime/source evidence supports them. |
| Core/approval boundaries | Actual task-plan readiness and all task rules, native schema/LOVs, privileges, duplicates, immutable capture and one contextual Core preview approval remain mandatory. Native hierarchy compatibility is a declared route, not a readiness waiver. |

## Partially implemented or verified only within a boundary

| Area | Remaining limit |
| --- | --- |
| Directs/Org requirements audience compliance | Native expansion plus complete post-processing reconciliation is restored. The advance eligible count/list and independent hierarchy roster are not verified. Strict requirements or explicit advance-count requests remain blocked without the reader. Historical live acceptance is voluntary Once course: five Directs and 27 Org records, not every matrix combination. |
| Effective automatic defaults | Selected-item validity/renewal inheritance is connected through the declared Core reader, proposal origins, refresh checks, configuration capture and saved-setting reconciliation; see profile-item-defaults.md. Source-grounded and offline-tested; live inherited-create acceptance remains unverified. Tenant/contextual business-rule defaults still need a declared reader. UI labels and server fallback values are not substitutes. |
| Renewal/validity acceptance | Recorded current-metadata preparation checks cover 42 synthetic configurations. Some source-backed live saved-setting behavior is documented. Neither local tests nor matching settings establish all future cycles, dates or fulfillment for every family. |
| Multi-format intake | XLSX/CSV are parsed by the bundled helpers. Other readable formats depend on host extraction with retained findings; arbitrary protected/unreadable binaries are not supported by the workbook parser. |
| LAP-08 processing/readback | Existing monitoring, receipt-bound follow-ups and complete learner checks remain. Creates now include a separate profile-index ESS job after verified creation, disclosed in the combined preview; it does not require a learner-processing job ID. See [profile search indexing](profile-search-indexing.md). Continuous future membership changes, future renewals, actual index success and search visibility require separate actual evidence; loader success is not business completion. |

- Processing Frequency now uses profile-processing-frequency.md for current choices, Default origin, Core capture and saved-value checks. Source-backed/offline-tested; live persistence and actual future cadence remain unverified.

Evaluate As is now connected for Continuous through profile-evaluate-as.md: secured V2 candidate/ID checks, verified current-user default, context-bound proposal/capture and saved-value checks. Source-backed and offline-tested; live evaluator-specific persistence/processing remain unverified.

## Still blocked when selected

- Strict pre-submit dynamic audience evaluation: a source-discovered worker-list
  preview exists, but full extraction, unique-person counts, manager
  assignment/person equivalence and effective Learning/Evaluate As permissions
  are not qualified as a connected provider. Its public-security fallback and
  assignment count must not be presented as the required secured person count.
- Learning filtered-list audiences now use [their connected native contract](learning-filtered-list-contract.md). Current target acceptance remains unverified; strict advance-population evaluation still needs its secured provider. Analysis reports retain their separate contract and strict BI provider requirement.
- Exact scheduling, prerequisite waivers, initial-status
  overrides and optional DFF children: missing selected owner adapters,
  privilege/applicability checks or native linkage/readback remain named blockers.
  Omitted optional settings do not block ordinary creates.
- Lifecycle mutations and native Learning Records: retain their separate
  incomplete execution/baseline/template contracts. Empty/root-only migration
  staging is not restored as an ordinary assignment profile.
- Target incidents: apply the canonical [incident and requalification policy](target-incident-requalification.md).
  Historical ORA_ERROR/missing learner outcomes are unverified results, not an
  indefinite family-wide ban. Applicable unresolved incidents hold affected
  submissions; verified matching deployment permits one isolated post-fix
  verification through normal checks and Core approval. Complete learner readback
  releases only the tested scope. Compatibility never authorizes load replay.

## Validation and acceptance limits

Related Materials Direct REST support was removed on 20 November 2026,
including optional intake choices, workbook fields, proposal integration and
the upload/access adapters. Historical attachment checks do not establish a
currently supported execution route. Profile lifecycle helpers are independent
of attachment operations.

The 11 November guided-intake optimization adds 20 local journey tests covering
single-choice and multiple-type selection, repeated reports, editing/removal,
manager inclusion, explicit completion, exact native coverage, stale owner-request
correlation, current target context, question batching and aggregate outcome text.
The full Learning Assignment suite ran 388 tests: 386 passed and two existing
optional ESS checks skipped because `jsonschema` is unavailable. An independent
synthetic walkthrough retained two reports and a corrected individual in one
profile and rejected the tested stale-request and changed-target cases. These
checks do not establish live Fusion acceptance, actual host prompt adherence or
measured latency/token savings.

The 11 November analysis-report update passed 357 tests out of 359; two existing
optional-dependency tests were skipped. The Profiles registry recompiles and plans
ready without overrides. The regenerated intake workbook was visually checked,
with input sheets, styles, panes and validations preserved. These are local
checks, not live report-profile acceptance.

The 10 November local Learning Assignment suite has 309 tests: 307 passed and two
existing ESS follow-up tests skipped because optional jsonschema is unavailable
in the test interpreter. The 19 new group tests cover lookup, missing-dependency
routing, count display, private rights, nonempty mixed populations, exact capture,
readback, membership drift and 14 administrator type/frequency/family subcases.
The intake workbook was regenerated from its source schema and visually checked;
unrelated values, formatting, panes and native validation were preserved.

Earlier coverage includes six released
hierarchy regression methods with 24 hierarchy/type/frequency/family subcases and
ten mixed-audience methods with 12 assignment/type/frequency/family subcases. Tests cover
proposal selection and native source building, disclosure, strict evidence,
fresh manager binding, stale/denied/empty previews and unrelated configuration
blockers. Mixed-audience regressions add all-four-method composition, overlap,
multiple FILEs, exact capture, current per-source observations, strict evidence,
static-union checks and incomplete/partial learner outcomes. Existing tests exercise the actual Core task
resolver, registry compiler, strict readiness and complete business readback.
`git diff --check` passes.

No fresh Fusion load was submitted for this repair. Runtime use still requires
current target checks and exact Core preview approval. Existing successful live
runs corroborate the native route; they do not prove a fresh environment's
privileges or the entire requirements. Pending assignment creation is a separate task.
