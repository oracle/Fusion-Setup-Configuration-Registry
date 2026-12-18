# Attachment category input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Category identity | CategoryName | Block preparation | Request exact code | Every category or pair |  |
| Creation values | UserName; registered PJB ApplicationId and eligible ModuleId before package preparation | Block unresolved preparation | Verify the application registry and module through the declared taxonomy lookup; user-supplied ApplicationId is optional and must agree when provided | New custom category |  |
| Association identity | EntityName | Block association | Request intended existing page entity | Explicit association addition |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| CategoryName | Require nonempty string of at most 30 characters; reject null, empty and whitespace-only; no silent trimming or case conversion | Every row |  |
| UserName | Require nonempty string up to 255 on create; omit whole column to preserve on update; included null/blank fails | Create or requested name update |  |
| Description | Optional nonblank string up to 2000; omission has no default and preserves an existing value on update; whitespace-only requires clarification; reject explicit blank/null as unsupported clearing before native preparation | Description supplied |  |
| ModuleId and ApplicationId | Creation requires nonblank verified values; ModuleId string up to 32; ApplicationId native integer; reject invented IDs | Create |  |
| EntityName | Require exact nonempty existing entity name; internal numeric identity is not native CSV input | Pair addition |  |
| Native shape | Require target metadata and exact native members/order; reject duplicate category keys/pairs, truncated rows and unknown business columns; omit system-managed audit columns | Native source |  |
| Column presence | Retain omitted versus included-blank intention per file; split incompatible column sets; never serialize JSON null as literal NULL | All records |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.INPUT | step | 10 | validate_input | passed->PCAC.LOOKUPS;failed->RETURN_ISSUES | none | stop | Every request |
