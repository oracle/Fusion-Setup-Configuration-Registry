# Performance obligation identification rules — input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Rule identity | Name | Ask for a unique rule name | Match the header name exactly in the current export | Every request | |
| Grouping criterion | AttributeGroupId, Name, SourceColumnName, ObjectLevel | Ask which matching group, source document type and attribute apply | Match the detail against its parent rule and document type | Detail creation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Header identity | Reject duplicate or ambiguous rule names in the batch or current setup | Create | |
| Parent reference | Verify both the serialized parent Name and Priority against the intended header | Child row supplied | |
| Detail identity | Reject a second criterion for the same rule, group identifier and source document type | Detail row supplied | |
| Translation identity | Require an exact parent and language combination. Preserve other languages | Translation row supplied | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.INPUT | step | 10 | validate_input | success->POIR.LOOKUPS;failure->POIR.RETURN_ISSUES | none | stop | always |
