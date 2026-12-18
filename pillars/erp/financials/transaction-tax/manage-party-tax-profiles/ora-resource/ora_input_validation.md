# Manage Party Tax Profiles — Input Validation

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_BUSINESS_UNIT_TAX_PROFILE::BuName, ZX_BUSINESS_UNIT_TAX_PROFILE::EnterpriseId, ZX_BUSINESS_UNIT_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::LegalEstablishmentFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::FirstPartyLeFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::RecordTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::PartyTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::WhtUseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SupplierFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CustomerFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SiteFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::InclusiveTaxFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ReportingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CollectingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SelfAssessFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEntityIdentifier, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerTrnDefaultFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::PartyTypeCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingLevelCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingRuleCode, ZX_LEGAL_ENTITY_TAX_PROFILE::InclusiveTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CollectingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::FirstPartyLeFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEstablishmentFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ReportingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SiteFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SupplierFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SelfAssessFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::WhtUseLeAsSubscriberFlag -->

Only create requests are in scope. FSM accepts ZX_BUSINESS_UNIT_TAX_PROFILE and ZX_LEGAL_ENTITY_TAX_PROFILE. REST accepts THIRD_PARTY and THIRD_PARTY_SITE through core.data-loader. Reject other types and update, upsert, end-date or delete requests. Keep the FSM header contract separate from the REST contract in ../third-party-rest-contract.json.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Business Unit adapter preflight | BuName | Block candidate if blank or duplicated in the candidate/current evidence | Use the declared finBusinessUnitsLOV REST preflight and exact local name comparison before the offline adapter; automatically use one exact matching BU and its separately verified associated EnterpriseId without confirmation. If multiple distinct BUs match, ask the user to confirm the intended BU before candidate preparation, then use its verified enterprise association. The REST BU ID is evidence only, not an EnterpriseId or import PartyId. If the same name is associated with multiple EnterpriseIds, do not select one automatically; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. | Business Unit create | preflight_business_unit_name_uniqueness |
| Business Unit FSM identity | BuName and EnterpriseId | Block FSM CSV candidate | The candidate must contain both values for the existing Business Unit; accept name-only user intake and automatically resolve the associated EnterpriseId for a unique BU or a user-selected BU. Ask only if association evidence is missing or conflicting. The FSM import hook resolves the pair. | Business Unit create | resolve_business_unit_at_import |
| Legal Entity adapter preflight | Explicit LegalEntityIdentifier, or Legal Entity Name for resolution | Ask for the unresolved identifier or selection; retain the request as awaiting_input | An explicit identifier satisfies input intake without a second name requirement. When only a name is supplied, reuse verified mapping or call resolve_legal_entity_rest; automatically use one exact match and returned identifier, or ask the user to select among multiple matches. Do not infer an identifier. | Legal Entity create | preflight_legal_entity_name_uniqueness |
| Legal Entity identity | LegalEntityIdentifier | Ask for missing user input before export/adapter execution; resume after the answer | Reuse a supplied identifier or applicable verified mapping; apply resolve_legal_entity_rest for owner validation/name resolution and ask only when unresolved or multiple matches require selection. Independently validate owning-party and profile existence. | Legal Entity create | resolve_legal_entity_at_import |
| Third-party identity | PartyTypeCode=THIRD_PARTY and canonical PartyNumber | Reuse a verified unique name mapping or ask for PartyNumber; awaiting_input is not a Fusion error | Preserve numbers as text and leading zeros. An internal PartyId or LE identifier is not an alternate input. | Third-party REST create | |
| Third-party site identity | PartyTypeCode=THIRD_PARTY_SITE and exact TCA PartySiteNumber | Ask for the exact unresolved site number; never choose a parent or another site | Verify the parent party and customer/supplier usage independently. Supplied PartyNumber/PartyName are consistency constraints. | Third-party site REST create | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Allowed entity | Accept the two FSM entities or the two declared REST party types under their own method | Every request | |
| Operation boundary | Accept create only | Every request | |
| Owning party reference | Preserve canonical business numbers; owning import/create hook derives PartyId | Every create | |
| Template integrity | Preserve exact member, headers, field count, quoting, and trailing blanks | Before packaging | |

## Business Unit nullable flags

For Business Unit Tax Profiles, these supplied settings accept `Y`, `N`, or NULL:

| Setting | FSM field |
|---|---|
| Use legal entity tax subscription | `UseLeAsSubscriberFlag` |
| Use legal entity withholding tax subscription | `WhtUseLeAsSubscriberFlag` |

Omitted, JSON null, empty or whitespace-only BU subscription input remains NULL, represented by an empty CSV cell (and an empty string in the adapter blueprint). Preserve explicit Y/N. Never write literal NULL/None or substitute N. This is a package default; verify the persisted value because Fusion may apply its own defaults. Include both NULL defaults in the proposed design and retain provenance (USER-BU-FLAG-DEFAULT-NULL-20261115). Reject other supplied codes. Apply these domains during intake/validation, including when a field awaits create-support review; a valid value alone does not establish import writability. Match fields against the genuine target template and retain existing create-support checks. This BU rule does not change third-party REST boolean handling.

## BU migration supplied-value validation

Validate populated business values even when their create support is read-only or unresolved. Keep value-domain results separate from create-support results in the EBS intake report. Apply an explicit reviewed fixed domain before the generic BU Y/N flag-code rule; extensible or undeclared domains require the remaining task validation, not a claim of target lookup membership. Preserve valid supplied values unchanged. Retain invalid values in evidence, identify their exact errors and block the design; do not repair them by omission or default substitution. A valid code does not establish BU applicability or native import writability. See [EBS BU migration](../SKILL.md#ebs-bu-migration-source-data-and-settings).

## Ignored BU/LE gross-amount field

For BU and LE profiles, ignore the later-added gross-amount input (`TaxGrossNetFlag` / `TAX_GROSS_NET_FLAG`). Do not validate its value, default it, require create-support evidence for it or populate it in new import rows. Keep the original supplied value and this standing user omission policy in evidence. Preserve genuine FSM headers/metadata and existing target records; a genuine gross-amount column remains blank in newly prepared create rows. This rule does not change the third-party/site REST `TaxGrossNetFlagCode` contract. USER-BU-LE-IGNORE-GROSS-20261115.

## Receivables assignment flag

| Setting | FSM field | Applies to |
|---|---|---|
| Assign third-party tax registration number during Receivables transaction creation | `CustomerTrnDefaultFlag` | LE profiles |

For the LE Receivables assignment field only, accept Y, N or NULL as input. Preserve explicit Y/N. Use N for an omitted value, JSON null, an empty string or whitespace-only input before validation and package preparation, so a blank-rejecting target receives N. Never serialize literal NULL/None or an empty cell for this Receivables assignment flag. Reject other supplied codes. Materialize the defaults in the proposed design, retain their provenance and verify the final CSV values. Keep genuine target-header, field applicability and create-support checks; this value-domain/default instruction does not by itself prove import writability. Do not add CustomerTrnDefaultFlag to a BU or third-party schema.

The Receivables assignment feature is documented on the Legal Entity Tax Profile: [Oracle — Third-Party Tax Registration Number Defaulting](https://docs.oracle.com/en/cloud/saas/readiness/erp/24a/fins24a/24A-fin-wn-f31246.htm). User-provided Y/N/NULL domains and N default: USER-PTP-RETAINAGE-AR-FLAGS-20261115. No live target validation was performed for this authoring change.

## Legal Entity lookup inputs

Use [LE lookup validation](../references/legal-entity-lookup-validation.md) for RoundingRuleCode -> ZX_ROUNDING_RULE, RoundingLevelCode -> ZX_ROUNDING_LEVEL and InclusiveTaxFlag -> ZX_INCLUSIVE_TAX. Validate supplied nonblank values and effective rounding defaults against enabled, date-applicable target codes; resolve unique meanings to canonical codes. No new InclusiveTaxFlag default or boolean/Y-N assumption applies. Invalid/ambiguous values or incomplete/denied lookup evidence block affected-row readiness. Field create support remains a separate check.

## Third-party name and role intake

Use [third-party name validation](../references/third-party-name-validation.md) to resolve names through customerAccountSitesLOV, suppliers or organization identity reads before offline helper intake. Reuse applicable verified identity/usage evidence. If customer/supplier role is needed but unknown, ask whether the party is a customer, supplier or both. One distinct exact party is selected automatically; multiple distinct parties require user selection. Canonical PartyNumber remains required for create. Account/site rows for one party do not create name ambiguity; supplier/account numbers are not substitutes. Keep exact TCA site identity and separate PTP existence checks.

## Third-party site names

For THIRD_PARTY_SITE PartyName and PartySiteName, use resolve_third_party_site_name and [the parent-scoped REST procedure](../references/third-party-site-name-validation.md). Validate every supplied name/number against the verified parent and site; resolve one exact linked site automatically or ask the user to select among multiple sites. Resolve canonical TCA PartySiteNumber before offline assessment. PartySiteName is validation-only and must never enter the create payload. Keep role, supported party coverage and TCA mapping verification explicit.

## Third-party lookup inputs

Apply [third-party lookup validation](../references/third-party-lookup-validation.md): RoundingRuleCode -> ZX_ROUNDING_RULE; RoundingLevelCode -> ZX_ROUNDING_LEVEL; InclusiveTaxFlag -> ZX_INCLUSIVE_TAX; TaxClassificationCode -> all of ZX_WEB_EXP_TAX_CLASSIFICATIONS, ZX_INPUT_CLASSIFICATIONS and ZX_OUTPUT_CLASSIFICATIONS. Validate supplied nonblank inputs (including false/N), exact codes or unique meanings, complete enabled/date/context evidence and classification ambiguity before readiness. No new defaults. Resolve inclusive lookup codes before mapping to the verified boolean/DAT representation; unsupported codes are a support gap, not automatic truth values.

## Third-party REST input contract

Use [the third-party REST procedure](../references/third-party-rest.md). The
request is an environment plus profile rows. PartyNumber and PartySiteNumber
are strings of at most 30 characters; PartyName is resolution/verification
context, not the create key. Preserve explicit false/N settings and leading
zeros. The offline helper accepts JSON booleans or Y/N/true/false text and
normalizes only supported business inputs. Missing required identity produces
an intake question before a live call; reuse verified mappings first.

For EBS THIRD_PARTY/SITE input, apply the REST reference's **EBS limited
migration policy** and `ebsMigrationPolicy` in the create contract. The eight
listed omissions have standing user approval; retain their values and policy
reason without asking for omission approval again. Preserve each mapped
source value, including N, rather than defaulting all rows to the example
configuration. An explicit request to retain a listed field or any other
unresolved business setting still requires support review. Verify final DAT
flags against the registered one-character Y/N representation where applicable;
do not serialize Python True/False text for those fields.

The REST create contract owns writable fields and primitive/length checks.
Validate each supplied code and country-dependent representative registration
number against supported current target evidence. A nonblank
RepresentativeRegistrationNumber requires CountryCode under the reviewed
create hook. Do not invent an additional universal required registration,
rounding or country setting for an identity-only create. Do not copy tax
registration business rules into profile settings.

Do not serialize PartyId, PartyTaxProfileId, CustomerFlag, SupplierFlag,
SiteFlag, audit/version fields, or BU subscription fields. Fusion derives the
owner IDs and role/site flags. A current loader schema must support the exact
business-number create inputs; if it demands an unevidenced ID resolver,
report that contract gap rather than asking the user to supply a system ID.
Root records require RestAction=POST. Header-only registered child sections may
remain, but child data and populated sample placeholders are outside scope.
Use the helper's validate action on the actual final ZIP, not a separate JSON
description of it. Blank derived fields are omitted from root metadata too.

## Supplied data and template-report ZIPs

Use `scripts/prepare_export_pair.py` when the user supplies a fresh task data ZIP
and its `CSVTemplateReport.zip`. This is offline preparation within the current
implementation workflow. The report contains HTML `.xls` column specifications;
it is not a machine-import template or a source of current profile rows.

```text
python3 scripts/prepare_export_pair.py --data-export <data.zip> --template-report <CSVTemplateReport.zip> --environment <ProcessEnv> --expected-release <release> --entity LE --work-dir <new-run-directory>
```

Use the exact target `ProcessEnv`, not a login alias. Select `--entity BU`,
`--entity LE`, or repeat the flag for both; omitting it selects both. Require only
the selected members and reports. Compare the export's age and scope with the
active request; ask for a refreshed export when the supplied baseline is stale
or does not cover the requested identity. Schema compatibility alone does not
establish baseline currency or target absence.

The helper requires a clean completed same-task export with matching environment
and expected release, exact CSV headers/order, source-reviewed metadata object
paths/sequences, and a matching report for each selected entity. Metadata types
must be concrete and agree with report types. Existing concrete types and
reviewed create-field lengths cannot change. Only previously unknown primitive
types are bound into `runtime-contract.json`; resolver keys, create allowlists,
defaults and validation rules stay unchanged. Report `Required` and `Alternate
Key` flags describe the export contract and do not override task intake or
create-support rules. In particular, a report's optional identity field does
not remove the skill's requirement to resolve `LegalEntityIdentifier`.

Retain the helper's outputs together:

- `source-data.zip` and `source-template-report.zip`: unchanged source snapshots.
- `scoped-current.zip`: selected genuine data members with unchanged metadata.
- `report-confirmed-schema.zip`: derived header-only schema, not an original FSM
  template-only export; metadata is copied byte for byte from the data export.
- `runtime-contract.json` and `provenance.json`: verified schema fingerprint,
  type bindings, source hashes, metadata identity, row counts and export criteria.

Use the prepared runtime contract with every `fsm_task_adapter.py` command
(`--contract <run-directory>/runtime-contract.json`) and the same contract for
Data Loader Task Hook validation. Normalize against `scoped-current.zip`, then
build and validate using `report-confirmed-schema.zip` as `--template` and the
same baseline. Preserve the runtime contract and provenance with the candidate.
Existing baseline rows are comparison evidence; the adapter emits only requested
create rows and rejects an already-existing target.

The helper reports `absenceEvaluated: false`. Review recorded export criteria
against every requested identity and perform the ordinary existence check; zero
rows in another scope do not prove absence. Missing CSVs or metadata types are
not repaired from HTML alone. Retain their evidence and follow [Verified zero-row
LE creation](../SKILL.md#verified-zero-row-le-creation) or [Scoped export
readiness](../SKILL.md#scoped-export-readiness), as applicable. These paths retain
their own evidence requirements. No preparation result authorizes upload or
proves persistence; Data Loader approval and reconciliation still apply.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXPROFILE.VALIDATE_CREATE | decision | 1 | validate_input | valid->TAXPROFILE.CHECK_PREREQUISITE;invalid->TAXPROFILE.BLOCKED | none | stop | Create-only request |

Sources: SRC-FSM-PACKAGE; SRC-CODE-BU-AMIMPL; SRC-CODE-LE-AMIMPL.

## EBS source-setting validation

For an EBS BU migration, apply [the source/settings workflow](../SKILL.md#ebs-bu-migration-source-data-and-settings) within TAXPROFILE.VALIDATE_CREATE. Read the supplied CSV and account for every populated column. Resolve source OU identity to target BU name/enterprise; exclude source technical/audit values. Preserve all explicit business values, including N flags. Map only to unique genuine template headers, then verify per-field create support, value domains and dependencies against reviewed source and the task contract. Do not confuse unresolved inherited-field evidence with confirmed non-support, drop unreviewed settings, or issue an identity-only executable design as a full EBS migration. The intake helper's blocked staging report is not an import candidate.

## Reviewed BU setting support

Code Reviewed On: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, index reviewed 2026-10-30. This source series identifier is not a target runtime acceptance claim. BusinessUnitTaxProfileVO primary entity binding, specialized BusinessUnitTaxProfileEO, inherited PartyTaxProfileEO attributes and lookup validators, and BusinessUnitTaxProfileServiceAMImpl.importData were reviewed.

- Source-backed writable inputs: `UseLeAsSubscriberFlag`, `WhtUseLeAsSubscriberFlag`, `LegalEstablishmentFlag`, `FirstPartyLeFlag`, `RecordTypeCode`, in addition to the BU name/enterprise identity. The previously reviewed tax-subscription/entity flags use the inherited ZX_YES_NO lookup validator; withholding subscription uses the declared user-provided Y/N domain as detailed in the evidence reference; RecordTypeCode uses ZX_RECORD_TYPE. FSM remains the current-environment validator. Retain the supplied MIGRATED value; do not replace it with the USER_DEFINED create default.
- Service read-only fields: `SupplierFlag`, `CustomerFlag`, `SiteFlag`, `ProcessForApplicabilityFlag`, `InclusiveTaxFlag`, `ReportingAuthorityFlag`, `CollectingAuthorityFlag`, `SelfAssessFlag`, `AllowOffsetTaxFlag`. Header presence is not input authority. Retain their source values and compare/reconcile them; never add them to an import allowlist without a reviewed import override. This is a known service restriction, not a missing inherited-source review.
- Source defaults are N for SupplierFlag/CustomerFlag/SiteFlag/ReportingAuthorityFlag/CollectingAuthorityFlag/SelfAssessFlag/AllowOffsetTaxFlag and Y for ProcessForApplicabilityFlag. InclusiveTaxFlag has no reviewed default in the inherited or specialized EO. A matching default does not establish that a read-only supplied XML value may be serialized. Any explicit derived-value handling must retain the source assertion and verify post-import persistence.

Source IDs: SRC-CODE-BU-VO; SRC-CODE-BU-EO; SRC-CODE-PTP-BASE-EO; SRC-CODE-BU-AMIMPL. Base EO: `fin/components/financialCommon/zx/configuration/party/publicModel/src/oracle/apps/financials/tax/configuration/party/publicModel/entity/PartyTaxProfileEO.xml`. Import handler resolves PartyId then delegates to MigratorHelper.readXML; no field-specific read-only override was found in the reviewed wrapper.

## EBS enterprise mapping validation

For a supplied or organization-derived EBS BusinessGroupId, resolve the corresponding target EnterpriseId using the canonical crosswalk procedure. Reject conflicting source groups, ambiguous/missing crosswalk matches, crosswalk/target-BU disagreements and one source group associated with multiple target enterprises in a migration batch. Crosswalk evidence is required; an EBS numeric ID is not a target enterprise lookup result. A verified target BU EnterpriseId may supply the crosswalk with explicit provenance. Run `ebs_bu_intake.py` before the ordinary task adapter to retain the mapping.

## BU party-type discriminator

Preserve EBS `PARTY_TYPE_CODE=OU` as FSM `PartyTypeCode=OU`. It is the fixed Business Unit discriminator, not a mutable setting. Serialize it explicitly: a blank FSM CSV value can suppress the EO default and fail target validation (observed import request176291). Require exactly OU for BU creates; reject blank or other party types before submission. For non-EBS BU creates, the adapter applies the source-backed OU create default. Do not apply OU to Legal Entity rows. Evidence: SRC-CODE-BU-EO (default OU), SRC-CODE-BU-VO, SRC-CODE-PTP-BASE-EO and live FSM import diagnostics.

Missing required identity is an intake question, not a Fusion execution error. An explicit LE identifier does not require a separate Legal Entity Name. A missing PTP is a create case once absence is verified; it is not the missing-owning-LE case. Follow [Identity intake and create-if-missing outcomes](../SKILL.md#identity-intake-and-create-if-missing-outcomes).

For exact-identifier LE creates with verified zero exported profile rows, apply [Verified zero-row LE creation](../SKILL.md#verified-zero-row-le-creation) and `scripts/prepare_le_create.py`. Accept the documented empty-result CSV omission; do not ask for a PTP that does not yet exist. Use the genuine matched template for schema, retain raw absence evidence and keep owning-LE resolution deferred to the source-backed FSM import resolver. Data Loader Task Hook and exact-candidate approval remain required.

## Target BU enterprise input aliases

Accept `EnterpriseId`/`enterpriseId` or `business_group_id`/`BUSINESS_GROUP_ID`/`BusinessGroupId` from verified **target Fusion BU evidence** as the enterprise value, normalizing the field name to FSM `EnterpriseId`. If both aliases are populated they must agree; otherwise block the conflicting identity. Preserve the value and target-BU/environment provenance. This alias rule does not turn an EBS source BusinessGroupId into a verified target enterprise; retain the source-to-target crosswalk requirement. No alias adds EnterpriseId to the finBusinessUnitsLOV response or resolves a value that was not supplied/retrieved.

## BU withholding subscription support evidence

The 2026-11-15 source review establishes `WhtUseLeAsSubscriberFlag` create support through its writable service VO binding, inherited one-character N-default attribute/setter, absence of a BU read-only override and generic import readXML path. Apply the existing user-provided Y/N/NULL domain; do not claim a field-specific lookup validator that was not found. Preserve explicit Y/N; omitted/null/blank stays NULL and is serialized as an empty CSV cell under the latest user policy. [Exact source and target acceptance boundary](../references/bu-withholding-create-support.md).

## LE Receivables assignment create support

Permit `CustomerTrnDefaultFlag` on LE create under the [reviewed VO/EO/import evidence](../references/le-receivables-assignment-create-support.md). Preserve explicit Y/N and the standing N default for omitted/null/blank input. The base EO has no declared default for this field; N comes from user policy. Verify the actual final CSV and persisted setting; source support alone is not target acceptance. Do not silently reduce a requested assignment flag to an identifier-only create.

## LE fixed discriminator create context

For LE creates, serialize `PartyTypeCode=FIRST_PARTY` explicitly under the [reviewed discriminator definitions and import path](../references/le-discriminator-create-context.md). The specialized EO/VO mark it read-only: this is fixed create context, not a general editable field. The adapter supplies the value when omitted and rejects blank, NULL, OU and other codes. Do not repair an invalid explicit value silently or extend this exception to other read-only fields. Keep `CustomerTrnDefaultFlag` Y/N handling and its N default unchanged. Require native import diagnostics and fresh verification before claiming target acceptance.

For the verified-zero-row LE helper, use its saved `runtime-contract.json` for later adapter and Task Hook archive checks. The helper binds previously unknown primitive types from the genuine matched template, checks current/template metadata compatibility, preserves source bytes and recomputes the runtime schema fingerprint. It rejects known type/path/sequence drift rather than changing metadata or the canonical type declarations.


## LE rounding and invoice-inclusive create support

Permit RoundingLevelCode, RoundingRuleCode and InclusiveTaxFlag under [the primary source evidence](../references/le-rounding-inclusive-create-support.md). Preserve explicit resolved values, use HEADER/NEAREST for omitted/null/blank rounding inputs, and add no InclusiveTaxFlag default. Enforce source string precision (rounding 30, inclusive 1), while requiring enabled/date/context-applicable target lookups ZX_ROUNDING_LEVEL / ZX_ROUNDING_RULE / user-selected ZX_INCLUSIVE_TAX separately. Native inclusive validation is ZX_YES_NO; do not replace the requested preflight lookup policy with that implementation detail. The helper must carry all effective values into the actual row; compare every supplied/defaulted field after approved import.

## BU supplied-flag create inputs

Validate the listed BU/LE flags under [the default/omission policy](../references/bu-le-fixed-create-flags.md). Preserve valid supplied Y/N; defaults apply only to omitted/null/blank. Supplied LE InclusiveTaxFlag retains ZX_INCLUSIVE_TAX lookup validation. Differing from a default is not an invalid code. Native blank acceptance is field-scoped and excludes both BU subscription fields. Invalid codes still block preparation.

## Fixed BU/LE create flags

Apply the [BU/LE flag default and omission policy](../references/bu-le-fixed-create-flags.md) before every create. Use the table's BU N/Y/NULL defaults and NULL for all listed LE flags only when omitted/null/blank; preserve valid supplied values. NULL is an empty CSV cell, never literal NULL/None. FSM may omit the listed flags under the standing policy except BU UseLeAsSubscriberFlag and WhtUseLeAsSubscriberFlag, which remain exact-retention checks. Record accepted native blanks separately without claiming retention; wrong nonblank values, missing rows and broken evidence still fail. Keep unlisted LegalEstablishmentFlag/FirstPartyLeFlag fixed context, LE lookups/defaults, existing-profile skips, Task Hook, exact-package approval and THIRD_PARTY/SITE behavior unchanged.
