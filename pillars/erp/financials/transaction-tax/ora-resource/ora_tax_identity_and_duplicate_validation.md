> **BOSS execution route:** Use the [existing common-core client procedure](../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

# Transaction Tax Identity and Duplicate Validation

## Resolve the selected instance before lookup

Use the [existing common-core BOSS read procedure](../references/boss-read-workflow.md)
for routed TaxSetup reads. It reuses the public call chain of
`core/fusion-api/rest-api-client/scripts/boss-rest_client.py`; metadata
interpretation and paging are assisted workflow steps, not missing CLI modes.
The owning task supplies semantic resource candidates,
required response-field mappings and exact-key conditions; the agent uses live metadata
to resolve the deployment, locale, GET path and supported filters per instance.
For Manage Taxes, use its
`ora-resource/ora_reference_lookups.md#instance-resolved-lookup-contracts`.
This takes precedence over deployment-pinned examples and saved view paths
below. The implementer supplies business values, not quarterly releases or
API deployment numbers. Preserve all required key, owner, effectivity and
pagination checks. When a required key field is returned but not searchable,
use the supported exact parent/code filter and compare the complete key
locally over all pages. Do not drop a key component, infer absence from a
failed read, or select a field by fuzzy name matching. Auth/privilege failures
are separate from resource discovery and still stop their dependent reads.

## Subscription owners and configurable values

GCO, BU/OU and first-party Legal Entity subscriptions and content ownership are
supported classes, not a list of previously tested cases. Lack of a prior live
test is a coverage note, never a rejection reason. Preserve supplied owner,
parent, option, view, flags, language and dates. Resolve target identities through
the shared clients; do not copy EBS IDs, confuse an LE with a same-named BU, or
change subscription options to fit a historical example. Other target-supported
subscription classes/options use their advertised metadata and field mappings;
missing identity/schema evidence is distinct from an unsupported business value.

| Owner | Target identity lookup | Regime usage and subscription keys | Tax/Status/Rate content owner |
|---|---|---|---|
| GCO | Global owner identity `-99` | Mandatory root detail uses `FirstPtyOrgId=-99` and `ParentFirstPtyOrgId=-99`; do not invent a BU/LE usage row | `ContentOwnerPartyTypeCode=GCO`; BU, enterprise and LE fields blank |
| BU/OU | Exact BU name to target BU and EnterpriseId; matching `partyTaxProfiles` OU profile | `FirstPtyPartyTypeCode=OU`, `FirstPtyBuName`, `FirstPtyEnterpriseId`; LE identifier blank | `ContentOwnerPartyTypeCode=OU`, exact `BuName`, resolved `EnterpriseId`; LE identifier blank |
| LE / FIRST_PARTY | Exact `legalEntitiesLOV` name to `LegalEntityIdentifier` and `PartyId`, then exactly matching `partyTaxProfiles` FIRST_PARTY profile | `FirstPtyPartyTypeCode=FIRST_PARTY`, resolved `LegalEntityIdentifier`; BU fields blank | Logical LE ownership; actual FSM owner carriers use `ContentOwnerPartyTypeCode=FIRST_PARTY` with resolved `LegalEntityIdentifier`; preserve exact task headers and leave BU/enterprise fields blank |

Resolve both subscriber and parent independently. In Manage Tax Regimes, bind
`ORA_ZX_BU_REGIME_USAGE.csv` using its regime, party type, BU name and LE
identifier key. Copy that complete key to the child `ORA_ZX_BU_REGIME_USAGE.*`
columns, including `LegalEntityIdentifier`. The member name
`ZX_BU_REGIME_SUBSCRIPTION.csv` does not restrict its usage parent to a BU.
For parent LE ownership, its `LegalEntityIdentifier` column identifies the
resolved parent; nested details use `FirstPtyLegalEntityIdentifier` and
`ParentPtyLegalEntityIdentifier` with the respective FIRST_PARTY types. Preserve
all option and view rows; LE support must not toggle a BU's separate
`Use subscription of the legal entity` election. GCO remains its dedicated root
detail. Check full subscriber/parent keys and dates after import.

Use `scripts/tax_setup_policy.py::owner_fields` (relative to the Transaction Tax
folder) for local GCO/BU/LE identity-carrier generation, then use the exact
current task headers. The helper does not discover identities or import data.
Keep `PartyNumber`/`ContentOwnerPartyNumber` blank unless a separate requested
field mapping calls for them; never put the source PTP ID, LE ID, or LE identifier
in a party-number column. An applicable LegalEntityIdentifier carrier is present
in the current Tax, Status and Rate task templates. Retain required target
identity, effective-date, subscription eligibility and package checks for every
owner class.

### FSM legal-entity owner encoding

Keep the request and preflight owner class `LE`, but serialize
`ContentOwnerPartyTypeCode=FIRST_PARTY` wherever a mapped FSM owner carrier
uses the party-tax-profile key. Call `owner_fields(...)`; this is the common
encoding, not a task-code allowlist. Tax, Status, Percentage Rate and Recovery
Rate importers were inspected directly. Regime usage and subscriber/parent
carriers likewise use FIRST_PARTY for legal entities.
Keep the resolved `LegalEntityIdentifier`; BU, EnterpriseId and party-number
carriers remain blank. Do not copy a numeric PTP ID into the CSV or change the
business owner to GCO. Apply it to actual owner columns and all parent-prefixed copies only. Do not
change unrelated business codes named LE or invent fields absent from the template.
The standalone Jurisdiction template has no content-owner/LE-identifier carriers;
its association contract remains separate. Determining Factor Set roots also have
no such owner carriers; any separately requested rule children require their own
confirmed task mapping and do not enable a manual-only task.

Source reviewed on `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64` (index 2026-11-23):
`TaxServiceAMImpl.importData` lines 964–1030 resolves LE identifier to PartyId
and passes the unmodified owner-type code to the party-profile `AltKey`.
Its line 1558 subsequently reads ContentOwnerId without a null guard.
`TaxStatusServiceAMImpl.importData` lines 871–936 uses the same profile lookup.
`regimeService/view/PartyTaxProfileGenericPVO.xml` exposes raw PartyTypeCode;
`configuration/party/publicEntity/PartyTaxProfileGenericPEO.xml` lines 789–800
keys the profile by PartyId and PartyTypeCode. `TaxRateServiceAMImpl.java`
lines 1390–1417 and 1869–1896, and `TaxRecoveryServiceAMImpl.java` lines
558–585, use that same unmodified owner-type lookup. `TaxRegimeServiceAMImpl`
uses raw subscriber/parent party types (1118–1129 and 1268–1279).
A resolved FIRST_PARTY profile
cannot match the literal LE code. Exact deployed-build equivalence is not
established by code search; governed import and readback still verify acceptance.

Before package publication, compare the emitted owner type with the resolved
profile's raw PartyTypeCode and verify the full PartyId/type pair resolves the
intended PTP. Never submit an unresolved owner and rely on the importer to reject
it safely. Run `validate_fsm_owner_encoding` over every populated row, including
dotted parent keys. The local CLI is `scripts/tax_setup_policy.py --input
<serialized-rows.json> --check-owner-types --dry-run`. It rejects literal LE in
PTP owner/subscriber/parent wire carriers and leaves business-owner labels alone.
Regime and Status builders enforce this guard directly.

### Recovery type values

`RecoveryTypeCode` is required for a Recovery Rate and is configurable. Preserve
any explicitly supplied nonblank code exactly, including `RECOVERABLE`,
`STANDARD`, or another supplied value; never hard-code a tested-value allowlist,
replace it with STANDARD, change its case, or infer it from a percentage. Use
applicable target lookup/metadata and Fusion validation to establish eligibility.
A source lookup can explain the value but cannot certify the target. A confirmed
invalid target code needs a field-specific correction; an unavailable lookup is
an evidence gap, not proof that an untested value is invalid. Recovery Rates
have no Status or jurisdiction association: omit them or leave common-template
carriers blank, recording any discarded legacy source association in diagnostics.

### Jurisdiction-aware default-rate overlap

Before packaging ordinary Percentage Rates, compare both candidate rows and all
matching existing defaults by **Regime + Tax + Tax Status + resolved configuration
owner type/PTP identity + Tax Jurisdiction Code**. A known blank jurisdiction is
its own bucket, not a wildcard; a missing/unprojected jurisdiction is unverified,
not blank. Different jurisdictions, owners, taxes or statuses do not conflict.
Within an identical scope, reject overlapping inclusive default effective
intervals even if rate codes differ; permit sequential non-overlapping periods.
A default interval must lie within its own Rate period.

Recovery defaults instead compare **Regime + Tax + Recovery Type + resolved
configuration owner type/PTP identity**, without Status or jurisdiction. Preserve
supplied flags and dates. Run `scripts/tax_setup_policy.py::default_overlaps`
over normalized candidate and existing rows with verified owner identities. Its
CLI accepts `--input <rows.json> --dry-run`, makes no external calls, and reports
conflicting zero-based row indices; it does not replace target lookups or import
validation. Ordinary inputs must explicitly carry `TaxJurisdictionCode` (empty
string when confirmed absent); Recovery inputs preserve `RecoveryTypeCode`.

Use supported exact parent/owner/Status filters for a complete paginated read;
include jurisdiction in the server filter only if searchable. Otherwise compare
its returned value locally after the same bounded parent/context read. Never
broaden to unrelated rows or treat an unreturned key as a match. Keep the
same-code duplicate check separate from this default-period check.

Authority: user-directed FSCR overlap policy confirmed 2026-11-24. Oracle's
[26D Tax Rate Setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/tax-rate-setup.html)
supports jurisdiction-specific rates but describes default effectivity more
broadly without jurisdiction; do not present the added jurisdiction key as a
verbatim Oracle rule or as proof of target acceptance. Oracle's
[26D Tax Content Subscription Options](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/tax-content-subscription-options.html)
and [26D configuration options](https://docs.oracle.com/en/cloud/saas/financials/26d/fautx/how-tax-configuration-options-are-used-for-tax-determination.html)
document BU/LE subscription and parent-first-party options. The Financials latest
landing page resolved to 26D on 2026-11-24. Target installed release and actual
load outcomes must be recorded separately; local tests do not establish them.

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


Apply this policy to every Tax, Tax Status, Tax Jurisdiction, Tax Rate, and Tax Recovery Rate candidate. It supersedes older task text that says to carry Tax without checking its existence. Regime existence and country-regime discovery use the approved BOSS REST views below; a setup-task export is not evidence that a regime exists or is absent. **Current Jurisdiction rule:** always compare `(TAX_REGIME_CODE, TAX, ZONE_GEOGRAPHY_ID)` within the candidate batch and validate regime-country compatibility. For a Jurisdiction under a Tax that existed before the coordinated run, require the approved read-only exact-key current-state lookup. When the Tax is created and verified earlier in the same coordinated Transaction Tax run, and the user explicitly authorizes skipping duplicate checks for new setup, skip only the target-state Jurisdiction lookup; the absent Tax could not already own a Jurisdiction before creation. Do not extend this exception to existing Taxes. No populated setup-data export is permitted for create. Default-jurisdiction effective-period overlap remains unresolved and must not be reported as passed.

For every `/api/boss` Business Object read in this policy, use the shared BOSS REST client with the configured `boss_scope` OAuth flow and a common workflow_run_id across sanitized receipts. Do not use the token relay or require a relay username/password.

## Ordered prerequisite chain

Use the approved shared BOSS REST client, a common workflow_run_id across receipts, and verified target-pod response mappings. Do not use ad hoc REST calls or infer absence from a failed/incomplete query. Match the exact regime and owner context throughout.

1. **Tax Regime:** use `GET /api/boss/data/objects/ora/erpCore/taxSetup/v1/taxRegimes/$views/taxRegimeDetail` through the approved BOSS REST client. When a regime code is supplied or selected, filter by the exact code, complete pagination, require exactly one exact match, and validate the requested record period against the returned regime effectivity. If the code is missing and the country is known, perform a complete paginated REST discovery read, match `country.territoryCode` locally, and ask which exact regime to use or whether to create one. If a source CSV or user explicitly supplies the code and the exact lookup returns zero, preserve that code; do not substitute another country regime. Continue with creation when the requested operation includes it, or ask only whether the separate missing-parent creation is in scope. Never infer absence from an export or change a supplied code/name. After the user selects an existing regime, repeat its exact-code check in the matching workflow_run_id across fresh receipts as the subscription and child lookups.
2. **Regime subscription:** require the selected BU/GCO owner to be subscribed to that regime, eligible under the subscription option, and effective for the requested period. For BU/Party ownership, resolve and match the first-party tax-profile ID; do not identify owners by display name alone.
3. **Tax:** when creating Status, Jurisdiction, Rate, or Recovery Rate, require exactly one Tax matching the regime and selected content owner. Compare the exact Tax code and regime code and verify the returned owner identity. A user-supplied Tax code is a lookup key, not proof of existence.
4. **Tax Status:** when creating Rate or Recovery Rate, require exactly one Status matching regime + Tax + selected content owner and the requested status code. Verify all returned identity fields.
5. **Tax Jurisdiction:** no jurisdiction-existence prerequisite is required for Rate/Recovery Rate workflows. When creating a Jurisdiction record itself, perform the required pre-ZIP zone-Geography key and country-compatibility checks. The default-period overlap lookup remains unresolved unless separately mapped; do not add a parent jurisdiction lookup unless requested.

For a Tax candidate, perform steps 1–2. For Status, perform steps 1–3. For Jurisdiction, perform steps 1–3 plus geography and candidate-batch key validation. If its Tax existed before this run, also perform the approved exact-key target lookup; if its exact Tax is newly created and verified in this run under an explicit user-approved skip, omit only that target lookup. The connected `taxJurisdictionsView` has target-pod-verified exact-key filtering and complete one-page results for an `EXPENSES` sample. The user confirmed that a duplicate is reported by exact jurisdiction code; name and record ID are not required. The final same-run batch must succeed per candidate; an exact match blocks creation and a complete zero-match clears only this duplicate gate. For ordinary Percentage Rates, perform steps 1–4; Recovery Rates perform steps 1–3 and validate the supplied Recovery Type, bypassing Status; do not perform step 5.

For BU/OU-owned setup, the resolved BU/first-party identity and EnterpriseId used for Status, Jurisdiction, Rate, or Recovery Rate must correspond to the same selected owner as the parent Tax. A child owned by a different BU or by GCO does not satisfy the dependency. Validate each record's effective period against the matched regime and regime-subscription periods; use the same selected BU and subscription context throughout the chain.

If a relevant endpoint, field mapping, identity, authorization, pagination, hierarchy, or result completeness cannot be established, classify the check as unresolved and stop before building/submitting the candidate. For a Jurisdiction, always stop if candidate-batch key matching or regime-country compatibility cannot be proven. For an existing Tax, also stop if current-state key matching cannot be proven; use the explicit same-run new-Tax exception only when its conditions are met. Do not use a populated setup-data export to fill that gap during creation. Zero matches establishes absence only after a successful, complete, exact-key read. More than one exact match is ambiguous and blocks.

## Duplicate detection before create

Before building a create candidate for Tax, Status, Rate, or Recovery Rate, query by the task's supported lookup and compare identity in the requested parent/owner context. If a duplicate condition is met, report the existing record and block duplicate creation. For ordinary Percentage Rates, block only when the same Tax Rate Code exists under the same Regime + Tax + Tax Status + configuration owner/BU; different rate codes and percentages may coexist. For Recovery Rates, use the same Regime + Tax + Recovery Type + configuration owner/BU context, with Tax Rate Code for exact duplicate detection and no Tax Status requirement. Independently, when the candidate is marked as a default Rate, block an effective-period overlap with another default Rate in the same Regime + Tax + Tax Status + configuration owner/BU + Tax Jurisdiction context; Recovery uses Recovery Type instead of Tax Status. This permits sequential non-overlapping default periods while ensuring only one default rate is effective at a time for that exact context. A result without enough identity, default-flag, or date fields for the applicable check is ambiguous and blocks. A partial key, display-name match, or import-time rejection is not a substitute. Tax Jurisdiction candidate-batch key validation is always mandatory. Target-state duplicate validation is mandatory for an existing Tax and is skipped only for a same-run newly created Tax under explicit user authorization; default-period overlap remains unresolved. The model keys below are reference data and must be reconciled with the stated business key before use. Updates are not duplicates, but may proceed only through the task's separately supported field-specific update contract; an existing record alone never authorizes update.

### User-facing message for an existing Tax

When and only when the exact Tax unique key (`TAX_REGIME_CODE + TAX + CONTENT_OWNER_ID`) matches, stop the create and use this wording, filling in the matched values:

> Tax `<tax code>` already exists under Tax Regime `<regime code>` for configuration owner `<owner>`. I stopped creation to avoid a duplicate. Provide a different Tax code to create another Tax, or request a supported update to the existing Tax.

Do not describe the Tax as a duplicate based on code alone: a matching code under a different regime or content owner is not an exact-key duplicate. Do not ask the user to approve proceeding with a duplicate create. If the lookup is incomplete or ambiguous, say that duplicate status could not be verified and block creation; do not claim that the Tax exists or is absent.

Use these Oracle ZX data-model unique keys (confirm corresponding BOSS response fields in the target pod before relying on a lookup):

| Candidate | Unique key to compare |
|---|---|
| Tax | `TAX_REGIME_CODE + TAX + CONTENT_OWNER_ID` |
| Tax Status | `TAX_REGIME_CODE + TAX + TAX_STATUS_CODE + CONTENT_OWNER_ID` |
| Tax Rate | `TAX_RATE_CODE + CONTENT_OWNER_ID + ACTIVE_FLAG + EFFECTIVE_FROM + TAX_JURISDICTION_CODE + TAX_CLASS + RECOVERY_TYPE_CODE` |
| Tax Jurisdiction | User-confirmed candidate-batch key: `TAX_REGIME_CODE + TAX + ZONE_GEOGRAPHY_ID`. Always compare candidate rows. For an existing Tax, also compare a complete approved exact-key target lookup before ZIP; block if it is unavailable. For a same-run newly created Tax, skip the target lookup only under explicit user authorization. The model reference key `ZONE_GEOGRAPHY_ID + TAX_REGIME_CODE + TAX + EFFECTIVE_FROM` does not replace the candidate-batch check. |

For checked keys, compare the database-equivalent null/value semantics; do not treat omitted, unmapped, or unknown values as wildcards. In particular, do not infer a Rate key from rate code alone. If a candidate cannot supply or the lookup cannot return every key component, block duplicate determination and report the unmapped component. The Jurisdiction exact-key read is target-pod verified for one sample; the required per-candidate final batch must still succeed before an existing-Tax create proceeds. This does not override the explicit same-run new-Tax exception above.

Use exact target-environment BOSS extraction views through the approved shared BOSS REST client. For a country-wide regime discovery, request the complete paginated `taxRegimeDetail` view and filter locally on the returned `country.territoryCode`; do not assume an unverified nested-country server filter. Exact regime existence uses that same view filtered by exact `code`. For every Transaction Tax create, same-task setup exports supply the template/spec package only. Create values come from the task mapping, confirmed inputs, and approved lookups; exports never establish regime existence or absence. The Tax identity lookup uses the `transactionTaxDetail` view and exact `tax` filter demonstrated in the target pod; the returned `taxRegime.code` and `contentOwner.id` must also match. Tax Status uses `taxStatuses/$views/taxStatusDetail`; Tax Rate uses `taxRates/$views/taxRateDetail`. Resolve exact BOSS filters for all searchable key fields before querying: Status + Regime + Tax + owner for ordinary Status, Rate Code + Regime + Tax + Status + owner for ordinary Rates, and Rate Code + Regime + Tax + Recovery Type + owner for Recovery. For default overlap, read the exact Regime + Tax + Status + owner context and compare Jurisdiction, default flags and effective periods locally; add an exact Jurisdiction server filter when supported. Recovery instead uses Recovery Type without Status/Jurisdiction. Require complete pagination. If the live contract cannot filter by a required component, stop as unresolved; do not fall back to Status-only, code-only, or unfiltered collection scans. If results are found but the remaining identity cannot be established, fail closed. Persist sanitized evidence only; never persist bearer tokens or raw unrelated rows.

## Data-model evidence

The unique keys above are documented by Oracle's ZX tables: [ZX_TAXES_B](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/zxtaxesb-4791.html), [ZX_STATUS_B](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/zxstatusb-14442.html), [ZX_RATES_B](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/zxratesb-15151.html), and [ZX_JURISDICTIONS_B](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/zxjurisdictionsb-21438.html). These database keys are reference metadata only; the current business duplicate policy for Rates is same Tax Rate Code + regime + Tax, and the default-period conflict check for an ordinary Rate uses Regime + Tax + Status + resolved owner + Jurisdiction when marked default; Recovery uses Recovery Type and omits Status/Jurisdiction. They do not replace task CSV/import mappings.
