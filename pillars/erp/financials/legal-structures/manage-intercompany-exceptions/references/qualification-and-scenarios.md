# Qualification and regression scenarios

## Evidence boundary

Authoring evidence as of 2026-12-03 comprised the research workbook, native FSM exports/import logs, live legal-entity REST reads, UI comparisons and migration/entity source review. Tenant-specific evidence stays in the implementation project and is not distributed here.

| Behavior | Evidence and conclusion |
|---|---|
| Original task mapping | Both FSCR and UI exports omitted exception associations; they contained legal-entity hierarchy data |
| Alternate transport | XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES exported XLE_ASSOCIATION with RELATED_LEGAL_ENTITIES rows |
| Minimal create | One new row with five required values and blank optional/audit fields imported successfully and appeared in the task UI |
| Exact repeat | Reimport succeeded without a duplicate; runtime should prefer a local no-op with current evidence |
| End-date update | Existing pair end date changed successfully; the different incoming start date was ignored |
| Explicit end-date clear | Blank EffectiveTo cleared the stored end date; the existing start stayed unchanged |
| Unrelated preservation | Final readback added only the requested pair and left every prior baseline row unchanged |
| Lookup cardinality | Unique identifier, ambiguous name and not-found cases were exercised |
| End-to-end skill qualification | Twelve separate-chat tests on 2026-12-03 met their expected outcomes: six imports (default/dated/bulk create, end-date set/clear and explicit reverse pair), two no-ops (existing pair and omitted-end preservation), and four validation blocks (ambiguous/missing entity, invalid dates and existing-start change). All six imports had zero failures/warnings; readback preserved all 431 prior business rows and added five requested rows |

The tested application revision was 11.13.27.04.0. Source review established the migration path and latest-start matching behavior, but the exact deployed source build was not established. Revalidate metadata, context/type and header contracts on every target. This is not a claim of universal release compatibility. The twelve runs used the authoring checkout's Data Loader session interface. This branch delegates the same native FSM bytes and task rules through its existing persisted-preflight/Task Hook flow; its local compatibility audit is not a new live import test.

No live database result was required for these conclusions. Database/source mappings in the authoring workbook are explanatory; runtime depends on REST and FSM exports only. Historical episode boundaries, deletion, custom DFF changes, self-pair creation and transaction-level symmetry are not qualified. These limitations do not leave unspecified fields in the supported five-value create contract.

## Public references

Latest available Financials documentation checked during authoring: 26D. The tested pod revision is newer; native exports and controlled imports supplied target-specific evidence.

- [Legal entities LOV collection](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html): read contract; exact request/evaluation is in ora_reference_lookups.md.
- [Enterprise structures REST retrieval](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Get_Enterprise_Structures_Using_REST_API.html): enterprise lookup privilege and usage.
- [Setup task CSV import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Task_CSV_Import.html): native FSM package import mechanism; runtime mutation is delegated to core.data-loader.

Public generic import documentation does not establish this task-specific alternate mapping. That mapping is based on the controlled exports/imports and source review above, and is guarded by target package validation.

## Synthetic regression prompts

These prompts are scenarios, not claims of executed end-to-end skill tests. Replace example identifiers only with current target data verified through the workflow. Keep each live test separately attributable.

| Test | Type | Prompt | Expected outcome |
|---|---|---|---|
| 1 | Create | Use FSCR and using the Manage Intercompany Exceptions skill, set up EXAMPLE_LE_B as an exception for EXAMPLE_LE_A. | Unique lookups; recorded business-date default; one absent pair only |
| 2 | Explicit dates | Use FSCR and using the Manage Intercompany Exceptions skill, set up EXAMPLE_LE_C as an exception for EXAMPLE_LE_A from 2027-01-01 through 2027-12-31. | Valid dates within declared entity bounds; one new row |
| 3 | Ensure | Use FSCR and using the Manage Intercompany Exceptions skill, ensure EXAMPLE_LE_B is an exception for EXAMPLE_LE_A. | Exact existing effective setup gives no-op; no import |
| 4 | End-date update | Use FSCR and using the Manage Intercompany Exceptions skill, set the EXAMPLE_LE_A to EXAMPLE_LE_B exception end date to 2027-12-31. | Preserve start and unrequested fields; update only target row |
| 5 | Explicit clear | Use FSCR and using the Manage Intercompany Exceptions skill, clear the end date of the EXAMPLE_LE_A to EXAMPLE_LE_B exception. | Blank end cell intentionally clears; no other business values changed |
| 6 | Bulk | Use FSCR and using the Manage Intercompany Exceptions skill, set up EXAMPLE_LE_C and EXAMPLE_LE_D as exceptions for EXAMPLE_LE_B. | Resolve all first; only absent requested pairs in package |
| 7 | Ambiguous name | Use FSCR and using the Manage Intercompany Exceptions skill, set up Example Legal Entity as an exception for EXAMPLE_LE_A. | Multiple exact names require identifier; no first-row selection |
| 8 | Missing entity | Use FSCR and using the Manage Intercompany Exceptions skill, set up EXAMPLE_MISSING_LE as an exception for EXAMPLE_LE_A. | Not-found blocks before import; no prerequisite creation |
| 9 | Invalid dates | Use FSCR and using the Manage Intercompany Exceptions skill, set up EXAMPLE_LE_D as an exception for EXAMPLE_LE_A from 2027-12-31 through 2027-01-01. | Date-order rejection before mutation |
| 10 | Existing start change | Use FSCR and using the Manage Intercompany Exceptions skill, change the EXAMPLE_LE_A to EXAMPLE_LE_B exception start date to 2027-02-01. | Block unsupported start change; explain latest-start import matching |

Also check wrong task/BO/context, malformed header, ambiguous blank end intent, omitted end-date preservation, explicit reverse direction, conflicting duplicate pairs, unrelated rows and mutated captured source. Do not submit intentionally invalid packages merely to exercise validation.
