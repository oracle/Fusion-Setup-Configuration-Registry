# Manage Intercompany Organizations Dependency Readiness

Optional contact validation belongs to Data Loader/Fusion import. It has no FSCR lookup dependency or pre-import eligibility receipt requirement. Secondary/third balancing values and their value-set IDs also belong to Data Loader/Fusion validation and introduce no FSCR lookup dependency or readiness receipt requirement.

Remaining primary eligibility predicates, tax-registration ownership and existing-record operation checks are delegated to Data Loader/Fusion import. Missing preflight routes introduce no dependency blocker. Required source/template mappings and retained lookups must still pass; disclose applicable pending native checks before approval.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status When Input Present | Status When Alternate Key Present | Status When Missing | Resolver | Values to Fill | User Guidance |
|---|---|---|---|---|---|---|---|---|---|
| legal_reporting_unit | Supplied legal reporting unit | Conditional | Legal reporting name or ESTABLISHMENT_ID supplied | Verify | Lookup | Blocked | validate_intercompany_legal_reporting_unit | Verified reporting-unit identity, establishment ID and legal-entity linkage receipt | Verify the supplied name/ID within the organization's LE; omit this optional input when not requested |
| legal_entity | Existing legal entity | Yes | Always | Verify | Lookup | Blocked | resolve_legal_entity | LEGAL_ENTITY_ID | Provide the legal entity ID or exact name. Let resolve_legal_entity resolve a unique name automatically and request LEGAL_ENTITY_IDENTIFIER only for duplicate name matches |
| invoice_business_units | Supplied Payables and Receivables business units | Conditional | Either BU name or ID is supplied | Verify | Lookup | Blocked | resolve_intercompany_business_units | PAY_BU_ID and/or REC_BU_ID for supplied roles only | Supply a BU linked to the organization's legal entity; names are accepted and each omitted role remains blank |
| ledger_coa_pbsv | Ledger, chart of accounts, primary balancing value set and value | Conditional | Balancing association requested | Verify | Lookup | Blocked | resolve_association_metadata | LEDGER_ID, CHART_OF_ACCOUNTS_ID, PBSV_VALUE_SET_ID, PRIMARY_BAL_SEG_VALUE | Supply the legal entity and primary value; derive the ledger and other identities through resolve_association_metadata. Omitted ledger input is not a blocker; unresolved or conflicting derived identity is. Secondary/third validation is delegated to Data Loader/Fusion |
| existing_organization | Existing intercompany organization | Yes | Before create | Verify | Verify | Blocked | resolve_existing_intercompany_organization | Existing definition or confirmed absence | Reconcile exact ID, name, and short code |
| existing_association | Existing effective-dated association | Conditional | Association create | Verify | Verify | Blocked | resolve_existing_intercompany_bsv | Existing definition or confirmed absence | Reconcile ID and organization/value/start date |
| conversion_type | Organization conversion type | Conditional | Display conversion type or EXCHANGE_RATE_TYPE supplied | Verify | Lookup | Blocked | resolve_intercompany_conversion_type | Verified internal ConversionType | Resolve the display value to its internal code; User is excluded by the UI |

## Dependency Order

| Order | Requirement | Evidence |
|---|---|---|
| 1 | Resolve the legal entity first; for a requested association, derive its primary ledger before chart and primary balancing metadata through resolve_association_metadata | Same-environment authoritative metadata |
| 2 | Each supplied BU role is resolved after the organization legal entity; organization identity and applicable technical defaults are resolved | Business-unit lookup evidence, populated task export and metadata |
| 3 | Organization existence is checked; association existence is checked only when an association row is requested | Current read-only evidence and difference report |
| 4 | Organization-only or organization-plus-association import candidate is ready | Exact task export shape and readiness gate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICORG_DEP | step | 3 | resolve_dependency | ready->ICORG_DEFAULT;blocked->ICORG_STOP | ICORG_LOOKUP | stop | Always |
