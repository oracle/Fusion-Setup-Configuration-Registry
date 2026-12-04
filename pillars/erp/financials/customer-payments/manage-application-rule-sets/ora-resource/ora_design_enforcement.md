# Allocation and freeze rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate every detail | Apply the line-type and tax pairing to ordinary and overapplication rows. |
| 2 | Validate rule structure | Separate ordinary allocation from the automatic residual step. |
| 3 | Evaluate freeze | Evaluate the complete hierarchy when Freeze is selected. Show incomplete allocations as drafts when Freeze is clear. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every detail | Error | | LINE paired with NONE, or FREIGHT or CHARGES paired with anything except NONE | For Line choose Before, After or Prorate. For Freight and Charges choose None. | User correction |
| Every set | Error | | Missing or duplicated automatic rule, user-defined overapplication flag, or additional overapplication details | Keep one residual rule with one detail. Its type and valid treatment can be selected independently of the ordinary Line treatment. | Rebuild generated structure |
| Frozen set | Error | | Zero ordinary rules, or LINE, FREIGHT or CHARGES absent or repeated across ordinary details | Include each of the three types exactly once across ordinary rules. Exclude the overapplication detail when counting coverage. | User correction |
| Frozen set | Error | | Any rule, including overapplication, has other than one rounding detail selected | Pick exactly one recipient per rule. Separate single-type rules each need their own recipient. | User correction |
| Unfrozen draft | Information | | No freeze-only blocker for incomplete ordinary coverage or pending rounding choice | Show what remains before freeze. Preserve an explicit draft rather than manufacturing lines, freight or charges. | By request |
| Freeze requested | Disclosure | | Decision or resulting compilation status unresolved | Explain that Fusion compiles the set on freeze and prevents subsequent editing. Show the consequence before Data Loader approval. | By request |

After open components are exhausted, the residual step is logically last. A transaction type permitting overapplication can acquire a negative balance. Otherwise a residual can remain unapplied or on account. Lockbox uses AutoCash rules for its remaining amount. Assignment to transaction types, system options and accounting activity is outside this CREATE. [Oracle rules](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/rules-of-the-application-rule-set.html) · [Rounding correction](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-can-i-use-the-rounding-correction.html)

## Verification cases

For mixed-sign transactions, the payment reduces eligible components with the same sign. For example, a positive receipt can reduce positive tax and freight while leaving a negative line balance untouched. This affects the allocation explanation and introduces no extra CSV field. [Mixed-sign example](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/example-of-using-application-rules-with-transactions-with-mixed.html)

| Scenario | Expected result | Evidence |
|---|---|---|
| Unfrozen set with one ordinary Line / Before / rounding selected | Saves with sequence 1 and a separate residual row | Saved and reopened in FSM |
| Attempt to freeze that partial ordinary allocation | Missing Freight and Charges blocks freeze, AR-856268 | Observed on the saved test without changing it |
| One rule grouping Line, Freight and Charges | Freeze requires one rounding recipient across all three details | Entity freeze validator and exported complete grouped pattern |
| Two or three ordinary groups | One rounding recipient in each group and one in the residual rule | Entity freeze validator and complete separate-rule patterns |
| Complete line coverage, zero or multiple rounding recipients in one group | Freeze fails AR_APP_RULE_FREEZE_ROUND | Entity validator |
| Ordinary Line with None, or Freight or Charges with Before, After or Prorate | Reject the pairing even if the dropdown presents it | Detail entity AR_INVALID_LINE_TAX_COMB |
| Draft with repeated component details | Identical detail keys conflict even while unfrozen. Repetition of a line type across ordinary rules prevents freeze. | Detail alternate key and freeze validation |
| Overapplication only | Represent an explicitly requested unfrozen draft with the generated rule and its detail. It fails freeze. | Create form initialization, export and entity validators |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.DESIGN | decision | 30 | design_enforcement | passed->ARS.READ_NAMES;invalid->ARS.ERROR | ARS.INPUT | stop | Apply the rules for the requested draft or frozen state |
