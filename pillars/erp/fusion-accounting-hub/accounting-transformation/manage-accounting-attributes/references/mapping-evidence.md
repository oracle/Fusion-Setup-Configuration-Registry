# Executable Mapping Evidence Contract

Use this contract inside the Accounting Attributes skill before reporting its
design validation as passed to the existing Data Loader Task Hook. The local
checker is scripts/mapping_evidence.py. The executing skill must invoke it;
the shared Task Hook and uploader are unchanged and do not automatically run
it. It is not an independent approval/execution route and performs no external
reads or writes. Framework-level bypass prevention remains outside scope.

## Inputs

The skill-local `--validate-final` input contains:

- `finalData.rows`: validated semantic assignment rows with exact string values
  for `RestAction`, the six assignment keys, `DefaultFlag` (`Y`/`N`), and
  owner/origin when present.
- `finalData.accountingAttributeEvidence`: the evidence object below.
- `finalData.archiveSha256`: the SHA-256 of the final immutable ZIP produced and
  verified by core Data Loader preflight. Use the same value in Task Hook's
  `build-data-load-preview`; its verified envelope binds submission to that ZIP.
- `artifactRows`: a complete semantic projection of records read from that
  exact final archive, each with `businessObject: accountingAttributeAssignments`.
  Preserve all actions, keys, flags, owner/origin, omissions and multiplicity.
- `artifactEvidenceRefs`: nonempty sanitized references to the verified core
  preflight, archive/member identity and current field/key mappings.

`Name` belongs to the source finder, not the assignment write resource. Reject
read-only `JournalEntryLevelCode`, `Name` and every unexpected business column,
including blank/null values; do not hide fields when projecting the archive.
The write allowlist is `RestAction`, the six keys, `DefaultFlag`,
`AssignmentOwnerCode` and `SourceOriginCode`. Only `artifactRows` additionally
carry the `businessObject` wrapper. Preserve long identifiers as strings and
normalize null/omission only using the verified loader encoding/origin contract.

After core finishes conversion and mapping, inspect the exact retained archive,
including all DAT members/components, before reporting task validation passed.
Use its registered record layout and mappings; never substitute the original
workbook, proposed rows, another ZIP or a reconstructed payload for these rows.
An unsupported layout or ambiguous field mapping blocks validation.

These are local checker inputs, not a new core service interface. The checker
validates semantic coverage and row agreement and returns the supplied archive
digest; it does not read files, authenticate lookup receipts, independently
prove projection provenance or grant approval. The executing skill must inspect
the artifact, verify its digest against core preflight, and supply the same
`finalData.archiveSha256` to Task Hook. Core's archive-verification and approved
preflight gates independently check the actual submission bytes.
Persist only required sanitized validation evidence in the active project.
Core owns the protected artifacts, approval lifecycle and retention policy.

## Evidence Object

| Field | Contract |
|---|---|
| version | Integer 1 |
| intent | create, patch, delete, or replacement from the original normalized request, never inferred from a reduced artifact |
| requestEvidenceRefs | Nonempty sanitized references to original intent and selected scope |
| requestedRows | Explicitly requested, validated mutation rows; exclude no-ops and automatic rows; may be empty |
| replacementEvidenceRefs | Required for replacement intent; references proving the requested paired replacement and ordering contract, not a bypass for new-assignment intent |
| scopes | For create, original selected ApplicationId/EventClassCode objects, unique and nonempty |
| attributes | For create, exactly the seven policy keys listed below, mapped to current catalog metadata |
| explicitScopes | For create, canonical ApplicationId/EventClassCode/AccountingAttributeCode, validated true and nonempty evidenceRefs for each explicitly addressed scope; includes exclusions, changes and no-ops, not merely requestedRows |
| reviews | For create, exactly one record per selected event class and policy attribute, including explicit and existing outcomes |

Create intent permits POST rows only under the existing intent-to-operation
validation. Requested and prepared archive rows must still match the validated final rows.

Non-create requests do not expand automatic mappings: final rows must exactly
match `requestedRows` and the intent's permitted operations. Existing lifecycle,
replacement, default and ownership rules still apply.

A single PATCH or DELETE load must contain at most one row per six-field
assignment identity, even when flags or other values differ. This check is
local to that load: updating a flag to N and restoring it to Y in a later load
remains valid. Replacement intent retains its paired DELETE-plus-POST contract.
Within each replacement load, each operation may occur only once per six-field
assignment identity, even when flags or other values differ. A single DELETE
and POST for the same identity remain distinct operations. Separate staged
loads and distinct replacement pairs retain their existing ordering and receipt
requirements; this uniqueness check does not prove those requirements.

The seven policy keys are `entered_amount`, `entered_currency`,
`conversion_date`, `reversal_date`, `distribution_identifier`,
`conversion_rate`, and `conversion_rate_type`. Each attribute object supplies
`AccountingAttributeCode`, `DatatypeCode`, `JournalEntryLevelCode`,
`AssignmentLevelCode`, and nonempty `evidenceRefs`. The two name-resolved keys
also require exact returned `AccountingAttributeName`: Conversion Date and
Conversion Rate Type. Other codes are checked against the fixed policy.

Each review has `ApplicationId`, `EventClassCode` and `policy`. Explicit scopes
need no speculative candidate lookup. Other scopes require `siblingsComplete:
true`, nonempty `siblingEvidenceRefs`, and `existingAssignments` containing the
complete persisted sibling tuples (possibly empty). Existing assignments are
preserved without further automatic candidate discovery.

An empty, unaddressed scope also requires `candidatesComplete: true`, nonempty
`candidateEvidenceRefs`, and `candidates` (possibly empty). Fixed lookups contain
only the policy source. Conditional candidates contain only owning-application
ordinary sources and never 602; do not mix explicit 602 lookup caches into them.

Each candidate supplies:

- `source`: SourceApplicationId, SourceCode, DatatypeCode and LevelCode, with
  actual identity/level evidence from the declared resolvers. SourceTypeCode may
  be omitted; the evaluator derives S for these non-602 automatic candidates.
  A supplied conflicting type blocks even when `checks.kind` is true.
- `evidenceRefs`: nonempty references covering the exact source and checks.
- `checks`: Boolean identity, membership and special checks. Null or missing
  checks block; the checker also derives source kind and evaluates datatype and
  level matrices. Legacy Boolean `kind` is optional; false still excludes a
  candidate, but true cannot override the derived type.
- `exclusionReason`: required if a technical check or matrix rejects it.
- For technically eligible conditional candidates, `businessFit` is supported
  or unsuitable; `businessReason` and nonempty `businessEvidenceRefs` explain
  the completed purpose review from ora_defaulting_rules.md. If available
  evidence does not establish the needed purpose, record unsuitable with that
  reason after reviewing it; do not ask merely to fill an optional mapping.
- Optional `preferred: true` requires `preferenceEvidenceRefs` to an already
  reviewed attribute-specific preference. Do not invent preferences or use
  alphabetical/name similarity as proof.

References trace to actual declared lookup receipts or reviewed source/design
definitions; placeholders, invented evidence, and self-referential passed
assertions are invalid. The checker enforces shape, scope, completeness flags,
selection consistency and captured-row agreement. It cannot authenticate the truth
of supplied REST receipts or business judgments; the executing agent remains
responsible for performing and accurately recording the declared checks.

## Evaluate Before Asking

### Automatic Source Type Derivation

For explicit POST/replacement mappings, resolve the exact source through
`resolve_assignment_source`, then run the same script with `--input-stdin --derive-sources`
before artifact preparation. Supply `{"sources": [...]}`; each entry has canonical
string `SourceApplicationId` (the returned source ApplicationId), `SourceCode`,
and nonempty `evidenceRefs` to that exact lookup. The command returns entries
with SourceTypeCode Y for 602 and S otherwise. An omitted, null or empty type
is filled; a conflicting supplied type fails. Use the returned tuple for
normalized requestedRows and loader preparation. Do not ask the user for
SourceTypeCode or seeded/custom classification.

This bounded accountingSetupSources contract covers ordinary and 602 application sources selected explicitly or through the ordered
name-only fallback. Identity, datatype, event membership and special-source
eligibility still require the declared lookups. It is not a formula resolver and
does not derive SourceOriginCode. Existing PATCH/DELETE types remain unchanged.
Session validation checks ordinary/application-source POST tuples against this
derivation. Explicit formula inserts use `formulaSources` receipts below and
are never reclassified as S/Y. Final semantic and prepared archive rows must already
contain the resolved type; validation never repairs the retained archive.

For example, a resolved source entry with SourceApplicationId `200`, SourceCode
`DEFAULT_AMOUNT`, and exact-lookup evidence returns SourceTypeCode `S`; a source
with SourceApplicationId `602` returns `Y` on the explicit 602 route or after
the ordered name-only lookup reaches 602. Keep the earlier zero-match receipts
and exact 602 lookup evidence for that fallback. Automatic discovery for
unaddressed conditional attributes continues to exclude 602. Evidence references remain
agent-verified lookup receipts, not proof independently authenticated by Python.

Run the pure evaluator with the evidence object on standard input:

```text
python pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-attributes/scripts/mapping_evidence.py --input-stdin
```

It emits every scope outcome and returns nonzero only for blocked results.
It never prompts. A unique suitable candidate or unique evidenced
preference generates one mapping. Zero suitable candidates yields
`skipped_no_eligible` with no row and no question. Multiple equally suitable
candidates yield `skipped_ambiguous`; record the reason, generate no row, and
continue without asking. Both skip outcomes apply only to automatic selection
for unaddressed conditional scopes. Explicit user details take precedence and
follow normal validation, not automatic discovery, substitution or skipping.
Missing required fixed sources remain
blockers. Suppressed explicit and existing scopes produce no automatic rows.

Generated mappings in empty scopes use Y, except reversal date uses N. The
ordinary-source origin may be omitted, empty, or null under the verified live
contract. Preserve that representation when comparing semantic and captured
rows; null must not silently become empty merely to pass validation. A nonempty
formula origin remains invalid on an ordinary automatic mapping.
The ordinary default procedure still validates explicit rows and other operations.
Merge selected automatic rows into the source before core preflight, then
validate the prepared archive rows with the same evidence through the Task Hook. The checker recomputes outcomes;
it never trusts a caller-supplied blanket passed status or outcome list.
For a fully satisfied no-op request, return the reviewed no-op result without
preparing an empty upload or requesting load approval.

## Explicit Formula Receipts

For every new formula POST, including replacement inserts, add one exact
`formulaSources` entry to `accountingAttributeEvidence`. It contains all six
assignment keys, `SourceOriginCode` (including an actual returned null),
`DatatypeCode`, `AttributeDatatypeCode`, `resolver: resolve_attribute_formula`,
`complete: true`, `eligible: true`, and nonempty `evidenceRefs` to the scoped
finder and attribute metadata. The six keys include the owning application,
event class and attribute, binding the receipt to the assignment context.
The executing skill must perform the resolver's complete cardinality, datatype,
known level/status and supplied-identity checks before recording eligibility.
Catalog-only identity or a caller assertion is not an eligibility receipt.

The checker requires an exact unique receipt and origin agreement, and applies
C accepts C/N, N accepts N and D accepts D. It does not authenticate REST
responses or infer hidden flags. PATCH/DELETE of unchanged existing formula
tuples does not require a new formula lookup. Automatic candidates remain
ordinary sources only; `--derive-sources` must not be used for formulas.

## Final Skill Validation

Before reporting AA.ENFORCE_DESIGN passed, run:

```text
python pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-attributes/scripts/mapping_evidence.py --input-stdin --validate-final
```

Use the archive-bound input above. The checker rejects missing coverage,
unsupported selections, incomplete checks, malformed archive digests,
duplicate/extra/missing rows, unexpected objects and value mismatches.
Success returns status passed, validationStage final-artifact, archiveSha256
and an evidence digest. The evidence digest identifies the supplied local input;
neither digest is approval or proof that external receipts are authentic.

Return ordered ruleResults and the same finalData.archiveSha256 through Task
Hook build-data-load-preview. After core's contextual approval, use Task Hook's
approve-data-load-preview and verify-approved-data-load-archive, persist the
returned envelope unchanged and submit the retained exact ZIP via core's
approved preflight. No payload preparation or live revalidation follows approval.
Any source/mapping/default/target/task/archive change requires fresh preflight,
artifact inspection, Task Hook validation and approval.

The helper performs no Fusion call or file read/write. Required sanitized
evidence belongs in the selected project; core governs protected artifacts and
their retention, including uncertain/partial submission recovery.

## Read-only write shape

The checker rejects catalog/read-only keys in requested, final and captured
write rows, including blank/null values. Keep metadata in evidence only. Retain
all captured business columns when projecting session rows so forbidden fields
cannot disappear from comparison. Correct and recapture before approval; an
omitted read-only field needs no speculative backend projection evidence.
