# Manage Historical Rates Input Validation

Use the Account Combinations preparation pattern for local candidate checks.
The candidate bytes and named input values are authoritative only for what is
being requested; Fusion reference validity comes from the documented lookups.
Validate the complete batch before a preview. This file owns shape and field
checks; dependency and design files own target readiness and business gates.

## Sources and CSV Derivation

Checked 2026-12-02 against the current Oracle Financials 26D book and its
[Import Historical Rates topic](https://docs.oracle.com/en/cloud/saas/financials/26d/oefbf/importhistoricalrates-3095.html).
The [26D XLSM template](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/xlsm/GlHistoricalRatesImportTemplate.xlsm)
was downloaded and inspected without running macros. SHA-256:
9eabe792bfb6257e747f88603a797c5e6f2f0d4b456cab88458084be3a0432cd.
Its GL_HISTORICAL_RATES_INT worksheet A4:AQ4 and header comments define 43 input
columns. VBA Validations.validateRow checks required fields and enumerations;
GenerateZip.addHeaderinValues sets column 44 to END. The macro copies A5:AQ,
omits headings and writes UTF-8 without BOM. It must not be confused with the
43-column worksheet itself.

The published [control-file link](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/controlfiles/GlHistoricalRatesInterface.ctl)
is the release reconciliation reference. A previously downloaded control file
was inspected as corroborating evidence, not verified as a fresh 26D download.
It assigns group_number/load_request_id from the loader request and row_number
by sequence. These and audit/status columns are not worksheet input columns.
The current template and its macro establish the CSV width and END marker.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Candidate | One named-value request, GlHistoricalRatesInterface.csv, or GlHistoricalRatesInterface.zip | Block preparation | Supply one supported candidate; do not treat an arbitrary XLSX or FSM export as FBDI | Always |  |
| Ledger | LEDGER_NAME, position 1 | Block | Supply the exact ledger name | Every row | resolve_historical_rate_ledger |
| Operation | IMPORT_ACTION_CODE, position 2 | Block | Explicitly choose INSERT or DELETE; disclose INSERT upsert behavior | Every row |  |
| Account | Ordered SEGMENT1 through SEGMENT30, positions 3 through 32 | Block when fewer than two positions contain values | Supply natural account and primary balancing segment values in the physical chart positions; preserve intentional blanks | Every row |  |
| Period | PERIOD_NAME, position 33 | Block | Supply the exact period in the resolved ledger calendar | Every row | resolve_historical_rate_period |
| Currency | TARGET_CURRENCY_CODE, position 34 | Block | Supply the exact target currency code | Every row | resolve_historical_rate_currency |
| Value | VALUE_TYPE_CODE and CREDIT_AMOUNT_RATE, positions 35 and 36 | Block | Explicitly supply AMOUNT or RATE and a finite numeric value, including for DELETE under this template contract | Every row |  |
| Roll forward | AUTO_ROLL_FORWARD_FLAG, position 37 | Block | Explicitly choose YES or NO | Every row |  |
| Marker | END, position 44 | Block supplied CSV/ZIP | Append only when constructing a new candidate from named values | Every generated CSV row |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Encoding and records | Require UTF-8 without BOM, no header and at least one nonblank record; parse CSV quoting correctly and reject malformed quotes or NUL bytes | CSV or ZIP |  |
| Package closure | Require GlHistoricalRatesInterface.zip with exactly one nonempty root member GlHistoricalRatesInterface.csv; reject extra files, directories, encrypted members, symlinks, absolute/drive-qualified/traversal paths and duplicate basenames | ZIP input or package creation |  |
| Width | Require exactly 44 fields in each nonblank CSV record, including END; never accept the 43-column worksheet as a finished CSV | Every row |  |
| Field order | Preserve every physical position, including blank segment and DFF slots; reject additional group number, row number, request ID, status, audit, Errors or CCID columns | Every row |  |
| Ledger length | Nonblank, at most 30 characters; use exact returned Name without silently trimming or changing a supplied identifier | Position 1 | resolve_historical_rate_ledger |
| Action | Require exact INSERT or DELETE; reject UPDATE, UPSERT, blanks and translated labels | Position 2 |  |
| Segments | At least two populated slots; each populated value at most 25 characters; preserve leading zeros, interior blank positions and complete 30-slot order | Positions 3 through 32 |  |
| Period length | Nonblank and at most 15 characters | Position 33 | resolve_historical_rate_period |
| Target currency length | Nonblank and at most 15 characters | Position 34 | resolve_historical_rate_currency |
| Value type | Require exact AMOUNT or RATE | Position 35 |  |
| Numeric value | Require a finite decimal number using a period decimal separator and no grouping separators; distinguish zero from blank, reject NaN/infinity and do not derive a positivity restriction from this source | Position 36 |  |
| Null sentinel | Block $null$ pending a documented operation-specific clearing contract; the workbook's numeric helper exempts that string but does not establish its import semantics | Position 36 when supplied |  |
| Roll-forward encoding | Require YES or NO, not Y/N or booleans; the corroborating control file translates YES/NO to Y/N internally | Position 37 |  |
| DFF lengths | Category at most 30 characters and each ATTRIBUTE1 through ATTRIBUTE5 at most 150 characters; blank is permitted unless an applicable target required-field rule is known; absent configuration evidence alone does not block an otherwise blank DFF | Positions 38 through 43 |  |
| End marker | Require literal END in position 44 with no populated overflow | Every CSV row |  |
| Duplicate business keys | Block repeated ledger, full ordered segment vector, period and target currency keys within a batch, including conflicting INSERT/DELETE pairs; do not silently deduplicate | Multirow input |  |
| Named-value mapping | Map only explicitly named fields or a supplied ordered segment vector; do not guess a delimiter or collapse physical blank slots; report ambiguous mappings before package creation | Natural-language input |  |

## FBDI Column Contract

| Position | Worksheet Label | Interface Field | Required / Format |
|---|---|---|---|
| 1 | Ledger | LEDGER_NAME | Required; text, 30 |
| 2 | Action | IMPORT_ACTION_CODE | Required; INSERT or DELETE |
| 3-32 | Segment 1 through Segment 30 | SEGMENT1 through SEGMENT30 | Ordered text slots, each 25; natural account and primary balancing values required |
| 33 | Accounting Period | PERIOD_NAME | Required; text, 15 |
| 34 | Target Currency | TARGET_CURRENCY_CODE | Required; text, 15 |
| 35 | Value Type | VALUE_TYPE_CODE | Required; AMOUNT or RATE |
| 36 | Credit Amount or Rate | CREDIT_AMOUNT_RATE | Required; NUMBER |
| 37 | Roll Forward | AUTO_ROLL_FORWARD_FLAG | Required CSV value YES or NO |
| 38 | Descriptive Flexfield Category | ATTRIBUTE_CATEGORY | Optional unless configured; text, 30 |
| 39-43 | Descriptive Flexfield Segment 1 through Segment 5 | ATTRIBUTE1 through ATTRIBUTE5 | Optional unless configured; text, 150 each |
| 44 | Appended by CSV-generation macro | End-of-record marker | Required; END |

## Synthetic Golden Scenarios

These are review cases, not live Fusion test results. Example Ledger, period
Jan-26, segment values 01 and 3000, and currency USD are synthetic identifiers;
positive semantic outcomes assume matching same-environment reference and
dependency evidence. Keep all other physical segment and optional DFF slots
blank unless the scenario says otherwise.

| Scenario | Candidate / Evidence | Expected Result |
|---|---|---|
| Complete INSERT | Ledger Example Ledger; action INSERT; SEGMENT1 01; SEGMENT2 3000; period Jan-26; currency USD; value type RATE; numeric value 1.25; roll forward YES; blank DFF; END at position 44; exact references and all applicable readiness evidence | Input passes; preserve 01 as text, disclose upsert intent and return task validation evidence for Data Loader's unchanged preview |
| Newly constructed candidate | Same named values with END omitted before preparation | Structural-default node appends END before input validation; output has exactly 44 slots |
| Worksheet-width CSV | Supplied CSV has only the 43 template fields and no final marker | Reject without repairing the captured CSV |
| Invalid encoding | Complete row except roll forward Y or value type PERCENT | Reject the affected enum; do not translate silently |
| Duplicate/conflicting key | Two rows share ledger, full ordered segment vector, period and target currency, including an INSERT/DELETE pair | Reject the batch; do not deduplicate or reorder operations |
| Unrequested deletion | Complete row uses DELETE but source intent does not explicitly request deletion | Block the design gate before preview |
| Incomplete readiness | Complete row but live registration, chart-role or applicable audit/DFF evidence is missing | Block only the applicable dependency; a structurally valid row is not ready to load |
| Blank optional DFF | All six DFF fields blank, with no known applicable required-field rule | DFF dependency is not_applicable; no DFF configuration export is required |
| Supplied DFF without evidence | ATTRIBUTE1 supplied but applicable context/value-set evidence unavailable | Block DFF validation; do not treat supplied values as optional merely because the base columns are optional |
| Known required DFF omitted | Current applicable target evidence requires ATTRIBUTE1, and the input is blank | Block the missing required field, including when all DFF inputs are blank |
| Proven new INSERT | Current complete same-target application baseline proves the exact business key absent | Object auditing prerequisite is not_applicable for creation; retain attributed baseline. Post-import saved-value verification requires separately attributed exact-key evidence or a qualified executable read route; otherwise report it unavailable |
| Unverified INSERT key | Application auditing enabled; no successful exact-key absence baseline | Treat as possible upsert and retain the audit prerequisite; do not claim create-only |
| Failed lookup | Ledger or period read fails, is ambiguous or is incompletely paged | Return unresolved evidence and stop; never report global absence or submit a load |

## Coverage and Recovery Scenarios

These scenarios distinguish captured-source checks from target-read capability.
They introduce no live test result or new service.

| Scenario | Expected result |
|---|---|
| Ledger LOV resolves, but the importer has no verified role/set write grant | Input identity alone is insufficient; dependency gate blocks upload and delegates MDA/DAS checks and any authorized setup. |
| Existing set includes an extra ledger or provides only read access | Report exact effective scope; do not grant the broader set or claim import permission. Delegate a separately approved narrow set/grant through the owning skills. |
| Audit update returns HTTP 200 WARNING, or a role template is unreadable | No semantic readiness pass; preserve the API/environment blocker and required administrator action. No UI or JDBC fallback. |
| One source row, two identical duplicate-key rejection records | Report two occurrences of one product error; investigate earlier scope history. Do not assert two input rows or call unchanged source bytes a data fix. |
| Successful interface load with a skipped or uncertain product scope | Block a fresh upload until supported recovery or attributed reconciliation evidence resolves the earlier work; no empty-staging claim or automatic purge. |
| Ordinary INSERT/upsert with no native pending/saved-row API | Disclose NOT CHECKED/UNSUPPORTED target coverage before preview; do not mislabel a passed in-file duplicate check as a target duplicate check. Known unresolved prior work still blocks. |
| Create-only request needs proof the exact key is absent | Native Historical Rates read is unsupported; block the creation assertion until qualified attributed evidence or an executable approved FSCR read contract is supplied. |
| Required technical code or default source is unresolved | First-attempt design gate blocks package generation/handoff; record technical_lookup_gap and its owner rather than using an import failure for discovery. |
| A required business decision is absent | Retain business_decision separately from a technical gap; no invented action, rate, currency or roll-forward value. |
| Qualified exact-key evidence shows every requested field already matches | Design gate reports already exists and produces no duplicate create package; this is attributed evidence, not a native saved-rate GET. |
| Metadata inventory is requested for native Historical Rates FBDI | Readiness record lists all44CSV positions and metadata_xml_files as an empty list with the FBDI reason; no FSM XML is added. |
| Product succeeds with reconciled counts but audit history is empty | Report import success separately; saved rate and create-versus-update remain unverified without exact-key readback evidence. |

## Readiness Record Shape

Return the record fields defined in ora_error_handling.md together with the
candidate result. Required columns must be listed by physical position,
expanding SEGMENT1 through SEGMENT30 and each optional DFF slot. Mark no FSM
metadata XML as required for this native FBDI ZIP. Every generated/defaulted
value needs field, source position, value, derivation reason and evidence ref;
loader-managed fields must instead be listed as excluded. This validates record
shape only; the design gate owns whether evidence permits preparation/handoff.

## Task Node Inventory

| Rule ID | Owner | Purpose |
|---|---|---|
| MHR-005-APPLY-DEFAULTS | ora_defaulting_rules.md | Safe structural defaults before input checks |
| MHR-010-VALIDATE-INPUT | ora_input_validation.md | Candidate shape and field validation |
| MHR-020-RESOLVE-REFERENCES | ora_reference_lookups.md | Ledger, period and currency reads |
| MHR-030-CHECK-DEPENDENCIES | ora_dependency_readiness.md | Reference, importing access, chart, DFF, audit and prior-load recovery readiness; explicit capability coverage |
| MHR-050-ENFORCE-DESIGN | ora_design_enforcement.md | Operation and scope gates |
| MHR-060-VALIDATION-GATE | ora_error_handling.md | Completed rule evidence |
| MHR-070-RETURN-ISSUES | ora_error_handling.md | Shared failure terminal |
| MHR-080-VALIDATED | ora_error_handling.md | Successful validation terminal |

## Enterprise Data Model Boundary

The 26A interface EDM corroborates ledger length30, period/currency length15,
segment length25, context length30 and attribute length150. Preserve the
reviewed 26D workbook when a source differs: interface AUTO_ROLL_FORWARD_FLAG
uses Y/N internally, while this CSV requires YES/NO. The saved-table context
length is not the interface input limit. These are documentation cross-checks,
not SQL or a service for reading saved Historical Rates. See SKILL.md sources
and older-release gaps.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MHR-010-VALIDATE-INPUT | decision | 10 | validate_input | valid->MHR-020-RESOLVE-REFERENCES;invalid->MHR-070-RETURN-ISSUES | MHR-005-APPLY-DEFAULTS | stop | Always; validate all required fields after structural defaults for constructed rows; validate supplied CSV/ZIP without modifying bytes |
