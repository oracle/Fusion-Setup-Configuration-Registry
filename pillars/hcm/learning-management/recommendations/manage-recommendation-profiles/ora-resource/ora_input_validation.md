# Input validation

First apply the operation boundaries and local business intake assessment. Only
creation is selected by the normalized intake. Explicit Name/Description/Comments/Recommend As/date/processing-rule/matching maintenance and separate bounded child maintenance
uses the separate [maintenance execution contract](../references/profile-maintenance.md#name-and-description-execution).
No captured-load route is enabled until the release boundary is satisfied.

For a later supported create route, validate every Core-captured source record
with recommendation_contract.py validate-captured. Retain a separate complete
profile unit and validate its mapping before submission. For maintenance PATCH,
require `recommendation_maintenance.validate_captured_update` with the exact
proposal, target scope and fresh complete baseline; it permits only one profile's
Name/Description changes, Comments set/explicit-clear, resolved Recommend As, dates (including explicit Stop Date clear), processing-rule or compatible matching-switch changes and exact captured values. For bounded single-collection audience, SPECIFIC Learning Items resources or RESOURCE Learning Items recommenders maintenance, use the same validator to bind the identity-only parent PATCH and exact selected child POST/DELETE rows to the proposal. Apply the resource/recommender limits and prerequisites in the maintenance contract. No other child writes or root DELETE are permitted. Reject all other PATCH/DELETE actions. Execute against retained rows, not a reread workbook.
For an explicitly selected bounded multi-profile creation proposal, use
`recommendation_batch.validate_captured` with the exact proposal and target scope.
It splits captured rows by parent import key and reuses the single-profile
validator for each unit. Require exactly the selected roots, every expected child,
no orphan/unselected rows and an omitted generated-number column. This does not
enable a live route or override the release boundary.
Report failures rather than coercing IDs, dropping unsupported populated fields
or substituting an audience. Broader business intake requires qualified mapping;
the bounded low-level validator alone cannot establish complete coverage.

Live individual recommendation withdrawal is unsupported. Reject withdrawal
execution before authentication or upload; no generic REST writer or profile
update artifact can substitute for a qualified individual-withdrawal loader route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REC-INPUT | step | 10 | validate_input | passed->REC-DEPENDENCIES;failed->REC-ERROR | none | stop | Every captured load |

For explicitly selected bounded bulk maintenance, use `validate_captured_batch_update` and the Bounded bulk maintenance section of the maintenance contract. Creation batch validation must not accept maintenance rows.


## Native FILE captured-row integration

The local single-profile and batch adapters accept keyword-only `native_schema`
and `native_key_mappings` from the active workflow's retained registration. Pass
them through `recommendation_discovery.captured_matches` / `bind_submission` and
`recommendation_batch.validate_captured` / `bind_submission`. They are not approval
objects and must not be reconstructed from a historical preview. Ordinary calls
keep their existing behavior. Native calls without the registration remain blocked.

Batch attachments belong to their exact expected `criteriaId` staging key, not
to a guessed root import key or row order. The splitter rejects unknown keys;
the per-profile validator detects missing/duplicate attachments, swapped bytes
and changed capture. Receipt line counts include attachment rows. Core still
owns immutable session capture, schema binding, approval and submission.

For new safe text staging keys, validate current type, length and exact captured
linkage. Public omission of payload-exclusion flags does not block; exposed or
supplied contradictions do. Legacy captures retain their stricter requirements.
For the controlled file-configuration contract, follow the
[native file integration](../references/native-file-creation-integration.md).
Only its typed-schema/capture host releases the static native-file dependency
placeholder. Actual task findings, Core approval and independent saved metadata
remain required; complete audience/byte/delivery diagnostics remain distinct.

## Saved-list mode validation

Accept `audienceAssurance` only on Worker assignment filtered list inputs, with
exact values native or strict. Reject unknown values and extra evidence shapes.
Omission preserves legacy strict behavior. Native uses selection observations;
strict uses extraction evidence. See [the contract](../references/saved-list-assurance.md).
