# Manage Party Tax Profiles — Design Enforcement

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_BUSINESS_UNIT_TAX_PROFILE::BuName, ZX_BUSINESS_UNIT_TAX_PROFILE::EnterpriseId, ZX_BUSINESS_UNIT_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::LegalEstablishmentFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::FirstPartyLeFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::RecordTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::PartyTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::WhtUseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SupplierFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CustomerFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SiteFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::InclusiveTaxFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ReportingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CollectingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SelfAssessFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEntityIdentifier, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerTrnDefaultFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::PartyTypeCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingLevelCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingRuleCode, ZX_LEGAL_ENTITY_TAX_PROFILE::InclusiveTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CollectingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::FirstPartyLeFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEstablishmentFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ReportingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SiteFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SupplierFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SelfAssessFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::WhtUseLeAsSubscriberFlag -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm scope | BU/LE creates use FSM; THIRD_PARTY/SITE creates use REST Data Loader. |
| 2 | Confirm template | Use the selected method's exact current template and supported create contract. |
| 3 | Preserve import ownership | The import/create hook derives IDs; omit system-managed and server-derived inputs. |
| 4 | Preserve failure behavior | Skip a missing-prerequisite row; do not create the prerequisite or retry automatically. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | | Party type or method is outside the four declared profile types and their route contracts | Correct the type/method; no automatic fallback. | No |
| Every request | Error | | Operation is update, upsert, end-date, or delete | Reject request; deliverable is create-only. | No |
| Scoped create | Error | | Candidate serializes PartyId, audit fields, or ObjectVersionNumber | Remove system-managed values. | Yes |
| Missing owning party | Error | | Flow would create prerequisite or retry automatically | Import owning party first; leave profile row skipped. | No |
| Ambiguous Business Unit name | Error | | BuName is associated with more than one EnterpriseId during adapter preflight | Do not infer EnterpriseId or construct a CSV candidate; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. | No |
| Ambiguous Legal Entity name | Error | | Legal Entity Name is associated with more than one LegalEntityIdentifier during adapter preflight | Do not infer LegalEntityIdentifier or construct a CSV candidate; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. | No |

## BU reference preflight

For a missing BU profile, require the declared finBusinessUnitsLOV read and separate verified EnterpriseId association before FSM candidate preparation; see ../references/business-unit-rest-validation.md. Automatically select a unique exact-name BU and use its separately verified associated EnterpriseId without confirmation. If multiple distinct BUs match, ask the user to confirm the intended BU, then use that BU’s verified enterprise association. A BU match alone does not prove enterprise association or profile existence. Block ambiguous, forbidden, failed or incomplete evidence; do not treat it as absence or bypass it with UI/another API. Do not invent an active-only rule or enterprise value. Keep the offline adapter, supported FSM fields, final Task Hook and Data Loader approval; no new direct-write route or CSV ID field is introduced.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXPROFILE.ENFORCE_CREATE_SCOPE | decision | 4 | design_enforcement | compliant->TAXPROFILE.DONESTATIC;blocked->TAXPROFILE.BLOCKED | TAXPROFILE.CHECK_PREREQUISITE | stop | Create-only request; REST also requires completed exact profile lookup and final-archive semantic validation |

Sources: SRC-FSM-PACKAGE; SRC-CODE-BU-AMIMPL; SRC-CODE-LE-AMIMPL; SRC-CODE-BU-EO; SRC-CODE-LE-EO.

## Execution boundary by method

Apply [the BU/LE FSM route](../SKILL.md#required-execution-route-fsm-csv-exportimport-only) or the declared [third-party REST route](../references/third-party-rest.md) within TAXPROFILE.ENFORCE_CREATE_SCOPE. Block application UI saves, ambiguous identity selection, alternate loaders and task-local direct REST/database writes. BU/LE require task-matched FSM evidence and an adapter-validated ZIP. THIRD_PARTY/SITE require independent owner/site evidence, complete exact profile lookup, current registered loader contract and an actual-archive semantic check. Both require core.data-loader Task Hook and its exact-artifact approval. Static readiness is not submission authority.

For REST, omit PartyId, PartyTaxProfileId and role/site flags from root metadata;
require RestAction=POST and preserve all supported requested settings. Reject
extra/duplicate creates, child registration data, upsert/update actions, sample
values, cross-owner/site substitutions and changed archive bytes. All requested
rows must pass before submission; existing/identical duplicate rows are excluded
with explicit outcomes. Do not require a parent PTP for site creation or convert
a conflicting settings request into an update of an existing profile.

## Source fidelity for EBS migration

TAXPROFILE.ENFORCE_CREATE_SCOPE must reject a migration candidate that silently drops or substitutes a supplied business setting. Require the EBS intake field-disposition report and evidence for each populated target setting. For BU migration, retain valid supplied values unchanged; invalid values remain in evidence with explicit findings. Separate value validity from create support: without an explicit documented create-support basis, read-only or unverified support blocks an executable design without removing the requested value. The nine user-confirmed BU flags below have that create-support basis and must remain in valid create inputs. Source-defined defaults are expectations, not verified persistence. Earlier package-specific omission approvals must remain traceable and do not authorize dropping values from later retention requests. Keep the explicit BU/LE gross-amount exception below and the separate REST limited-migration policy unchanged. Do not repair an empty/inconsistent target export by injecting EBS rows into the baseline. Keep the original requested data, baseline and import candidate separate. Use BU-only candidate records even when the task export includes other object dependencies.

For EBS THIRD_PARTY/SITE only, the REST reference's **EBS limited migration
policy** supplies standing approval to omit its eight listed source fields.
Record each original value and policy reason in the field-disposition report
and preview; do not request the same omission approval for each file. This
exception does not permit omitting other populated business settings, does not
override an explicit full-fidelity/field-retention request, and does not alter
BU/LE FSM field handling. Customer-only site flags Y/N/Y are readback
expectations from verified owner usage, never hardcoded create inputs. Final
archive validation must also check the registered Y/N loader encoding for
one-character flag fields. Exact-artifact submission approval remains required.

## BU party-type discriminator

Preserve EBS `PARTY_TYPE_CODE=OU` as FSM `PartyTypeCode=OU`. It is the fixed Business Unit discriminator, not a mutable setting. Serialize it explicitly: a blank FSM CSV value can suppress the EO default and fail target validation (observed import request176291). Require exactly OU for BU creates; reject blank or other party types before submission. For non-EBS BU creates, the adapter applies the source-backed OU create default. Do not apply OU to Legal Entity rows. Evidence: SRC-CODE-BU-EO (default OU), SRC-CODE-BU-VO, SRC-CODE-PTP-BASE-EO and live FSM import diagnostics.

For exact-identifier LE creates with verified zero exported profile rows, apply [Verified zero-row LE creation](../SKILL.md#verified-zero-row-le-creation) and `scripts/prepare_le_create.py`. Accept the documented empty-result CSV omission; do not ask for a PTP that does not yet exist. Use the genuine matched template for schema, retain raw absence evidence and keep owning-LE resolution deferred to the source-backed FSM import resolver. Data Loader Task Hook and exact-candidate approval remain required.

## LE reference preflight

For missing LE profile preparation use resolve_legal_entity_rest and ../references/legal-entity-rest-validation.md. Automatically use a unique exact match and returned LegalEntityIdentifier; ask the user to select among multiple distinct matches. Verify supplied constraints and applicable effective dates, keep PTP existence checks through FSM export, and block failed/forbidden/conflicting/incomplete evidence. Keep portable identifier-based FSM create and exact-package approval.

## LE lookup readiness

Require resolve_le_profile_lookup for supplied nonblank LE rounding/inclusive values and effective rounding defaults. Use the exact declared types and canonical codes with complete enabled/date/context evidence; block affected rows on invalid, ambiguous or unavailable validation. Lookup validity does not override template/create-support constraints. See ../references/legal-entity-lookup-validation.md.

## Third-party owner-name readiness

Apply resolve_third_party_name and ../references/third-party-name-validation.md. Unknown needed customer/supplier role is an intake question; multiple distinct party matches require selection. Require verified canonical PartyNumber and role evidence before missing-profile preparation. Keep owner checks, TCA site linkage and PTP existence separate; block denied, incomplete or conflicting evidence. No creation-method or payload-flag change is introduced.

## Third-party lookup readiness

Require resolve_third_party_setting_lookup before readiness for supplied rounding, invoice-inclusive and TaxClassificationCode inputs. Use the exact types and all three classification lookups in ../references/third-party-lookup-validation.md. Invalid, ambiguous, denied or incomplete evidence blocks affected rows. InclusiveTaxFlag must pass lookup validation before verified boolean/DAT mapping; local type normalization is not lookup evidence. Preserve unspecified settings without new defaults.

## Third-party site-name validation

Use resolve_third_party_site_name for supplied THIRD_PARTY_SITE PartyName/PartySiteName. Require exact parent/site constraint agreement and verified TCA mapping before helper assessment; ambiguous names require selection, and denied/incomplete/conflicting evidence blocks readiness. Keep names out of create payloads and preserve exact site-specific PTP existence checks. See ../references/third-party-site-name-validation.md.

## Ignored BU/LE later-added gross flag

For BU and LE profiles, ignore the later-added gross-amount input (`TaxGrossNetFlag` / `TAX_GROSS_NET_FLAG`). Do not validate its value, default it, require create-support evidence for it or populate it in new import rows. Keep the original supplied value and this standing user omission policy in evidence. Preserve genuine FSM headers/metadata and existing target records; a genuine gross-amount column remains blank in newly prepared create rows. This rule does not change the third-party/site REST `TaxGrossNetFlagCode` contract. USER-BU-LE-IGNORE-GROSS-20261115.

## BU withholding subscription create field

Permit `WhtUseLeAsSubscriberFlag` for BU creates under the [reviewed source evidence](../references/bu-withholding-create-support.md), Y/N/NULL input rules and NULL default for omitted/null/blank input. Represent NULL with an empty CSV cell, preserve explicit Y/N and require fresh post-import comparison. This adds no other withholding attributes to the create allowlist and does not imply deployed-code parity or successful live acceptance.

## LE Receivables assignment create support

Permit `CustomerTrnDefaultFlag` on LE create under the [reviewed VO/EO/import evidence](../references/le-receivables-assignment-create-support.md). Preserve explicit Y/N and the standing N default for omitted/null/blank input. The base EO has no declared default for this field; N comes from user policy. Verify the actual final CSV and persisted setting; source support alone is not target acceptance. Do not silently reduce a requested assignment flag to an identifier-only create.

## LE fixed discriminator create context

For LE creates, serialize `PartyTypeCode=FIRST_PARTY` explicitly under the [reviewed discriminator definitions and import path](../references/le-discriminator-create-context.md). The specialized EO/VO mark it read-only: this is fixed create context, not a general editable field. The adapter supplies the value when omitted and rejects blank, NULL, OU and other codes. Do not repair an invalid explicit value silently or extend this exception to other read-only fields. Keep `CustomerTrnDefaultFlag` Y/N handling and its N default unchanged. Require native import diagnostics and fresh verification before claiming target acceptance.

For persisted LE export reconciliation only, a wholly omitted `XmlAttributeTypeList` may be interpreted using the matched baseline schema. Record this omission and the reference digest, and keep raw metadata unchanged. Environment/release, headers, node path/sequence and attribute sets must match; provided or partial types must match exactly. BU type omissions and upload/candidate/baseline omissions retain strict validation. This readback exception does not authorize a schema edit or an import.


## LE rounding and invoice-inclusive create support

Permit RoundingLevelCode, RoundingRuleCode and InclusiveTaxFlag under [the primary source evidence](../references/le-rounding-inclusive-create-support.md). Preserve explicit resolved values, use HEADER/NEAREST for omitted/null/blank rounding inputs, and add no InclusiveTaxFlag default. Enforce source string precision (rounding 30, inclusive 1), while requiring enabled/date/context-applicable target lookups ZX_ROUNDING_LEVEL / ZX_ROUNDING_RULE / user-selected ZX_INCLUSIVE_TAX separately. Native inclusive validation is ZX_YES_NO; do not replace the requested preflight lookup policy with that implementation detail. The helper must carry all effective values into the actual row; compare every supplied/defaulted field after approved import.

## BU source-flag initialization on create

Permit [the listed BU/LE create flag inputs](../references/bu-le-fixed-create-flags.md) after applicable value checks. Materialize defaults and retain supplied valid values in the actual candidate. Read-only VO/EO metadata is developer diagnosis, not a blanket blocker for these user-authorized inputs. Apply only the declared native-blank acceptance. BU subscriptions, wrong nonblank values, identity, preservation and exact-package approval remain strict.

## Fixed BU/LE create flags

Apply the [BU/LE flag default and omission policy](../references/bu-le-fixed-create-flags.md) before every create. Use the table's BU N/Y/NULL defaults and NULL for all listed LE flags only when omitted/null/blank; preserve valid supplied values. NULL is an empty CSV cell, never literal NULL/None. FSM may omit the listed flags under the standing policy except BU UseLeAsSubscriberFlag and WhtUseLeAsSubscriberFlag, which remain exact-retention checks. Record accepted native blanks separately without claiming retention; wrong nonblank values, missing rows and broken evidence still fail. Keep unlisted LegalEstablishmentFlag/FirstPartyLeFlag fixed context, LE lookups/defaults, existing-profile skips, Task Hook, exact-package approval and THIRD_PARTY/SITE behavior unchanged.
