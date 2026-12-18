# Complete translation restoration

This is a narrow restoration capability, separate from workbook translation
editing. It does not make root-only workbook imports ready for execution.

Description is resolved from the rule's translation rows. Framework root writes
may change both descriptions and source languages. The qualified restoration
path supplies one existing root Description followed by **every** selected-parent
translation's exact original Description and SourceLang. Source-backed import
ordering applies root scalars before child rows, and the translation entity's
literal setters do not propagate to siblings. The complete final state therefore
does not depend on guessing the import worker's language.

Require genuine complete original and fresh current task exports with matching
environment, release and schema. Resolve the parent by the full source lookup
type and rule-name key, and each translation by that parent plus Language.
Preserve the exact language inventory. This initial capability accepts only
nonempty XML-valid single-line literals with no surrounding whitespace; it does
not guess null, empty, whitespace or multiline conversions. Source evidence
qualifies the reviewed framework assembly; the target deployment's acceptance
and persistence still require controlled verification.

Use the maintained scripts/translation_state.py helper to derive a restoration
design from the immutable original export. Its resolvedScope.translationState
binds both original and current export hashes and the task-owned
translation-state-contract.json hash. The standard normalize command freezes
every root/translation value in the preview and requirements. The registered
semantic extension rejects incomplete, reordered, altered or rekeyed plans and
checks exact row sets during reconciliation. Ordinary generic offline field
validation is not permission to submit an unqualified package.

At exact-package preflight, run scripts/preflight_candidate.py with --candidate,
--baseline, --references, --environment and the exact --blueprint. Lookup checks
remain mandatory and run before the translation-state check. The package must
match all approved operations, include every translation and contain no mapping
or unrelated-parent rows. No direct translation input, default, audit/key edit,
locale override, creation or deletion is accepted by this path.

The active project workflow owns original-attempt lineage, failed-preservation
recovery admission, fresh-state drift checks and exclusive once-only submission.
This source contract does not bypass a missing recovery route. Require a new
standalone design confirmation, independently validated deterministic candidate,
native Task Hook review and separate exact-candidate Data Loader approval.
After a successful process result, export fresh task data and compare every
original non-audit row/value. Record restoration separately; never relabel the
original failed test as passed or reuse its approval.

Source IDs: SRC-FW-OA, SRC-FW-CSV, SRC-FW-IDENTITY, SRC-CODE-21 and SRC-CODE-25. No internal source
URLs, environment identifiers or developer library paths are distributed here.
