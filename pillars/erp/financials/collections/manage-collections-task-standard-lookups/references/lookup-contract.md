# Lookup code business contract

Identity is exact LookupType, ViewApplicationId and LookupCode, with explicit
SetCode resolved where applicable. Preserve case and exact existing codes,
including legacy embedded spaces. New codes must not contain whitespace.
Normalize numeric view/set IDs for comparison across REST framework versions;
never manufacture opaque resource keys. SetCode is business scope, not an
advertised top-level generic lookup-code POST/PATCH attribute. Resolve the set
and expanded DFF SetId through Core; do not invent a body property or set default.

Create requires Meaning and explicit EnabledFlag. Meaning has maximum length 80,
Description 240 and Tag 150. EnabledFlag is Y/N. DisplaySequence is an integer
with at most 18 digits. Dates must be complete real ISO yyyy-mm-dd dates; compare
the effective merged start/end dates on updates. Omitted fields preserve current
values. Explicit null/blank clearing is unqualified and rejected.

System-level parents are protected. User-level parents permit only changes
appropriate to this task and its consumer. Extensible parents permit insertion;
tag updates are prohibited, and enablement/date changes on predefined rows are
prohibited. Unknown predefined provenance must not be treated as customer data.
The helper conservatively limits predefined Extensible updates to Meaning and
Description; DisplaySequence on these rows needs independent qualification.
Do not change seeded task lifecycle statuses even if technically editable.

The offline observation requires current/taskScopeVerified/consumerVerified/
writePrivilegeVerified booleans, exact task, and a unique parent matching type,
numeric view and explicit set. Each parent supplies moduleApplicationCode=IEX,
customizationLevel, verified setId, complete codes and update baselines. These
are consistency inputs supplied by the caller. They prove no provenance or
effective access. The workflow must establish those facts independently.

Duplicate creates, missing/no-op updates, conflicting operations for one identity,
protected fields, invalid dates and unresolved prerequisites stop preview.
Atomic preflight means all rows are checked first; sequential HTTP writes have
no established transactional rollback. Neither the input-byte bound nor a tested
batch size is a supported product maximum.

Sources: current genericLookups describe metadata through Core; delivered Sales
Activity Standard Lookups and Expenses Lookup Types; Oracle
[26D overview of lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-lookups.html)
and [26D generic lookup REST reference](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html).
Latest 26D source reviewed 2026-12-03; runtime behavior and privileges remain
environment-specific. Catalog export flags do not establish a REST write contract.

## Explicit FSM route boundary

For an explicit import request use fsm-import-workflow.md and
fsm-package-contract.md. Routine Apps Common operations retain this contract;
there is no automatic route fallback or transfer of another route's approval.
CSV headers, field types, blank handling, set binding and topology derive from
the exact task's evidence, never by translating REST JSON property names.
