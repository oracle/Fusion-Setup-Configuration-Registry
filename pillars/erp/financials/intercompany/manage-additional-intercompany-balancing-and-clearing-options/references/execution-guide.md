# Manage Additional Intercompany Balancing and Clearing Options

Task `FUN_MANAGE_LEDGER_BALANCING_OPTIONS`; business object `FUN_BALANCING_INTRACOMPANY_RULE`; member `FUN_BALANCING_INTRACOMPANY_RULE.csv`.

## Mandatory and conditional import facts

| Native requirement | User input or derivation |
|---|---|
| LedgerId | Name must identify the ledger; importer derives LedgerId and COA |
| JeSourceName and JeCategoryName | Resolve target portable keys despite these CSV header names; missing target mappings can cause skipped row warnings |
| Receivable and payable CCIDs | Supply IntraReceivableSegments and IntraPayableSegments; importer derives account combinations with the ledger COA |
| StartDate | Mandatory at entity level with native DB current-time creation default |
| Legal entity | Conditional scoped selector, not universally mandatory user input; derive identifier/name consistently from target |
| ClearingBsv | Required when ClearingOption is 1A or 3M and ManyToManyOption is 1C; prohibited for ClearingOption 4E; validate BSV in target context |
| ClearingOption | Nullable input; prepareForDML converts null to 4E. Supplied nonblank code must be valid |
| BalanceByFlag and ManyToManyOption | Nullable fields; do not infer requiredness or defaults from export frequency. Validate any provided code |
| EndDate and generated fields | EndDate optional but cannot precede start day. Internal PK/version/audit are service-owned |

### Friendly code meanings

| CSV field | Native code | Accepted English meaning |
|---|---|---|
| BalanceByFlag | S | Summary net |
| BalanceByFlag | D | Detail |
| ClearingOption | 1A | Use clearing company only for intracompany journals |
| ClearingOption | 3M | Use clearing company for all many-to-many journals |
| ClearingOption | 4E | Error out if many-to-many journal |
| ManyToManyOption | 1C | Default clearing balancing segment value |
| ManyToManyOption | 2D | Default rule |
| ManyToManyOption | 2E | Manually entered clearing balancing segment value |

These are inspected seed meanings, not fuzzy aliases or a claim that every
combination is functionally applicable. The PDF does not describe 2D in its
listed examples; retain the seed value but verify its target behavior before
making functional claims. Unknown/localized labels require target mapping.

Native alternative key: StructureId, LedgerId, LeId, JeSourceName,
JeCategoryName, StartDate, EndDate. These are resolved identity attributes,
not literal CSV headers. Check all resolved selectors against the fresh target export before creation.

Source references below the base directory:

- `model/entity/BalancingIntracompanyRuleEO.xml`: required ledger/source/category
  near 241/274/313, accounts near 468/497, start near 539, alternative key near
  950, conditional clearing validators near 1023.
- `model/entity/BalancingIntracompanyRuleEOImpl.java`: null clearing default near
  1015; overlap check near 1079; end-date validation near 1317; BSV check near 1344.
- `balancingIntracompanyRuleService/applicationModule/BalancingIntracompanyRuleServiceAMImpl.java`:
  import near 349; ledger-to-COA near 390; missing ledger/source/category skip
  near 587; account resolution near 640; existing-key update near 734 and readXML 751.
- `fusionapps/fin/fun/db/data/FinFunIntercoAccounting/StandardLookupTypeSD.xml`:
  seeded meanings for balance/clearing/many-to-many options.
- Supplied native package has 40 columns and 92 rows; all have both accounts,
  14 have ClearingBsv and 74 omit ManyToManyOption. Frequencies establish no rule.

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

## Ledger accounts and clearing value

During ICBO.RESOLVE_REFERENCES resolve Name to one ledger and match its
ChartOfAccountsId to the enabled chart's StructureInstanceNumber. Use this
ledger chart for both IntraReceivableSegments and IntraPayableSegments.
Follow the [account evidence procedure](../../references/account-evidence.md)
to obtain the physical slot order and verify the combination and segment values
for the effective dates. Verify any named legal entity through LedgerFinder.

Normalize the clearing option codes and apply validate_clearing. For a supplied
specific ClearingBsv use the same populated chart configuration export. In
ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_SEGMENT_LABEL.csv match application 101,
GL#, the ledger's StructureCode and SegmentLabelCode GL_BALANCING. Join its
segment code to the ledger chart's resolved instance layout to identify the
primary balancing ValueSetCode. Query that exact set and its child values
through the declared GETs. Call resolve_clearing_value_set and require one
exact text value in the returned set. Preserve leading zeros. The native
validator checks value membership and also recognizes its All Other sentinel;
preserve that sentinel only when explicitly selected and supported by the
target input. A blank allowed by the normalized options skips this lookup.
A clearing value does not require from/to PBSV owners. Report a missing or
ambiguous value with the input row, ledger, chart, value set and supplied value.
Keep account eligibility checks independent of clearing-value membership.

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

Normalize selected code labels with `native_code`, then call `validate_clearing` on the proposed new row. Use `prepare_create_rows` to apply the interval check only to new rows after repeat classification. If creation relies on an unresolved native date default, keep overlap verification pending. The checks do not change the supplied row. Target account eligibility, clearing value membership, portable key resolution and importer acceptance still require their declared evidence. [Local business rules](../../scripts/business_rules.py)
