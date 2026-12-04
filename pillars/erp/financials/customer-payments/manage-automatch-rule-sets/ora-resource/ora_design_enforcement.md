# Score and string design

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Effectivity and scores | Compare the entered dates and three thresholds. |
| 2 | Weighted details | Check the split and the applicability of exceptions. |
| 3 | String compilation | Derive the exact two expressions for the requested detail lists. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| End provided | Error | | Start later than end | Ask for a corrected interval or explicit open end. Equal dates describe a one-day interval. | User correction |
| Minimum Match Threshold | Error | | Minimum below 60, above Customer Recommendation Threshold or above Combined Weighted Threshold | Explain which comparison failed. The entity permits equality with either upper threshold. Oracle's implementation guide recommends a lower minimum to distinguish recommendation from acceptance. Disclose equality without silently changing it. | User correction |
| Combined weights | Error | | Customer Weight + Transaction Weight + Amount Weight differs from exactly 100 | Use decimal arithmetic. Let the user decide how to redistribute a difference. | User correction |
| Amount Weight zero | Error | | An exception percentage was supplied for a disabled UI control | Ask to remove the exception or allocate a positive amount weight and rebalance. | User correction |
| Amount Weight positive | Information | | Each provided exception must meet the percentage field contract | Treat the four exceptions independently. They do not sum to 100 and can exceed the amount weight. An exact amount uses the full amount weight. Otherwise the best matching exception qualifies that component. | By request |
| New string lines | Error | | Missing or inconsistent generated expressions, or either expression exceeds the 1000-character header capacity | Regenerate from the ordered line inputs using the algorithm below. Refuse a raw user-supplied regexp override. | Rebuild derived fields |

Receivables combines the three match scores according to their weights. Choose weights that reflect how reliably the customer, reference and balance identify an invoice. The customer threshold handles customer identification. The minimum and combined thresholds control transaction recommendations and automatic application respectively. [Combined weighted thresholds](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/automatch-combined-weighted-thresholds.html) · [Amount weight exceptions](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/automatch-amount-weight-exceptions.html)

## Generate the header expressions

The UI save handler calls AutomatchRuleUIAMImpl.stampRegularExpressionOnRuleSet. The underlying AR_AUTOMATCH_PKG.GEN_REGEXP procedure builds the expressions after reading the detail rows. The FSM service instead resolves alternate keys and reads the supplied XML. Construct the same strings in the candidate, including on a header with zero children. Use this specification in the owning Run Book.

1. Process TRX and REM independently. Within each side partition the rows into FRONT and END and order each partition by ascending numeric sequence.
2. Translate ZERO to `[0]`, SPACE to `[ ]` (one literal space), ANY to `.`. Append the count in braces, such as `[0]{2}`. Use ordinary ASCII characters and decimal digits without grouping.
3. Join the FRONT fragments in ascending order with a literal vertical bar. Join the END fragments in **descending** order with a literal vertical bar, because the procedure prepends each suffix. Build `^` + front + `(.*)` + end + `$`. Keep the procedure's grouping and delimiter placement exactly. Never add a vertical bar between a partition and the capture group.
4. Write the TRX result to TransactionRegexp and the REM result to RemittanceRegexp. Both empty lists yield `^(.*)$` in both fields. The engine's nullable-count fallbacks do not supply defaults for the required UI character count.

| Synthetic scenario | Expected serialization or decision |
|---|---|
| Only TRX Front / Zero / 2 | TransactionRegexp = ^[0]{2}(.*)$, RemittanceRegexp = ^(.*)$ |
| Only REM End / Space / 1 | RemittanceRegexp = ^(.*)[ ]{1}$, TransactionRegexp = ^(.*)$ |
| TRX Front / Any / 3 and End / Zero / 2 | TransactionRegexp = ^.{3}(.*)[0]{2}$ |
| Multiple FRONT and END lines on one side | Preserve ascending FRONT and reversed END fragments. See the literal example below. |
| Same line number on TRX and REM | Distinct detail keys. Preserve each side's order. Fresh lines added interactively across both grids shared an insertion sequence on the tested form. |
| Minimum 59, or a minimum greater than either upper threshold | Reject. Minimum 60 with both upper thresholds 60 passes the entity comparison. |
| Weights 25.5, 74.5, 0 | Valid total. Leave all amount exceptions empty. |
| Positive amount weight with only one exception | Keep the other exceptions empty. Show the supplied exception separately in the preview. |

For one side with Front Zero 2, Front Space 1, End Any 3 and End Zero 1, the procedure produces `^[0]{2}|[ ]{1}(.*)[0]{1}|.{3}$`. This is an exact storage example. Replacing alternatives with concatenation changes the behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.DESIGN | decision | 30 | design_enforcement | passed->AM.SET;invalid->AM.ERROR | AM.INPUT | stop | Validate effective design and compute the two exact expressions before resolving target identities |
