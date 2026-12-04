# Receivables document sequence inputs

Use this resource for the generic task CSV representation. Read actual same-task template metadata and the complete current export; do not add screen fields to the CSV. This helper handles one reviewed operation at a time, not bulk or mixed-task requests.

## Accepted Fields

| Intent | Accepted Fields | If Missing | How to Resolve |
|---|---|---|---|
| Create sequence | Exact Name key; explicit ApplicationId, Type and StartDate; optionally InitialValue, MessageFlag, ModuleId, EndDate and ValidateTransactionDate | Ask for the required business choice or qualify the intended blank/default behavior | Read the current task metadata and the supplied business design; never choose an application, module or mode implicitly |
| Update sequence | Existing exact Name key and nonblank EndDate only | Ask for the intended finite date and exact existing identity | Refresh the complete export and unique parent readback; this helper does not implement rename, initial-value changes or blank clearing |
| Create assignment | Complete key FND_APP_DOCSEQ.Name, ApplicationId, CategoryCode, DeterminantValue, MethodCode and StartDate; explicit finite EndDate | Return the exact missing component | Qualify category/context and complete scope before preparation; explicit optional blanks differ from missing/null |
| Reference evidence | File path, raw SHA-256 and source environment fingerprint for each saved response | Stop the affected step | Obtain evidence through the selected core/shared read-only workflow, not a hand-written success receipt |

System-managed CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin are not caller inputs. AuditTableName and TableName are different attributes: this helper does not accept new overrides for them. Preserve their baseline values on update/context rows and observe actual values after create.

Date input must be a strict calendar date. The qualified CSV spelling is YYYY/MM/DD; the helper accepts unambiguous ISO input and visibly normalizes it. Require fresh exported calendar-date values confirming that spelling. An empty target or another/mixed spelling needs a separately established format contract. Do not normalize DateTime/string fields as dates.

Numeric inputs/keys use canonical ASCII decimal spelling. Plus signs, leading zeroes and Unicode digit alternatives are rejected, so equivalent numeric spellings cannot bypass identity/overlap checks. Explicit blank and numeric zero remain different. This is the helper's serialization contract, not a claim that every alternative spelling is rejected by Fusion.

## Input Resolution

| Resolver | What Happens | Next Action |
|---|---|---|
| find_document_sequence_by_exact_name | Collect complete absence evidence for create or one exact existing parent for update/assignment | Continue with that exact identity or stop on missing/ambiguous evidence |
| find_document_sequence_category_by_code | Collect one exact category/application match for an assignment | Resolve the intended category; no prerequisite creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.INPUT | step | 10 | validate_input | valid->DOCSEQ.DEPENDENCIES;invalid->DOCSEQ.ERROR | none | stop | Before local preparation of a task change |
