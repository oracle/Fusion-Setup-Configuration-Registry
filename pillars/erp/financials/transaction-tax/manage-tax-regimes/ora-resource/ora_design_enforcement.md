# Manage Tax Regimes design enforcement

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


- Treat the same-task template/spec ZIP as the sole schema source for member names, header order, and metadata identity.
- Do not treat UI-required stars as established FSM requiredness until mapped to importer fields and validated.
- Do not convert screenshot-selected values into universal defaults. Record the UI display and Oracle documented defaults separately.
- Preserve package relationships and metadata; do not drop empty CSV members or invent a smaller package without code/loader evidence.
- Do not write or import until user configuration values and field encodings are known. User request to generate a local candidate does not authorize external import.
- Before Data Loader use, require the active Run Book's task binding and governed `core.data-loader` route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTR.DESIGN | decision | 5 | design_enforcement | compliant->MTR.UNRESOLVED_IMPORT_READINESS;blocked->MTR.ERROR | MTR.DEFAULTS | stop | Apply the design rules below. A compliant result requires evidence for every blocking mapping and child-row requirement. |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve requested setup pattern | Match the user-selected configuration to the documented create mapping and exact business intent. |
| 2 | Validate country and BU identities | Resolve geography and BU/PTP identities through the declared read-only lookup contracts. Ask for EnterpriseId only when those REST sources cannot derive it. |
| 3 | Validate child-row bindings | Resolve the canonical regime root and verify every child parent binding before preview. |
| 4 | Verify successful import | After a successful import, confirm expected regime subscription details; use a fresh full export when complete child-row reconciliation is needed. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| When building a requested create profile | Block | create_subscription_mapping | Required root inputs or selected owner/configuration mapping is missing | Use the documented create mapping, confirmed choice, and fresh identity lookups. Block unsupported option encodings. | Yes |
| When validating country or specific geography for the requested regime | Block | geography_resolution | Country territory identity is missing, disabled, obsolete or ambiguous, or the requested scope is not Country | Resolve through the declared territory lookup for country-only FSM; do not require geographiesLOV. Keep unmapped non-country scopes blocked. | Yes |
| When a BU-scoped profile needs identity validation | Block | resolve_bu_tax_profile_identity | BU or OU party tax profile identity is absent, ambiguous, or mismatched | Resolve BU ID by exact name from `subscriptionBusinessUnits`, falling back to active `finBusinessUnitsLOV` only when the subscription lookup has no exact row; if both REST lookups miss, allow an unambiguous user-identified target query-result name-to-ID mapping. Stop when one exact name maps to multiple distinct IDs. Resolve the matching OU PTP ID from `partyTaxProfiles`; require consistent identities. Derive EnterpriseId from subscription REST or `contractBusinessUnits.BusinessGroupId` under the confirmed mapping, then use identified target query-result BusinessGroupId evidence; if still unavailable, ask the user for EnterpriseId alone and record provenance. Never ask for BU/PTP IDs. | Yes |
| When a child row binds to ZX_TAX_REGIME.TaxRegimeCode | Block | canonical_regime_root_key | Parent binding is blank or does not resolve to exactly one canonical root. | Normalize the dotted parent binding to the canonical root key; preserve the child entity's own TaxRegimeCode. | Yes |
| After FSM reports successful regime import | Block only when expected subscription is absent from readback | verify_regime_subscription | Expected GCO/BU/LE identity, view, option, parent, or effective dates are absent or mismatched | Record process success separately from verification. Do not retry a successful import. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| create_subscription_mapping | A GCO/BU/LE create profile is requested | Mapped root, GCO, usage, subscription and detail values | Documented create mapping and current template |
| geography_resolution | Country or finer geography is selected | Exact country/geography identity and status | Approved territory/geography REST |
| resolve_bu_tax_profile_identity | BU-scoped create | BusinessUnitId, PartyTaxProfileId, PartyTypeCode, and EnterpriseId | subscriptionBusinessUnits; fallback finBusinessUnitsLOV; target query-result mapping only if unambiguous; partyTaxProfiles; contractBusinessUnits.BusinessGroupId; user input only for unresolved EnterpriseId |
| canonical_regime_root_key | Child row links to root | One canonical new TaxRegimeCode | Candidate root row |
| verify_regime_subscription | After import | Regime, owner, option, views, dates | Deployment-free BOSS `taxRegimeSubscriptionDetails` GET |
