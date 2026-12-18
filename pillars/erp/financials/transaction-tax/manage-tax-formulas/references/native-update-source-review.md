# Native formula matching: source review and execution limits

**Current lifecycle scope:** the user subsequently directed retirement by
end-dating. Clear/delete contracts are no longer required acceptance blockers.
The observations below retain the research history; they do not request a
delete route. Keep identity fixed and prepare an explicit `EffectiveTo` update
through its supported mapping and approval preview. The controlled custom GCO
Line Amount replacement test subsequently passed native import and saved-date
verification on 27 November 2026; see [the scoped result](end-date-update.md).

Code reviewed on **FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64**, through the user-approved
OpenGrok source browser on 27 November 2026. Version check: the public Financials
and Applications Common landing pages resolved to 26D; equivalence of this source
label to the selected target build is unproven. These are source observations,
not live import acceptance or saved-state verification. Internal source URLs
are excluded from reusable content.

Source root below: `fin/components/financialCommon/zx/configuration/rule/ruleService/src/oracle/apps/financials/tax/configuration/rule/ruleService/`.

## Matching a header

`applicationModule/RuleFormulaServiceAMImpl.java:533` comments out the older
header AltKey call. Lines 540–608 build six lookup values and invoke
`TaxFormulaVVO`'s `TaxFormulaVVOCriteria`:

| Lookup value | Bind variable |
|---|---|
| FormulaCode | bFormulaCode |
| EffectiveFrom | bEffectiveFrom |
| EnabledFlag | bEnabledFlag |
| Resolved ContentOwnerId | bContentOwnerId |
| TaxRegimeCode | bTaxRegimeCode |
| Tax | bTax |

`view/TaxFormulaVVO.xml:117` defines this criterion. Lines 139–194 declare
the equality predicates as optional; FormulaCode additionally sets
`GenerateIsNullClauseForBindVars=false`. Do not infer exact null matching or
unique results from optional predicates. The importer takes the first result
at lines 610–614; if no row is returned, lines 616–621 generate a new FormulaId.

These lookup values differ from the six exported child-linkage carriers: the
native lookup includes Tax and a resolved owner ID, while CSV children repeat
owner type and party number. Preserve the entire selected baseline. A changed
code/start/owner/scope is not a demonstrated rename or reassignment operation;
it may miss the original and create a new identity. No supported identity-change
candidate is established by this review.

## Children, blanks and merge

The importer propagates FormulaId to translations (628–649) and iterates detail
children (651 onward). It resolves detail alternate keys at 764–766, then calls
`MigratorHelper.readXML(..., -1, true, true)` at 780–781 and commits at 787–789.
The observed `removeChild` at 527–530 removes an error row from the incoming XML;
it is not evidence of deletion of a saved target child.

The delegated class is
`oracle.apps.setupHub.remoteApp.publicModel.migrator.MigratorHelper` (import at
line 22). Definition and file-path searches found no implementation in the
inspected label. Therefore the two boolean arguments do not establish a
CSV-to-XML null sentinel, clear-versus-preserve behavior, or a supported deletion
instruction. Do not guess their meaning. A nullable column or a blank exported
cell is insufficient evidence of update clearing.

A subsequent focused file search in `FSM_MAIN_GENERIC` also returned no
`MigratorHelper.java`. This extends the search evidence, not a claim that Oracle
has no such implementation. The Tax Statuses TC-008A record tests creation with
a blank end date; it supplies no before/nonblank-to-after/null update result to
transfer to formula clearing.

Oracle's [26D FSM update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html),
rechecked 27 November 2026, state that omitted target records are retained.
An omitted child cannot be used as a delete request. Formula-specific explicit
delete and recovery remain outside the declared FSM workflow.

## Consequences for preparation

Keep the existing nonblank numeric modifier-update mapping and all other
selected fields/children intact. Do not enable clear, delete or identity-change
submission from this source review. Under the user's current lifecycle policy,
clear/delete operations are excluded rather than prerequisites to resolve.
Identity changes remain outside the end-date test and must not rely on
source-only creation as a rename.
Each supported candidate still needs current target checks and the core Data
Loader approval preview before execution.
