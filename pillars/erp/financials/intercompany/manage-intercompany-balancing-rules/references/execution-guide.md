# Manage Intercompany Balancing Rules

Task `FUN_MANAGE_INTERCOMPANY_BALANCING_RULES`; business object `FUN_BALANCING_INTERCOMPANY_RULE`; member `FUN_BALANCING_INTERCOMPANY_RULE.csv`.

## Mandatory and conditional import facts

| Native requirement | User input or derivation |
|---|---|
| DrCcid and CrCcid are mandatory entity fields | Supply debit/credit account segments; importer derives CCIDs. Both CrSegments and DrSegments resolve with the FROM COA, including when a to-COA is present |
| StartDate is mandatory at entity level | Native creation default is DB transaction current time; supplied dates must use target format |
| From/to structure | Derive application/key-flex/StructureInstanceCode from target metadata and scope; never ask users to supply numeric structure IDs merely because entity fields exist |
| Ledger/LE/BSV scope | Ledger required at ledger, LE and BSV rule levels. LE level requires both sides and at least one specific LE; BSV level requires both BSVs and not both All Other |
| Source/category versus transaction type | Normal journal mode and transaction-type mode are mutually consistent alternatives. Native internal type -2 belongs to journal mode; source/category None belongs to native type >= -1. Resolve native portable names/codes rather than putting these numeric sentinels in CSV |
| Effective dates and duplicates | EndDate optional; same-day end/start allowed; overlapping active rule intervals rejected, including touching endpoints |
| Generated fields | Internal PK, version and audit requirements are not additional mandatory user inputs |

Native alternative key: FromStructureId, ToStructureId, FromLedgerId,
ToLedgerId, FromLeId, ToLeId, JeSourceName, JeCategoryName, StartDate, EndDate,
TrxTypeId, DrBsv, CrBsv. These are resolved native identity attributes, not a list
of CSV headers. Use the resolved selectors to check for an existing rule before creation.

Source references below the base directory:

- `model/entity/BalancingIntercompanyRuleEO.xml`: mandatory account fields near
  lines 630/650; alternative key near 1111; scope and reference validators from 1172.
- `model/entity/BalancingIntercompanyRuleEOImpl.java`: overlap validator near
  1428; defaults near 1630; precedence assigned in prepareForDML.
- `balancingIntercompanyRuleService/applicationModule/BalancingIntercompanyRuleServiceAMImpl.java`:
  importData near 294; portable journal keys, ledger/LE/type/structure reference
  resolution; both accounts use FromStructureId near 672; existing-key update
  near 827 followed by readXML near 835.
- Service VO serializes SEGMENT1 through SEGMENT30 using chr(010), including
  trailing LF. Supplied package has 53 headers and 305 rows; these sample counts
  are not import cardinality requirements.

## Input preparation and execution

1. Enter through the implementation router, select the existing project and target,
   and require explicit create intent for every row. Reject edits, clears, end-dating and deletes before target lookups. Use existing client identity and
   privilege checks. These developer-authored rules do not authorize a live run.
2. Export this task from the selected target using
   `shared.setup-export.task-level-export`. Keep the immutable source in the
   project's `exports/` directory. Inspect metadata and headers before preparing
   a separate working artifact. A package from another environment is input
   evidence, not a target baseline. Do not reconstruct metadata from a fixture.
3. Resolve friendly selectors from target evidence. Require exact, unique,
   consistent matches across all supplied selectors, complete pagination, and
   eligibility for the selected scope. Never use first match or numeric IDs from
   another environment. No match is a blocker, not authorization to create setup.
4. Check every proposed key against the fresh target export and other proposed rows. Call prepare_create_rows from ../../scripts/business_rules.py before packaging. It filters repeats before validating the remaining intervals. Unspecified creation values use supported
   native defaults. A blank CSV cell is not necessarily equivalent to an omitted
   XML attribute; verify the target template/default behavior before relying on
   that distinction. Never fabricate a date or hidden sentinel to make a row pass.
5. Normalize explicit changes, validate dependencies and design, and prepare only
   requested rows with the exact native header order and supported metadata.
   Use the target template conventions for generated fields. Keep the original export intact.
6. Build the normal task-node plan with the parent functional-area path and exact
   setup-task name. Run the nine-node graph, following declared outcomes. A
   structural `ready` result is not runtime readiness. Exclude individual invalid rows and continue the graph for the accepted subset. Shared baseline, privilege or artifact failures block the handoff.
7. Hand the prepared native artifact to `core.data-loader` with FSM mode and exact
   task identity. Follow the release Data Loader workflow to persist the exact
   upload artifact and preflight envelope, validate it through Task Hook, and
   render the loader preview. On approval, let Data Loader submit the saved
   artifact using its approved preflight envelope and bound task-validation
   envelope. Preserve the Run Book and environment binding. Never resupply
   source files or rebuild the approved ZIP. A changed artifact or invalid
   approval binding requires a fresh preflight and preview.
8. Record process status/logs and row outcomes. Re-export the same scope from the
   same target through the shared workflow and compare normalized identities,
   requested values, baseline rows and row counts. Any row unexpectedly skipped by FSM,
   warning or mismatch prevents full-success reporting. Native import success
   does not prove a functional journal outcome. Reconcile uncertain submissions
   by status and read-back; never automatically replay an import.

Persist sanitized rule/node outcomes, package fingerprints and evidence references
in the active project, with the manifest's run/token records. Keep native data in
untracked project artifacts. Never expose credentials or full setup values in
routine diagnostics. This task does not create a new implementation project when
used solely for repository development.

## Friendly values and target-derived identifiers

| Input | Target authority and conversion | Stop condition |
|---|---|---|
| COA name | Documented chartOfAccountsLOV gives StructureInstanceCode and StructureInstanceNumber. Match ledger ChartOfAccountsId to StructureInstanceNumber. StructureInstanceId is a different identifier | Missing, disabled, ambiguous or inconsistent COA; never infer a code from its display name |
| Ledger name | Documented ledgersLOV resolves Name, LedgerId, ChartOfAccountsId and category; use actual ledger, not ledger set | Missing or inconsistent ledger/COA/category |
| Legal entity name | Documented legalEntitiesLOV resolves LegalEntityIdentifier separately from numeric LegalEntityId; LedgerFinder verifies ledger membership where required | Duplicate name, missing required portable identifier, inconsistent identifier/name or membership |
| Journal source/category | Native importer resolves JeSourceKey/JeCategoryKey although CSV columns are named JeSourceName/JeCategoryName. Use target-native portable-key mapping | REST JeCategoryName or display name alone is insufficient proof of exported key; do not guess |
| Transaction type | Resolve exact target native transaction-type name/code pair from supported target evidence | Missing or ambiguous code/name; internal numeric ID is not CSV input |
| Account combination | Explicit delimiter or native newline values plus target COA segment order and physical slot mapping | Unknown mapping, ambiguous delimiter, wrong count or invalid target segment value |

During ICBR.RESOLVE_REFERENCES follow the [target evidence procedure](target-evidence.md)
for chart layout, delimited accounts, dated posting eligibility and specific PBSV owners.
Use the core REST client and populated shared task exports named there. Resolve
portable journal and transaction-type keys from target-native evidence.

## Account serialization

The supported explicit delimiters are hyphen (`-`), period (`.`), slash (`/`),
colon (`:`), semicolon (`;`), pipe (`|`), tilde (`~`), underscore (`_`) and one
space (` `). Split directly by the selected delimiter. Do not collapse empty
pieces, trim segment values, convert to numbers or strip leading zeros. When
values contain hyphens, select a different delimiter rather than guessing.

The inspected native service serializes 30 physical `SEGMENTn` slots separated
by actual LF, including unused blank slots and a final LF. For a six-segment
contiguous COA, `01-000-1000-0000-000-00` becomes six populated LF-separated
slots followed by the remaining blank slots. Preserve an already-native cell;
do not write literal backslash-n text. Use a real CSV writer so embedded newlines
are quoted. `../../scripts/balancing_input.py:segment_lines` handles the direct split
and padding with caller-supplied verified slot mapping. It checks shape, not
account existence, active dates, posting eligibility or balancing semantics.

## Existing rules and repeat submissions

Follow the [row disposition procedure](../../references/row-dispositions.md). Preserve source positions for accepted creates, verified repeats and rejected records. Send only the accepted subset to Data Loader. After an uncertain submission, reconcile by status and same-scope re-export before retrying.

## Evidence and release boundary

Source inspected read-only on 2026-11-20 in ADE view
`tuslnu_bug_40080369_view`, label
`FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261119.0600.S`.
Base source directory:
`fusionapps/fin/components/ledger/fun/intercompanyAccounting/model/src/oracle/apps/financials/commonModules/intercompanyAccounting/`.
Native exports supplied for both tasks identify release `11.13.27.04.0`; only
schema and shape facts are retained here, not original setup rows. Development
source, export release and selected target release are separate evidence.

Latest accessible public REST documentation checked for this work was Oracle
Financials 26D (October 2026); 27A topic access was unavailable. These older
contracts must be checked against the selected target before live use:

- [Chart of accounts LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html)
- [Ledgers LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html)
- [Legal entities LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html)
- [Journal categories LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html): internal/display fields do not establish a portable FSM key.

Functional reference: user-supplied PDF of
Intercompany Balancing Troubleshooting Guide & FAQs (source page 2197733895),
53 pages, especially pages 4–5, 29 and 31–34. The supplied PDF was read locally;
Confluence retrieval was unavailable. Functional expectations below are synthetic
and arithmetically checked; do not copy inconsistent example totals from the PDF.

After Core archive validation, call `inspect_task_archive` on the same ZIP, following the [row disposition procedure](../../references/row-dispositions.md). It checks the native export metadata, task identity and CSV shape;
it is not a ZIP parser, a target-release compatibility check or an import gate.

## Executable preparation checks

Call `validate_accounts(row, ("DrSegments", "CrSegments"))`, then `validate_scope` and `validate_source_mode` on target-resolved identities. Use `prepare_create_rows` to apply the interval check only to new rows after repeat classification. If creation relies on an unresolved native date default, keep overlap verification pending. The checks do not change the supplied row. Target account eligibility, BSV assignments, portable key resolution and importer acceptance still require their declared evidence. [Local business rules](../../scripts/business_rules.py)
