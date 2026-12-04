# Effective period input validation

Source: same-task exports plus reviewed service/EO/DDL evidence. [Evidence](../references/evidence.md) states the reusable contract and qualification limits.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Period identity | StartDate and EndDate | Return input-validation issue | Use exact date pair; do not address by Name alone | create or update |  |
| Named period | Name | Return input-validation issue | Obtain explicit desired name; preserve on unchanged update | create |  |
| Translation identity | Parent StartDate and EndDate references; Language; Name; SourceLang | Return input-validation issue | Use exact parent references and deliberate translation/provenance values | translation create |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact package shape | Require metadata plus both exact CSV members and exact header order/row width; preserve metadata bytes from fresh export | all packages |  |
| Date type | Require unambiguous date input; do not infer locale or convert arbitrary timestamps | date inputs |  |
| Name length | Declared Name length is 60 (VARCHAR2 length in supplied table excerpt; String precision reported by source review). The parent-period validator rejects names exceeding 60 characters without truncation. This is a necessary ceiling, not a guarantee of acceptance. Byte-versus-character semantics for multibyte input remain unverified; a string of 60 characters is not guaranteed accepted | parent or translation name supplied (translation checks are assisted) |  |
| Flex storage | Attribute1 through Attribute20: text maximum 150; AttributeCategory: maximum 30; AttributeDate1 through AttributeDate5: dates; AttributeNumber1 through AttributeNumber5: numbers with no invented precision or scale | DFF input supplied |  |
| Language size | Language and SourceLang have declared maximum length 4; this does not establish an allowed-value list | translations |  |
| Key immutability | Reject date-key or Language-key mutation as an ordinary update; preserve parent references | update |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.INPUT | step | 10 | validate_input | success->SSP_EFF_PRD.LOOKUPS;failure->SSP_EFF_PRD.RETURN_ISSUES | none | stop | always |
