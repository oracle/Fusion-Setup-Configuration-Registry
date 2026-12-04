# Manage Intercompany Organizations Defaulting Rules

## Default Values

| Business Value | Implementation Field Name If Known | Default | When to Use | Can User Override? | Why This Default Is Safe |
|---|---|---|---|---|---|
| Enabled status | ENABLED_FLAG | Y | User omits ENABLED_FLAG; confirm Y is accepted by the same-task export or supported metadata before import | Yes, with an accepted internal code | User-specified default; the import gate still verifies the physical code |
| Organization identifier behavior | INTERCO_ORG_ID | System-generated from the sequence during insertion; no preallocated value for a new organization | Organization create; retain any required template column without inventing a value | No user input required | Developer instruction on 2026-10-13; absence of the generated value is not a readiness blocker |
| Audit and concurrency fields | CREATED_BY, CREATION_DATE, LAST_UPDATED_BY, LAST_UPDATE_DATE, LAST_UPDATE_LOGIN, OBJECT_VERSION_NUMBER | System-managed; preserve authoritative existing values only as required by the supported FSM template | Create or approved existing-record operation | No arbitrary customer override | Developer-provided database structure on 2026-10-14; database NOT NULL does not require customer input for system-managed fields |
| Association identifier behavior | INTERCO_ORG_BSV_ID | Not applicable when no balancing segment association row is requested; for a requested row, follow the same-task export's identifier behavior | Only when creating a balancing segment association row | Only with authoritative evidence | An organization-only create does not need an association identifier |
| Optional secondary or third balancing values | SECONDARY_BAL_SEG_VALUE, THIRD_BAL_SEG_VALUE | Blank only when omitted for create; preserve supplied values through supported template fields. For updates, retain the template distinction between omission and explicit clearing | Requested association | Yes; Data Loader/Fusion validates supplied values. No FSCR value-set relationship receipt is required | Developer decision on 2026-10-22 delegates secondary/third validation; do not discard supplied input or fabricate SBSV_VALUE_SET_ID/TBSV_VALUE_SET_ID |
| Business units | PAY_BU_ID, REC_BU_ID | Blank only for an omitted role; a supplied name or ID uses resolve_intercompany_business_units | Organization creation; apply independently to each role | Yes, after lookup verification | Business units are optional; customer-supplied selections are not discarded |
| Prepared association ledger and primary metadata | LEDGER_ID, CHART_OF_ACCOUNTS_ID, PBSV_VALUE_SET_ID; ledger name only in a supported template field | Derived by resolve_association_metadata from the resolved organization legal entity | Requested association; derive before preparing the final source | Supplied identities must agree with the derived relationship; no independent ledger override | Developer clarification on 2026-10-22; an evidence-backed FSCR derivation, not an assumed FSM default |
| Initial concurrency version in both tables | OBJECT_VERSION_NUMBER | Database DEFAULT 1; leave version handling to the supported service/import contract | New organization or requested association only | No arbitrary override | Both verified .table files declare DEFAULT 1; this does not establish an FSM CSV default or permit resetting an existing version |
| Agent audit metadata in both tables | AGENT_TEAM_CODE, AGENT_TEAM_VERSION | No default declared; system-managed and nullable | Organization or requested association | No arbitrary customer override | Verified source columns identify the AI agent that last updated the row; do not populate fabricated provenance or add import columns without template evidence |
| UI association ledger and COA | LEDGER_ID, CHART_OF_ACCOUNTS_ID | Derived from the organization's legal entity and primary ledger through LedgerAndCoaNameVO | UI entity create outside IntercompanyOrganizationServiceAM only | Not independent UI choices | Source create method derives these fields; do not infer equivalent FSM defaults or choose arbitrarily among inconsistent mappings |
| UI association start date | START_DATE | Day after the latest applicable Fusion current date, existing association start and maximum accounting date, using the source date view | UI entity create outside IntercompanyOrganizationServiceAM only | User may choose a date that passes source validation | IntercompanyOrgBsvEOImpl.create computes this proposal; startDtValidation does not impose a blanket future-date check. Do not substitute the Windows date or apply this UI default to FSM |

## Pre-Import Derivation

| Priority | Source | Derive | Stop Condition |
|---|---|---|---|
| 1 | Validated same-task FSM export, CSV templates, ASM_SETUP_CSV_METADATA.xml | Exact members, columns, accepted codes, identifiers and default values | Export missing, wrong task, stale release, or ambiguous mapping |
| 2 | Supported read-only Fusion metadata and lookup endpoints | Existing IDs, code sets and relationships | Endpoint or privilege contract is TBD |
| 3 | Oracle functional documentation | Business behavior and required choices | Page does not establish physical import value |
| 4 | Oracle Enterprise Data Model | Schema meaning, keys and limits | Never treat database schema as proof of CSV column or default |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICORG_DEFAULT | step | 4 | apply_default | ready->ICORG_ENFORCE;unresolved->ICORG_STOP | ICORG_DEP | stop | Always |
