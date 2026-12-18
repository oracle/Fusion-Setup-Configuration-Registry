# Recommendation operation boundaries

Supported profile creation is released through Core Data Loader under the parent
delivery contract. Local assessment is followed by current target checks, Core
validation, immutable preview, exact-load approval and verified execution.
Conditional operations remain blocked until their specific contracts pass;
individual withdrawal remains planning only. Live withdrawal is unsupported and deferred;
the direct REST execution route has been removed. No developer or browser fallback
is available. A future Data Loader route requires separate qualification.

| Business operation | Scope and required contract |
|---|---|
| Create specific-resource profile | Existing resources, matching category, explicit audience, applicable defaults and qualified Core Data Loader mapping |
| Create automatic-resource profile | Recommenders plus resource types, type-appropriate audiences and six independently applicable matching controls |
| Create objective profile | Objective/work-system selections; feature, service and audience prerequisites require confirmation |
| Validate creation proposal | Profile-unit atomicity, supplied/defaulted/omitted values, unique references, eligibility and current source provenance |
| Observe processing of newly created profiles | Retain normal reconciliation waits and supported Core status/error reads; no extra ESS submission is declared. Report persistence, processing and bounded REST results separately |
| Withdraw individual recommendation | Unsupported for live execution; local planning and historical result assessment only. Do not authenticate or submit a withdrawal. |
| Update profile | Bounded single-profile metadata and separate audience, specific Learning Items resources or automatic Learning Items recommenders through the [maintenance contract](profile-maintenance.md); other updates remain candidate-only |
| Cancel or delete profile | Excluded from this delivery scope |
| Direct recommendation import or historical status loading | Excluded |
| Enrollment/completion changes or creating missing prerequisite objects | Excluded |
| Global settings, lookup, privilege, schedule or search-configuration changes | Excluded |

Prior bounded technical mappings do not enable excluded business operations.

## Creation text limits

Name (`recommendationProfileTitle`), Summary (`recommendationDescription`) and
Recommendation Comments (`recommendationComments`) each have a 250-character
creation maximum in the request schema and local preparation validator. Summary
and Comments remain optional; supplied values must be nonblank and must pass
the existing loader-delimiter checks. Accepted text is preserved, including
spaces; overlength text is rejected before proposal preparation, never truncated.
Local validation counts Unicode code points (Python `len` and JSON Schema
`maxLength`), not bytes or visible grapheme clusters.

These creation limits follow the FaaS4 administrator creation UI observed in
Chrome on 22 November 2026 for bug 40335150: Name was valid at 250 and invalid at
251 ASCII characters; Summary and Comments retained 250 when 251 were entered
and announced that the maximum was exceeded. This observation establishes UI
limits, not REST/model capacity or the UI's Unicode-counting rule. The separate
[maintenance contract](profile-maintenance.md) retains its existing limits;
the creation-only schema condition and validator do not narrow updates.

[Exact withdrawal target resolution](withdrawal-targets.md) is an independent
read-only stage: it neither selects an eligible subset nor approves a mutation.
The developer Core GET adapter does not alter this customer release boundary.

Profile cancellation is not individual withdrawal. A GET followed by an
unprotected status change does not satisfy withdrawal's race-protection contract.
Do not generalize New/Read to other active or nonterminal statuses. Preserve
unselected recommendations, the profile and enrollment state.
Local planning and conditional design use the same exact status-code policy;
supplied labels cannot grant eligibility. Status eligibility is assessed separately
from the valid-reason, protected-action and live-readback requirements.

Fusion-generated numbering is distinct from input linkage. Resolve identity
through a correlated returned key or the bounded
[guarded-discovery contract](guarded-discovery.md). Preserve the receipt, require
complete successful load evidence and independently read the exact number/ID,
root values and children. Discovery can verify persistence without proving
creation lineage. Never guess from a nonunique title or replay an uncertain write.

Profile persistence does not prove effective membership, item eligibility,
automatic processing, originating profile or learner visibility. Track these
outcomes separately. A date-only attribute is a calendar date; do not invent its
time or timezone. Preserve process warnings even when an independent outcome
check succeeds. No extra ESS submission is currently declared. The released Core Data Loader workflow and all current target checks
must precede execution.

Routine completion follows the [common execution flow](../SKILL.md#common-execution-and-completion):
validated submission, verified loader results, normal processing/reconciliation
and supported REST readbacks. Learner UI and proof of internal generation or
access decisions are separately requested diagnostics; missing that deeper
evidence alone does not block routine completion. Pending or failed required
processing and missing or mismatched required readbacks remain unresolved.

The [offline processing contract](processing-evidence.md) evaluates supplied job,
exclusion and automatic-result evidence for that separate diagnostic scope. It
does not replace the common completion flow or change execution boundaries.

## Ordinary native saved-list integration

Explicit native saved-list creation with existing Learning Item resources uses
[native creation integration](native-creation-integration.md). The local proposal
freezes acceptance version 2 separately from its version-1 saved-list mode policy.
Core retains exact capture, approval and writes. Configuration, load, processing
and supported learner/item deltas are separate results; no helper certifies full
audience delivery or profile lineage. Strict/native-file/other-resource contracts
are not relaxed by this scoped integration.
