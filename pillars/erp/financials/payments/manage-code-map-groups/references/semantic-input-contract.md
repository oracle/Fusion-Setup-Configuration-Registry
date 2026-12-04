# Code Map Group offline semantic contract

Use the seven commands in the runtime descriptor. All commands are offline;
submission and approval belong to the active Run Book and Data Loader contract.

Before normalization, obtain the import session language and the complete installed
language list through the task's documented reference workflow. Refresh the task
baseline in that same language. Do not infer session language from browser locale,
the first exported translation, or a sample language code.

Supply `resolvedScope.codeMapContext` with:

| Field | Meaning |
| --- | --- |
| `sessionLanguage` | Exact verified import-session language code. |
| `installedLanguages` | Complete distinct installed language codes from the supported resolver. |
| `baselineSha256` | SHA-256 of the exact fresh current-data export. |
| `evidence.sessionLanguage` | Reference to the observed session-language evidence. |
| `evidence.installedLanguages` | Reference to the complete installed-language resolver response. |
| `referenceReceipts` | Applicable scoped lookup-type and lookup-code preflight receipts. |

Each reference receipt contains `kind` (`lookup-type` or `lookup-code`),
`lookupType`, `code` (only for lookup-code), `viewApplicationId: 0`, the same
`baselineSha256`, `status: matched`, `matchCount: 1`, and an `evidence` reference.
Use the exact resolver/filter contract in `ora_reference_lookups.md`. New nonblank
field lookup types need type receipts; new input mappings and changed output values
need code receipts when the corresponding owning field has a lookup type. Blank
lookup types allow free text. Do not hardcode exported lookup examples as a domain.
Unavailable, zero-match, ambiguous, or incorrectly scoped responses do not satisfy
preflight. There is no confirmed independent import-validation fallback for these
reference domains.

The offline runtime checks receipt structure, scope and baseline binding. It cannot
authenticate an external response or verify a session itself. The caller must retain
genuine supported-resolver/session evidence; an arbitrary string is not proof.

Normalization adds `codeMapEffects` to the blueprint and preview. Review these exact
rows along with requested operations: existing ancestor rows are copied, aliases are
matched to their owners, new roots include every installed translation, and changed
root name/description propagates to translations whose Language or SourceLang matches
the session. Explicit translation intent is retained; session-language values must
agree with the root. Independent translations are preserved. Do not edit derived
effects directly; renormalize a changed design. This is reviewable package content,
not approval to import.

Candidate validation compares all rows and nonbusiness audit blanks against the
recomputed plan. Reconciliation also validates the supplied candidate, then compares
every baseline/requested/propagated row and non-audit field, including exported parent
name aliases. Unrelated concurrent creates are allowed; baseline modifications and
removals are not. A successful process alone does not establish persistence.

Reverse update restores only changed supported business fields and their translation
effects, and rejects drift in fields it would restore. It does not remove created
rows. Use fresh current evidence and the active governance workflow for any reversal.

Source basis: SRC-IMPL-003/059/061; SRC-DEEP-CSV, SRC-DEEP-ROW, SRC-DEEP-TL,
SRC-DEEP-TLMAP and SRC-DEEP-LANG. Equal persisted string XML values are skipped before
setters unless backward dependencies change; task name/description declare no such
dependencies. Static evidence is revision-bound; pod import and persisted-state
verification remain separate live qualifications.
