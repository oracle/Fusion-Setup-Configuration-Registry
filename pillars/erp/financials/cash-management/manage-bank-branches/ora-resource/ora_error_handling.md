# Manage Bank Branches Error Handling

## Error Situations

| Failure Class | Situation | Required Response |
|---|---|---|
| Input validation | Required parent or Bank Branch Name is missing, a field exceeds its limit, a date is malformed, or BIC syntax is invalid | Stop and request only the corrected business value |
| Catalog mismatch | Task code, release, package member, metadata, header, column order, or CSV width differs from the qualified package | Invalidate the candidate and obtain a fresh exact-task export |
| Resolver | Parent bank or conditional value cannot be resolved | Stop; never invent a reference value |
| Target not found | The original update selector matches no current row | Stop with a target-not-found result |
| Target ambiguity | The original update selector matches more than one current row | Stop with a target-ambiguity result |
| Immutable field | Update changes parent Country, Bank Name, Bank Number, or Start Date | Reject the requested change and preserve the source value |
| Approval blocker | The candidate changes after preview or approval does not reference the pending preview ID | Invalidate approval and create a new preview |
| Fusion process | Import fails, times out, or has uncertain status | Preserve the attempt and process identity; retrieve diagnostics and do not submit automatically again |
| Reconciliation | Requested identity or values are absent, duplicated, or different after a fresh verification export | Keep the run incomplete and report the exact mismatch |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Address, contact, bank-account, parent-bank, or physical-delete request | Do not include it in this skill's candidate |
| Internal service controls are supplied | Do not expose, serialize, or explain them as customer options |
| Raw environment rows or sensitive values appear in reusable output | Do not commit them; retain only redacted evidence and hashes |
| A retry is proposed after failure or timeout | Do not resubmit without a corrected candidate and the authoritative Data Loader approval flow |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BRANCH.READY_FOR_HANDOFF | terminal | 50 | terminal | none | BRANCH.ENFORCE_SCOPE | stop | Design checks passed for a separate exact-task export or Data Loader preview; no Fusion write occurs here |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | Any validation, lookup, dependency, design, or package blocker requires a safe stop |
