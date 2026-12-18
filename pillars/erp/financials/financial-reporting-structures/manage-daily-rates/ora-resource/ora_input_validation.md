# Input and interval validation

Require distinct eligible monetary currencies and the exact existing user conversion type. Accept exact decimal text for rates. Forward and supplied inverse must be positive and finite. Reject reversed periods. The inspected native check rejects a truncated end-minus-start difference of 367 or greater. Test both sides of this boundary after a release change. A native default inverse uses ROUND(1 / conversion_rate, 38); leave the CSV inverse blank when omitted. Resolve the type’s inverse enforcement and protected/system-derived rates before accepting an explicit override. Use the permitted precision for that target’s rate definition; stop on unresolved precision or enforcement. For every supplied DFF resolve context, segment, valid values, datatype and configured size on the target. Carry forward known attributes on update. When stored attributes are unknown, preview the supplied values and blank remaining columns, which clear existing values on replacement. If directional values cannot both be preserved in one row, report that day. Never silently discard supplemental columns, formulas, or a request to clear a value.

Classify each pair/type/day against both stored directions. For create, skip identical days and reject replacements. For update, skip identical days and reject missing rates. Treat opposite-direction submissions for the same day as competing records. Reject each competing eligible day and continue independent records. At each decision, carry forward the independently verified rows and days. Take the blocked transition only when no eligible scope remains or a shared prerequisite (such as target identity or registration) fails.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Currency pair | Two distinct codes or exact names | Reject the affected input | Resolve both against target currency definitions | Every row | resolve_daily_currency |
| Rate type | Existing user name or identifier | Reject the affected input | Resolve the target user-facing rate type | Every row | resolve_daily_rate_type |
| Source data | Create/update intent, date or range, exact forward rate | Report the source position and affected field | Use the supplied values and workbook's native field order | Every row | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GLDR.INPUT | step | 1 | validate_input | valid->GLDR.CURRENCY;blocked->GLDR.STOP | none | stop | Each input or selected workbook row |
