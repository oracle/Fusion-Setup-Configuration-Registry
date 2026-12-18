# Mapping Rule Design Enforcement

The [explicit-language Description workflow](../references/description-workbook.md)
requires complete physical TL effects and a narrowly typed same-parent root view
projection requirement. Standard validation binds descriptionUpdateProof to the
exact candidate and source inputs; every other field and identity stays exact.
Static proof does not qualify generic inverse cleanup, transfer old campaign
authority or authorize a native load. The Description live catalog case remains
blocked until its new source-bound reverse workflow is independently qualified.

## Enforcement Order

| Sequence | Gate |
|---|---|
| 1 | Task, environment, package and workbook identity |
| 2 | Lookup preflight, parent identities and duplicates |
| 3 | Defaults, preservation and exact CSV shape |
| 4 | Current Run Book and Data Loader approval contract |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every supplied reference | Blocker | resolve_mapping_source_code | Invalid, disabled, ineffective, ambiguous or incompletely captured value | Refresh evidence and correct the affected row | No silent substitution |
| Rule identity | Blocker | resolve_mapping_baseline | Rename, reparenting, duplicate or case-colliding name | Retain exact identity and request a separately reviewed lifecycle change | No |
| CSV preparation | Blocker |  | Wrong task, headers, field counts, metadata nodes, or changed unrelated rows | Use the task adapter's exact-template build and verification | No bypass |
| Source domain on Edit | Blocker | resolve_mapping_source_type | Attempt to change source type or replace retained legacy destination domain | Preserve existing identity and values | No |
| Lifecycle expansion | Blocker |  | Requested delete, end-date, direct translation-row editing, program assignment or expense-template assignment | Route separately; source service operations do not establish an authorized workbook route | No |
| Forward candidate | Blocker | resolve_mapping_baseline | Exact ZIP fails task checks, the scoped source lookup is unverified, or a Description edit changes another language | Review workbook and candidate, then rerun exact preflight | No bypass |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_mapping_source_code | Every mapping | Eligible exact source code | ora_reference_lookups.md |
| resolve_mapping_baseline | Create or Edit | Complete target identities | ora_reference_lookups.md |
| resolve_mapping_source_type | Every rule | Expenses-owned source type | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.DESIGN | step | 50 | design_enforcement | passed->CMR.GATE;blocked->CMR.ISSUES | CMR.DEFAULTS | stop | Validate candidate scope and preservation before governed handoff |

<!-- E2E-DISCOVERY:CMR-TRANSLATED-DESCRIPTION-001 -->
## Translated Description execution boundary

Ordinary root-only candidates remain blocked. The qualified narrow restoration mode writes one existing root followed by every selected-parent translation with exact original Description and SourceLang values. Source-backed scalar-before-child import ordering and literal translation setters make that complete final state independent of worker language. Require the original export hash, fresh complete current baseline, exact language identities, nonempty XML-valid single-line literals, same environment/release, unchanged unrelated business values and complete row sets. Show every translation in the immutable preview. No direct workbook translation editing, row creation/removal, field override, locale assumption or retrospective test pass is permitted. Every restoration still requires a new confirmed design and native candidate-specific approval.

## Ordinary existing-row preservation

The separate ordinary-state contract derives complete selected-parent translation
preservation from the current baseline for existing default and existing mapping
target edits. Independently recompute that closure and validate the exact ZIP,
metadata and fresh lookup evidence before handoff. Show business updates, root
context and all derived translation values separately. Reject mixed recovery
scope, direct TL input, Create, Clear, Description requests and overrides in this
first increment. Reconcile complete row sets and all non-audit values; root
Description is unchanged in this preservation-only mode. Submit eligible forward
updates through the active Run Book and Data Loader. See
[ordinary workbook edits](../references/ordinary-workbook.md).

## Bounded Description inverse, request provenance and exact-ZIP lookups

The bounded inverse proof reparses exact same-project forward and inverse workbook and lookup evidence. Input-bound standard candidate validation checks the exact ZIP, including unchanged defaults. Bounded inverse eligibility requires every affected original physical translation to have SourceLang=L and the same supported Description D0. The inverse derives the complete current translation state from a new workbook requesting L,D0 and distinct descriptionReverse lineage. Validate complete post-forward physical state and identities. Only the selected root Description permits same-parent final translation membership. The inverse proof validates the original state offline. Generic rollback remains blocked.
