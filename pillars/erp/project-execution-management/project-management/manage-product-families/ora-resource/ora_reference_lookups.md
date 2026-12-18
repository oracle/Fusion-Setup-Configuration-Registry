# Product Families Existing-Row Comparison

No LOV, reference-data or REST lookup is required. The only local reader below
inspects this task's own completed export for the requested duplicate checks.
Acquire that export through shared.setup-export.task-level-export, not a direct
service call or a separate product-family API.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_product_family_export | Before existing-row duplicate comparison | Fresh populated task export and completed receipt, selected target and PJT_MANAGE_PRODUCT_FAMILIES | Verify exact task and target, completed data export and full family scope; read every family row using the package metadata and actual headers; retain code/name associations and native code normalization | Complete existing ProductFamilyCode and ProductFamilyName pairs, row locations and the export receipt reference | A successful complete zero-row data export is an empty baseline; a template-only, failed or partial result does not prove absence. Preserve the owner's actual export error rather than treating the input family as invalid |

## Comparison Rules

| Situation | What Happens |
|---|---|
| Create: no existing code and no existing name | Candidate is new with respect to the completed export |
| Create: same canonical code and exact name | Already configured; report the existing pair without importing it again |
| Create: existing code with another name | MPF.EXISTING_CODE_CONFLICT; do not overwrite the family |
| Existing name with another code | MPF.EXISTING_NAME_CONFLICT; a different code does not make the name unique |
| Explicit same-code update | Identify the original exported family by its unchanged canonical code; exclude only that row from name-conflict checks and preserve all others |
| Requested update has no matching original code | Explain the missing update target; do not create implicitly |
| Export contains repeated identities | Report the actual ambiguous exported pairs rather than choosing one |
| Mixed new and exact existing pairs | Report existing pairs separately; prepare only requested changes with explicit row counts |
| All requested pairs already match | Return already_matches with no import |
