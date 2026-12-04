# AR reference REST evidence

Reviewed 2026-11-16. This is authoring evidence, not live target validation.
No Fusion requests were made. Financials 26D is the latest accessible REST
guide verified for these resources; the 27A guide was unavailable. Do not infer
target release from documentation or the REST version 11.13.18.05.

## Oracle sources

- [26D REST guide](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/index.html).
- [Financials business units](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-finbusinessunitslov-get.html), reverified 2026-11-17 through the 26D REST index: general BU identity uses finBusinessUnitsLOV, not receivablesBusinessUnitsLOV. KeywordFinder takes SearchTerm; q supports BusinessUnitId. Returned fields include BusinessUnitId, BusinessUnitName, LegalEntityId, ActiveFlag and PrimaryLedgerId. Apply the task's Financial BU Identity procedure for complete exact matching and ID verification; returned LE context does not introduce Organizations' LE-linkage requirement into assignments.
- [26D Common Features: Get all set ID sets](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html): SetCodeFinder accepts SetCode and returns SetId, SetCode and SetName. Use the selected environment's HTTPS origin even though the documentation uses an HTTP placeholder. This ADF resource uses capitalized fields; do not substitute the differently shaped BOSS resource.
- [Get all transaction types](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-transactiontypeslov-get.html): invoiceTransactionType and creditMemoTransactionType both accept Name, Description and SetName. Response fields are TransactionTypeId, Name, Description and SetName. Only TransactionTypeId is documented for q filtering.
- [Get all memo lines](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-memolineslov-get.html): memoLineSearch accepts Name, Description, SetName, TaxCode, TaxProductCategory and UOMCode. Identity is MemoLineId with Name and SetName. Only MemoLineId is documented for q filtering.
- [Intercompany Receivables Assignments](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-receivables-assignments.html): maps Intercompany type and Receivables BU to AR type and memo line. Reversal options require invoicing-enabled types. Standard processing links reversal credit memos to original invoices; option-off defaults to on-account behavior. This does not establish CSV flag encoding.

## Synthetic request shapes

Examples for future workflow-selected reads only; Core must encode parameters.
The prefix is /fscmRestApi/resources/11.13.18.05.

```text
GET <prefix>/setIdSets
finder = SetCodeFinder;SetCode=EXAMPLE_AR_SET
fields = SetId,SetCode,SetName
limit = 100
offset = 0

GET <prefix>/transactionTypesLOV
finder = invoiceTransactionType;Name=Example Invoice,SetName=Example AR Set
fields = TransactionTypeId,Name,Description,SetName
limit = 100
offset = 0

GET <prefix>/transactionTypesLOV
finder = creditMemoTransactionType;Name=Example Credit Memo,SetName=Example AR Set
fields = TransactionTypeId,Name,Description,SetName
limit = 100
offset = 0

GET <prefix>/memoLinesLOV
finder = memoLineSearch;Name=Example Services,SetName=Example AR Set
fields = MemoLineId,Name,Description,SetName
limit = 100
offset = 0
```

Match returned names/sets exactly and finish pagination. Class-specific finders
support reference classification, not every native assignment eligibility rule.
Standard versus on-account behavior is a separate assignment option.

## Assignment-specific evidence and native validation

The 2026-11-17 [assignment source review](assignment-source-evidence.md)
establishes the unique type/BU identity, negative credit-memo name mapping and
assignment-native Y/N flag representation. A declared BU set-assignment read
can verify membership with AR_TRANSACTION_TYPE and AR_MEMO_LINES separately.
Negative-name matching searches the BU-assigned type set before Common, never
assuming RaCustSetCode is its scope. The explicit 2026-11-17 developer decision
delegates remaining native eligibility to Fusion import with pending-check
warnings before unchanged Core approval. Retained lookup failures and ambiguous
identities still block. Current target access must be authorized through Core;
role membership or a documentation lookup is not proof of privilege.

REST response bounds remain distinct from FSM limits. IDs are evidence, not new
CSV columns. Preserve baseline blanks and omitted update fields; explicit CSV
clearing remains unsupported. No failed retained rule may be silently waived.

## Acceptance scenarios

| Scenario | Expected result |
|---|---|
| Invoice name matches in two sets | Require verified name/set pair and code mapping |
| Credit-memo name found only by invoice finder | Reject; no class fallback |
| CSV set code resembles SetName | Require authoritative mapping |
| Exact SetCode returns a different SetName | Use returned SetName for AR search; preserve SetCode in CSV |
| Invoice and memo line use different set codes | Resolve each independently; never reuse the first result |
| SetCodeFinder yields zero, duplicates or incomplete pages | Block before AR search; no guessed set name |
| Exact reference found, native-only eligibility unavailable | Retain identity coverage and record/display pending-native warning under the explicit delegation; do not invent a lookup |
| Partial or case-different returned name | Reject exact-match validation |
| BU keyword finder returns several candidates | Finish pagination, compare the entire exact BuName, require one identity, then verify that numeric ID and active status; never use the first or closest name |
| General Financials BU identity resolves | Preserve the CSV name and record the verified ID as evidence only; continue separate AR references and pending native eligibility without adding an organization LE predicate |
| Financials BU lookup fails or has no exact match | Block; do not silently switch endpoints, infer absence from a failed read, or waive identity under native-eligibility delegation |
| hasMore=true with empty/nonprogressing page | Failed lookup, never absence |
| Same ID has conflicting values across pages | Block inconsistent evidence |
| Negative name has ambiguous assigned-set matches | Block; do not fall back to Common or borrow invoice scope |
| Retained preflight passes, native operation eligibility pending | Require task warnings and business disclosure before unchanged Core preview; no native-success claim |
