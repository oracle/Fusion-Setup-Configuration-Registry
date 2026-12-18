# Task Input and CSV Validation

## Defaults never replace supplied configuration

Treat defaults as fill-only values for blank or omitted fields. Preserve a supplied, supported value even when it differs from the default; do not classify the difference alone as a failure or skip the setup. If a specific task validation or Fusion error rejects the supplied value, name the exact field, show the supplied value and evidence, and ask whether to override that field with the proposed value and continue. Do not silently rewrite fields or make skipping the object the default option.


## Required Inputs

| Input | Rule | Resolution |
|---|---|---|
| Tax Determining Factor Set Code | Required and user-provided. Do not invent, derive, or silently normalize it. | Validate the supplied value against current task constraints and duplicate rules. |
| Tax Determining Factor Set display name | Required. Map to `DetFactorTemplName`; preserve a supplied name, or propose the supplied set code when it is absent. | Show any proposed display name during payload review and let the user accept or revise it. Do not put the set code or display name in generic `Name`. |
| Determining Factor Class | Required for each factor row. | Resolve to one active canonical class code using the current target lookup. |
| Determining Factor Name or Code | Required for each factor row. | Resolve within the selected class using the current target LOV; serialize only the returned canonical code. |

Resolve supplied or required ledger and regime values against current target references. Treat regime as optional unless the current task requires it. For the current FSM import contract, root `Name` is a Ledger BO reference and `DetFactorTemplName` is the set display name. When a source ledger ID or name is supplied, resolve it to exactly one target ledger and serialize the target ledger name in `Name`; never copy the factor-set code into that field. Confirm this mapping against the selected task export before preview. Do not invent ledger IDs or chart fields that the import metadata does not support. If a required ledger cannot be resolved or the field mapping is unclear, block preview. Retain lookup evidence and source-to-target mappings with the candidate artifact, not reusable guidance.

## Factor Row Checks

- Require at least one complete factor row for a new set.
- Require one canonical class code and a matching, non-null factor code from that class's current target LOV.
- Match supplied names or codes exactly after trimming and case normalization. If no exact match exists, offer candidates only from the complete result set for that class, show the match basis, and obtain user confirmation before using a suggested code.
- Apply the same confirmation rule when suggesting a class. Use active lookup rows only.
- Stop if access fails, fields differ, pagination is incomplete, results are ambiguous, or the returned code is null.
- Preserve optional qualifiers and required flags only when supplied or confirmed. Do not invent values or reusable defaults.
- Reject duplicate class/factor/qualifier tuples unless current task rules explicitly allow them.
- Never infer codes from wording, another class, an unrelated record, or a crosswalk.

## Package and Relationship Checks

Use the current task's supported import metadata as the authority for filenames, members, columns, order, encoding, quoting, and empty-field positions. Do not rely on a prior package version as a universal contract.

For each package, confirm that:

- There is exactly one header for the requested set code.
- `DetFactorTemplName` contains the set display name and generic `Name` contains the resolved target ledger name when a ledger is supplied or required; never interchange these fields.
- Every child factor row references that header and contains a valid class/code pair.
- Translation rows, when required, reference the same header and use the approved name for the selected language.
- Required fields are present; there are no orphan rows, duplicate keys, mismatched parent codes, unsupported values, or unexpected columns.
- Unspecified flags, nulls, and defaults come from current metadata or explicit user/source values, not assumptions.

If target validation identifies a required value that current import metadata cannot represent, stop and document the schema gap in the candidate-specific artifact. Do not invent columns or rewrite metadata.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| TDFS.INPUT | step | 1 | validate_input | complete->TDFS.LEDGER_LOOKUP;missing_code_or_factor_inputs->TDFS.BLOCKED | none | stop | Require a user-provided set code. Map the set display name to `DetFactorTemplName`; if absent, propose the code for that field and show it for review. Do not place the set code/name in generic `Name`, which is the Ledger BO reference in the current FSM import contract. |
| TDFS.FACTOR_EVIDENCE | step | 4 | validate_input | factor_value_present->TDFS.CLASS_AND_FACTOR_LOOKUP;factor_value_missing->TDFS.BLOCKED | TDFS.TAX_REGIME_LOOKUP | stop | Record source provenance when supplied and require target class-filtered LOV validation for every factor value. |
| TDFS.CSV_RELATIONSHIPS | step | 6 | validate_input | package_relationships_valid->TDFS.READY;invalid_or_unknown->TDFS.BLOCKED;ledger_required_but_unserializable->TDFS.BLOCKED | TDFS.CLASS_AND_FACTOR_LOOKUP | stop | Validate the current template and parent/child relationships. Confirm `DetFactorTemplName` holds the set name and generic `Name` holds the resolved target ledger name; block on ambiguity or an unsupported mapping. |
