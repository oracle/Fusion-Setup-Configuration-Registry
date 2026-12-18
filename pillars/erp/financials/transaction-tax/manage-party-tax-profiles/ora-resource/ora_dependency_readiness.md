# Manage Party Tax Profiles — Dependency Readiness

<!-- fscr-supported-operations: create -->

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Supported entity selection | Select only a scoped Party Tax Profile entity. |
| 2 | Existing owning party | The BU, LE, customer/supplier party or exact TCA site must already exist. |
| 3 | Selected-method processing | core.data-loader routes the exact approved artifact; the reviewed import/create hook resolves owner IDs. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| business_unit_exists_before_profile | Existing Business Unit | Yes | Missing Business Unit profile preparation | REST preflight + separate enterprise + FSM resolver | finBusinessUnitsLOV and verified target enterprise evidence; AM importData at load | resolve_business_unit_rest | Automatically use the unique exact-name BU, or ask for confirmation of the intended BU when multiple BUs match; automatically use its separately verified associated EnterpriseId; FSM resolves the portable pair through BusinessUnitP.BuAltKeyByName. | Block ambiguous, inaccessible or incomplete evidence. No visible match is not proof of global absence. Do not create a prerequisite or infer enterprise; retain native row skips/warnings if import resolution fails. | BU reference evidence and verified enterprise; PartyId remains import-managed |
| legal_entity_exists_before_profile | Existing Legal Entity | Yes | Missing Legal Entity profile preparation | REST preflight + FSM resolver | legalEntitiesLOV; AM importData at load | resolve_legal_entity_rest | One exact LE supplies LegalEntityIdentifier; multiple matches require user selection; retain effective dates. FSM resolves LegalEntityVO AltKey. | Missing/inaccessible/incomplete/conflicting evidence blocks preparation. Ask for correction/selection; do not create prerequisite or equate missing PTP with missing owner. | Canonical LegalEntityIdentifier; import-managed PartyId |
| third_party_exists_before_profile | Existing customer/supplier party | Yes | THIRD_PARTY REST create | Verify | resolve_third_party_name procedure or supplied verified same-target evidence | | PartyNumber must resolve to the existing owning party with customer/supplier usage. | Resolve missing/ambiguous business identity before preparation; do not create the party. | Canonical PartyNumber and verified usage |
| third_party_site_exists_before_profile | Existing exact TCA party site | Yes | THIRD_PARTY_SITE REST create | Verify | resolve_third_party_name procedure or supplied verified same-target evidence | | PartySiteNumber must identify the requested site and its verified parent. | An account/supplier-site ID or parent PTP is not the TCA site key; do not create an unrequested parent profile. | Exact PartySiteNumber and parent PartyNumber |
| third_party_profile_absence | Missing requested PTP | Yes | Third-party/site REST create | Lookup | Declared complete profile GET | find_third_party_profile | Existing profile is a skip; authorized complete zero match is create-eligible only with verified owning-party evidence. | Correct failed/incomplete lookups rather than interpreting them as absence. | Existing profile or confirmed absence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Dependency satisfied | Owning party resolves through the selected method and its evidence checks | Declared read-only checks only; creation stays in core.data-loader |
| Dependency missing | Owning party cannot be resolved | No; skip that Party Tax Profile row |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXPROFILE.CHECK_PREREQUISITE | decision | 2 | resolve_dependency | fsm_resolved->TAXPROFILE.ENFORCE_CREATE_SCOPE;rest_resolved->TAXPROFILE.FIND_PROFILE;missing->TAXPROFILE.SKIPPED_MISSING_PARTY;unknown->TAXPROFILE.BLOCKED | TAXPROFILE.VALIDATE_CREATE | stop | Create-only request; choose the declared method and verify its owning party/site |

Sources: SRC-CODE-BU-AMIMPL; SRC-CODE-LE-AMIMPL; SRC-CODE-BU-VO; SRC-CODE-LE-VO.

## FSM route prerequisites

Require fresh same-task current-data and template CSV ZIP exports before candidate construction. Check existing profiles by the resolved owning-party identity and exclude them from create-only candidates. Missing or ambiguous preflight identity blocks the affected row pending a user selection/correction or skip. Use the task-local adapter and shared validators, then `core.data-loader` FSM Task Hook, immutable preview and approval. UI searches and application saves cannot replace these prerequisites. See [the required route](../SKILL.md#required-execution-route-fsm-csv-exportimport-only).

## Intake versus dependency failure

Resolve an LE name using the declared legalEntitiesLOV preflight before export/adapter execution; automatically use one exact match or ask the user to select among multiple matches. Ask for corrected identity/evidence only when still unresolved. This is awaiting_input, not an execution failure. Reuse a supplied identifier without asking for an additional name. The owning Legal Entity is the prerequisite; its PTP is the create target. A verified absent PTP proceeds to candidate preparation when the owning LE exists. An inconclusive existence check remains distinct from either missing input or a missing owning LE.

For exact-identifier LE creates with verified zero exported profile rows, apply [Verified zero-row LE creation](../SKILL.md#verified-zero-row-le-creation) and `scripts/prepare_le_create.py`. Accept the documented empty-result CSV omission; do not ask for a PTP that does not yet exist. Use the genuine matched template for schema, retain raw absence evidence and validate the owning LE through the declared REST preflight and retain the source-backed FSM import resolver for final owner-ID resolution. Data Loader Task Hook and exact-candidate approval remain required.

For third-party name validation, apply ../references/third-party-name-validation.md before missing-profile preparation. Ask for role only when required and unknown; use role-specific owner evidence, verified canonical PartyNumber and the separate exact PTP lookup. Site-based customer zero results are not global absence.
