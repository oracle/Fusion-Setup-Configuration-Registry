# Policy Input Review

Apply these rules to parent retention updates and ledger/BSV override additions,
purge-retention updates or explicit deletions. Interpret business input first, then validate the
complete proposed native FSM package against a fresh same-target baseline.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.INPUT | step | 10 | validate_input | valid->AP.LEDGER;invalid->AP.ERROR | none | stop | Every parent-retention or ledger/BSV override request |

## Supported Operations and Reconciliation

| Requested Operation | Match and Preparation | Fields Changed |
|---|---|---|
| Update parent archive retention | Require exactly one existing parent by BusinessObjectCode. Preserve omitted parent fields and every detail row. | TransactionRetentionYears |
| Update parent purge retention | Require exactly one existing parent by BusinessObjectCode. Preserve omitted parent fields and every detail row. | RetentionYears |
| Add or update a ledger override | Match BusinessObjectCode + LedgerName + ledger scope. Zero matches creates one ledger row; one match updates the requested duration; multiple matches block. | New row with BalancingSegmentValue -99 and blank LegalEntityIdentifier, or existing row RetentionYears |
| Add or update a BSV override | Match BusinessObjectCode + LedgerName + BalancingSegmentValue. Zero matches creates one BSV row; one match updates its requested duration; multiple matches block. Resolve supplied LE names or explicit IDs in AP.LEDGER, then apply the required ledger-row rule in AP.DEFAULT. | New row with supplied BSV and native LegalEntityIdentifier including blank, or existing row RetentionYears |
| Delete all overrides for a ledger | Resolve the exact ledger name. From the current target export, select every detail for the requested BusinessObjectCode and LedgerName: the ledger-level -99 row and all BSV/LE rows. Remove that complete explicit set from a baseline copy; preserve other ledgers. Zero matches is NO_OP for this operation. Apply the design resource's retained-row requirement. | Remove selected exported four-field tuples only; preserve parent policy |
| Delete one BSV override | Match BO + exact ledger + BSV to the current export and select its complete four-field tuple, including exported LE identifier. Preserve the ledger-level row and all other BSVs. Zero matches is NO_OP for this operation; ambiguous matches block. Resolve a supplied LE name/ID before comparison; omitted LE preserves the exported identity rather than assuming blank. | Remove the selected tuple only; preserve parent and ledger row |
| Combined request | Plan the complete intended parent/detail result and validate range, relationships and preservation. Apply the design resource's staged retention import rules when reducing archive retention with dependent purge updates, or when separate stages are requested. Build each stage from its current verified baseline. Block conflicting add/update/delete instructions for the same scope. | Only requested fields, explicit removals and required new-ledger defaults; each import contains only its stage's changes |
| Retention-only override update | Preserve the matched row's identity fields. An identity replacement is a different request, not an implicit consequence of a duration update. | RetentionYears only |
| Omitted row or field | Preserve its baseline value unless its removal is explicitly requested. Missing input rows alone do not request deletion. A request is NO_OP only when the complete reconciled parent/detail set has no additions, updates or deletions. | None unless explicitly requested |

## Business Input Mapping

| Input | Native Representation |
|---|---|
| Accounting Data | Resolve the supported display name to ORA_ACCOUNTING_DATA. |
| One selected BO and override rows without a BO column | Carry the selected BusinessObjectCode into those detail rows; stop if parent scope is ambiguous. |
| Primary BalancingSegmentValue column | Map to BalancingSegmentValue. Keep actual BSV values as text. |
| Ledger-only row with a LedgerName and no BSV selection | Use native ledger scope BalancingSegmentValue -99 and blank LegalEntityIdentifier. |
| BSV LegalEntityIdentifier supplied blank | Accept and preserve blank. Do not require an identifier or an extra no-entity confirmation merely because this is a BSV row. |
| Legal entity supplied by name | Resolve exact Name through resolve_policy_legal_entity and put its returned LegalEntityIdentifier in the native detail CSV. Do not copy the name into that attribute. |
| Explicit LegalEntityId input | Resolve LegalEntityId through resolve_policy_legal_entity and put its returned LegalEntityIdentifier in the native detail CSV. Do not copy the numeric ID or add an ID column. |
| Business workbook | Interpret its labeled tables as inputs. Exact native CSV names, headers and metadata are required for the prepared package, not for business-friendly workbook headings. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and intent | Selected project, environment, task and explicit changes | Stop preparation | Reuse routed project context and obtain missing intent | All proposals | |
| Parent identity | BusinessObjectCode = ORA_ACCOUNTING_DATA | Stop affected proposal | Select exactly one parent from the same-target export | All proposals | |
| Override scope | LedgerName, requested purge RetentionYears; for a BSV row, BalancingSegmentValue and supplied corresponding LegalEntityIdentifier, which may be blank | Stop incomplete proposal | Obtain the requested scope and duration; do not invent BSV or LE identities | Override additions or retention updates | resolve_policy_ledger |
| Deletion scope | Explicit removal intent, BO, exact LedgerName; for one BSV, BalancingSegmentValue and enough supplied/exported identity to select its exact tuple | Stop ambiguous removal | Resolve the ledger and select the removal set from a current target export. A deletion needs no requested retention duration. Ledger-wide removal includes all BSV/LE rows of that ledger; one-BSV removal preserves its ledger row | Explicit override deletion | resolve_policy_ledger |
| Supplied legal entity representation | Legal entity name, explicit LegalEntityId, or native LegalEntityIdentifier, including blank | Leave blank for a new row or preserve existing identifier when omitted on a retention update | Resolve supplied names/IDs in AP.LEDGER; use the returned identifier. Clarify an ambiguous representation rather than guessing its type | BSV proposal with LE input | resolve_policy_legal_entity |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported code | Accept only exact ORA_ACCOUNTING_DATA. Accounting Data resolves to this code. Reject another supplied code without substitution; preserve unrelated baseline data. | All proposals | |
| Executable scope | Accept existing-parent archive/purge updates, ledger/BSV override additions or purge-retention updates, and explicit ledger-wide or single-BSV override deletions, separately or together, through the native FSM package and core.data-loader. Deletions must satisfy the design resource's per-BO retained-row requirement. | Captured load | |
| Duration shape and range | Require whole fiscal-year counts from 1 through 100 inclusive for parent TransactionRetentionYears, parent RetentionYears and every associated detail RetentionYears. Reject blanks, decimals, nonnumeric cells, unit text and values outside the range. | Final parent and detail set | |
| Parent match | Require every detail BusinessObjectCode to match exactly one parent. Both ledger and BSV rows reference the BO; there is no separate ledger-detail parent ID in these CSVs. | Every retained or proposed detail | |
| Ledger row | Identify by BusinessObjectCode and LedgerName with BalancingSegmentValue = -99 and blank LegalEntityIdentifier. | Ledger-level row | |
| BSV row | Identify by BusinessObjectCode, LedgerName and actual BalancingSegmentValue. Use the native LegalEntityIdentifier: resolve a supplied name/explicit ID first, preserve a directly supplied identifier including blank, and preserve existing identity for duration-only updates. Preserve BSV as text, including leading zeros. | BSV row | |
| Legal entity resolution | For supplied LE names or explicit LegalEntityId, require the declared lookup to resolve exactly one entity and use its returned nonblank LegalEntityIdentifier. Never infer LegalEntityId from digits alone. Existing native identifiers and blank input do not trigger this name/ID resolver. | Supplied LE name or ID | resolve_policy_legal_entity |
| Native fields | Never put -99 into LegalEntityIdentifier or add LedgerId, LegalEntityId or GlPurgeSetupDetailId columns. | Every package | |
| Business uniqueness | Allow at most one ledger row per BO and ledger and one BSV row per BO, ledger and BSV, regardless of LE. Block ambiguous or conflicting rows. | Complete final detail set | |
| Migration uniqueness | Also reject duplicate BusinessObjectCode + LedgerName + BalancingSegmentValue + LegalEntityIdentifier tuples. | Complete final detail set | |
| Existing override | Exactly one business-scope match permits a RetentionYears update. Preserve identity unless explicit identity replacement is requested; zero matches is a create proposal, and multiple matches block. Explicit deletions use their operation-specific removal rules instead. | Override addition or retention-update proposal | |
| Explicit deletion | Select the requested removal set from the current complete target export using its native identities. Do not create a row, clear its duration, add a DELETE column, or invent a tombstone. Evaluate range/parent checks on final surviving rows; missing removed rows are intentional only for the explicit selected set. | Deletion candidate | |
| Ledger identity | Resolve new or changed override identities through the declared exact-name ledger resolver. Retain LedgerName in the CSV; LedgerId is lookup evidence only. Archive-only changes preserve existing detail identities. | New or changed override identity | resolve_policy_ledger |
| BSV creation | Ensure exactly one ledger-level row for the same BO and ledger in AP.DEFAULT before final retention validation. Create the BSV row separately with its requested purge duration and native LE identifier after any name/ID resolution, including blank when none is supplied. Preserve unrelated rows. | BSV addition | |
| Assignment lookups | Do not invoke additional FSM tasks to validate ledger-to-BSV assignments or BSV-to-LE mappings. Do not add correspondence checks to the accepted input contract. | Override proposal | |
| Omitted values | Preserve existing values unless explicitly changed. Apply only the declared new-ledger-row default; do not default the requested BSV purge duration. | Existing data or omitted input | |

## FSM Attribute Mapping

| Business Value | Export File | Export Attribute | Unit |
|---|---|---|---|
| Archive retention | ORA_ARCHIVE_AND_PURGE_POLICY.csv | TransactionRetentionYears | Fiscal years |
| Business-object purge retention | ORA_ARCHIVE_AND_PURGE_POLICY.csv | RetentionYears | Fiscal years |
| Ledger or ledger/BSV purge override | ORA_ARCHIVE_AND_PURGE_POLICY_DETAIL.csv | RetentionYears | Fiscal years |

Parent headers are BusinessObjectCode, RetentionYears,
TransactionRetentionYears. Detail headers are BalancingSegmentValue, LedgerName,
BusinessObjectCode, LegalEntityIdentifier, RetentionYears. Attribute names are
case-sensitive; TransactionRetentionYears has no trailing space.

## Native Package Integrity

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Target baseline | Require a fresh completed export from the selected environment for task ORA_MANAGE_FINANCIALS_BUSINESS_OBJECTS_ARCHIVE, with its saved export process/origin binding. Another environment's sample is not the target baseline. | Every candidate | |
| BO-wide deletion impact | Compare the proposed detail file with the current target export across every included BusinessObjectCode using BusinessObjectCode + LedgerName + BalancingSegmentValue + LegalEntityIdentifier. Target tuples missing from the candidate are proposed deletions, including other ledgers under the same BO. Retain their complete rows unless removal is explicitly requested. If the current export is unavailable, mark deletion impact unverified and block import. Apply the design resource's deletion protection before handoff. | Every detail import | |
| Native members | Preserve native ZIP member names, headers and ASM_SETUP_CSV_METADATA.xml. Reject unsafe paths, duplicate/unexpected members, missing required members, malformed rows, duplicate headers, incorrect field counts and unsupported schema changes. | Every package | |
| Attribute matching | Map CSV attributes and metadata types by name; metadata order may differ from CSV order. Preserve native header order and do not rename CSVs to internal service XML names. | Every package | |
| Process identity | ProcessId = -999 in package metadata is a placeholder. Bind to the saved actual export process; never poll or submit -999 as a live process ID. | Export evidence | |
| Archive-only delta | Change only TransactionRetentionYears on the selected existing parent. Preserve parent RetentionYears, unrelated fields, the complete detail CSV bytes and native metadata. | Archive-only candidate | |
| Parent purge delta | Change only requested parent retention cells. Preserve all unrelated parent fields and complete detail CSV bytes when details are unchanged. | Parent-only candidate | |
| Override delta | Start with the complete baseline detail set, add requested new scopes, update requested values and omit only explicitly selected deletion tuples. Add a missing ledger row only for a BSV create through the declared default. Preserve native header order, metadata and every unrelated record and value. A deletion-only package preserves parent CSV bytes. | Override or combined candidate | |
| Reconciliation | Compare baseline and candidate by full identity and values. Return NO_OP only when the complete requested parent/detail result has no additions, updates or deletions. A deletion-only difference is a real change. Detected baseline drift requires a rebuilt candidate and approval preview. | Before handoff | |

Passing input validation establishes package consistency, not assignment-mapping
validation or completed import. Design rules evaluate the complete final state.
