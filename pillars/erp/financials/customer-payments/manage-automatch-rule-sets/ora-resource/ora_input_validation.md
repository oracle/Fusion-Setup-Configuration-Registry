# Business input contract

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Identity and effectivity | Set, Name, Start Date after defaulting, Active after defaulting | Ask for the missing selections | Offer set lookup by code or display name. Preserve spelling. Collect optional description and explicit end date or open-ended intent. | Every header | |
| Recommendation score | Customer Recommendation Threshold, Minimum Match Threshold, Combined Weighted Threshold, Days of Closed Invoices Threshold | Ask for each missing business choice together | Ask what qualifies a customer, a proposed match, automatic application, and how far back closed invoices should participate | Every header | |
| Relative importance | Customer Weight, Transaction Weight, Amount Weight | Ask for the three-part split | Retain explicit zeros. Show the calculated total. | Every header | |
| Amount exceptions | Optional Net of Tax, Net of Tax and Freight, Net of Freight, Unearned Discount percentages | Leave each unspecified exception empty | Ask which differences should qualify when the full balance does not match | Positive amount weight | |
| String handling | Side, location, value, number of characters, order | Ask only for incomplete requested lines | Keep separate ordered Transaction and Remittance lists. Accept neither, either, or both. | Each requested line | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Nonblank Name up to 30 characters. Optional Description up to 100. Report candidate name collisions across the entire batch, including different reference sets. | Header | |
| Dates and active state | Parse actual calendar dates using the target date context. Start required, End optional. Map checked/Yes to Y and unchecked/No to N. Reject any other input flag. | Header | |
| Percentages | Accept finite decimal percentages on the 0–100 scale. Preserve valid decimals and explicit zeros. Customer and combined thresholds have entity scale 2. Reject unrepresentable values rather than rounding them silently. | Scores, weights and enabled exceptions | |
| Counts | Closed-invoice lookback is a nonnegative whole number of days. A strip request specifies a positive whole number of characters. Reject fractional counts, missing requested lengths and nonnumeric values. | Days and requested lines | |
| String row | Use Transaction = TRX or Remittance = REM. Front = FRONT. End or Back = END. Zero = ZERO, Space or Empty Spaces = SPACE, Any = ANY. Each row must specify one value from each group. | Detail | |
| Line identity | Positive whole positions unique within each Name and StringTypeCode. Preserve order within each side and accept gaps. For a new design derive positions in UI insertion order as described in the defaulting rules. Resolve contradictory supplied order before preview. | Detail and batch | |

The three header scores map to CustomerThreshold, MinMatchThreshold and TransactionThreshold respectively. TransactionWeight is the transaction component's weight. The closed-invoice lookback is separate from the receipt-age setting on system options. [Oracle scoring](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-automatch-recommendations-are-calculated.html) · [String handling](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-automatch-string-handling-works.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.INPUT | decision | 20 | validate_input | valid->AM.DESIGN;invalid->AM.ERROR | AM.DEFAULT | stop | Validate each normalized header and its own two ordered lists |
