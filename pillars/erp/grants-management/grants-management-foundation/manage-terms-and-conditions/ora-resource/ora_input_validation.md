# Terms and Conditions Input Rules

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Term identity | Category Name, Term Name | MTC.INPUT_REQUIRED | Identify the missing key and original rows | Each term request | |
| Effective dates | From Date, To Date | MTC.INPUT_REQUIRED when a new term lacks an explicit From Date | Resolve the exact identity and explicit restrictions before requesting creation-only fields. Preserve the saved From Date on a match when omitted | Term creation or date changes | mtc_saved_rows |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact names and length limits | Require nonblank Category Name and Term Name. Reject either name above 80 characters with MTC.INVALID_FIELD. Match valid names exactly as supplied | Every requested identity before matching | mtc_saved_rows |
| Description length limits | Reject a Category Description above 240 characters or a Term Description above 200 with MTC.INVALID_FIELD. Report the original row, field and allowed length | When a Description is supplied | |
| Description intent | Accept Description for the parent or an exact saved language row using the verified native member and parent mapping. Distinguish omission, supplied text, and explicit clear intent. Resolve an ambiguous blank | Category or term Description input | |
| Repeated identities | Stop the whole proposed package and report every original row for repeated exact category or category-and-term keys. A parent referenced by multiple distinct terms is one definition. Hold conflicting parent values | Before package preparation | |
| Effective dates | Validate supplied and resulting dates. An explicit blank From Date is invalid. Accept a blank To Date for a new term or a matched term with explicit clear intent or a saved blank. A nonblank To Date must be on or after the resulting From Date | A term's resulting row | mtc_saved_rows |

Validate text lengths before matching or assembly. Preserve CSV bytes and
report a mismatch when an already prepared native package exceeds the limits
or differs from the resulting plan.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTC.INPUT | decision | 10 | validate_input | valid->MTC.BASELINE;issues->MTC.ISSUES | none | stop | Verify input presence and original rows. Reject overlength values before matching, invalid supplied fields and duplicate exact business identities |
