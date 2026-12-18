# Override Defaulting

Apply these rules in AP.DEFAULT after ledger resolution and before final
retention validation. Resolve defaults while preparing the candidate, before
starting the immutable Data Loader session. In that session verify the defaults
already present in captured data; do not mutate approved/captured records.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.DEFAULT | step | 15 | apply_default | ready->AP.DESIGN;blocked->AP.ERROR | AP.LEDGER | stop | Every supported request: apply missing-ledger defaults for BSV additions; when no default is needed, preserve the candidate and take ready. |

## Default Values

| Field | Default Value | Applies When | Override Allowed? | Resolver |
|---|---|---|---|---|
| Ledger-level BalancingSegmentValue | -99 | A required ledger-level row is absent while creating a BSV override | No; this identifies ledger-level scope | |
| Ledger-level LegalEntityIdentifier | Blank | A required ledger-level row is created | No; preserve the ledger-level representation | |
| New ledger-level RetentionYears | Explicit requested ledger purge duration; otherwise final BO RetentionYears | A BSV override is created and its ledger-level row is absent | Yes, through an explicit ledger purge request | |

## Record Handling

| Situation | What Happens |
|---|---|
| BSV create is proposed | Ensure exactly one ledger-level row for the same BusinessObjectCode and LedgerName. The BSV and ledger rows are separate records. |
| Exactly one ledger row exists | Preserve RetentionYears unless the request explicitly changes it. Do not replace an existing ledger duration with the BO default. |
| No ledger row exists | Create the ledger-level row using the requested ledger purge duration or, when unspecified, final parent RetentionYears. Never default from TransactionRetentionYears. |
| Multiple ledger rows exist | Block ambiguity rather than choose a row. |
| Explicit deletion is requested | Apply no create defaults to removed rows. Ledger-wide deletion must not recreate its -99 row or any BSV/LE row. Single-BSV deletion preserves its existing ledger row. Conflicting create/update/delete instructions for the same scope must be resolved before preparation. |
| BSV row is created | Use its requested purge RetentionYears and native LegalEntityIdentifier, including blank. If LE was supplied by name or explicit LegalEntityId, use the identifier returned by resolve_policy_legal_entity; never default it from the input name/ID. No BSV purge default is supplied. |
| Candidate is assembled | For a BSV create, include both its ledger and BSV rows in the complete detail CSV. Preserve unrelated overrides and validate the final parent and surviving detail durations. An explicit invalid duration is an error, not a reason to apply a default. |
