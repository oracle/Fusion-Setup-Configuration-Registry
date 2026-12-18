# Manage Party Tax Profiles — Defaulting Rules

<!-- fscr-supported-operations: create -->

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ZX_BUSINESS_UNIT_TAX_PROFILE.PartyTypeCode | OU | Business Unit create | No | |
| ZX_LEGAL_ENTITY_TAX_PROFILE.PartyTypeCode | FIRST_PARTY | Legal Entity create | No | |
| ZX_LEGAL_ENTITY_TAX_PROFILE.RoundingLevelCode | HEADER | Legal Entity create when omitted | No unreviewed override | |
| ZX_LEGAL_ENTITY_TAX_PROFILE.RoundingRuleCode | NEAREST | Legal Entity create when omitted | No unreviewed override | |

Apply the [BU/LE flag default and omission policy](../references/bu-le-fixed-create-flags.md) before every create. Use the table's BU N/Y/NULL defaults and NULL for all listed LE flags only when omitted/null/blank; preserve valid supplied values. NULL is an empty CSV cell, never literal NULL/None. FSM may omit the listed flags under the standing policy except BU UseLeAsSubscriberFlag and WhtUseLeAsSubscriberFlag, which remain exact-retention checks. Record accepted native blanks separately without claiming retention; wrong nonblank values, missing rows and broken evidence still fail. Keep unlisted LegalEstablishmentFlag/FirstPartyLeFlag fixed context, LE lookups/defaults, existing-profile skips, Task Hook, exact-package approval and THIRD_PARTY/SITE behavior unchanged.

Sources: SRC-CODE-BU-EO; SRC-CODE-LE-EO.

## Third-party REST derivation

For THIRD_PARTY/SITE, set the explicitly selected PartyTypeCode and retain only
the type-specific business number plus supplied supported settings. Do not copy
BU/LE defaults such as OU, FIRST_PARTY, subscription flags or rounding values.
Do not replace explicit false/N inputs with defaults. Omitted optional settings
remain omitted; verify the persisted values before reporting results.

SRC-CODE-REST-PTP-ROW derives PartyId from PartyNumber or PartySiteNumber,
CustomerFlag/SupplierFlag from the parent party's usages and SiteFlag from the
selected type. For a site, PTP PartyId is the TCA site ID; usage derives from the
parent party ID. These are server-derived readback checks, not CSV/REST inputs.
Use ../third-party-rest-contract.json for supported inputs. A public schema's
non-null generated ID does not mean the user must supply it.

For the two [BU nullable flags](ora_input_validation.md#business-unit-nullable-flags), default omitted/NULL/blank input to NULL, serialized as an empty CSV cell; preserve explicit Y/N. Do not insert N or literal NULL/None. Include both NULL defaults in the proposed design and retain create-support checks. USER-BU-FLAG-DEFAULT-NULL-20261115 supersedes the earlier N-default policy. This package default does not establish Fusion persisted defaults; verify after import.

For LE CustomerTrnDefaultFlag, apply the [Receivables defaults](ora_input_validation.md#receivables-assignment-flag): omitted, NULL or blank becomes N; explicit Y/N is retained. Record the default in the proposed design and check supported create serialization.

Validate effective LE NEAREST/HEADER rounding defaults through ZX_ROUNDING_RULE/ZX_ROUNDING_LEVEL. Resolve supplied LE InclusiveTaxFlag through ZX_INCLUSIVE_TAX, without adding a default; BU subscription defaulting is a separate policy. See ../references/legal-entity-lookup-validation.md.

For BU and LE profiles, ignore the later-added gross-amount input (`TaxGrossNetFlag` / `TAX_GROSS_NET_FLAG`). Do not validate its value, default it, require create-support evidence for it or populate it in new import rows. Keep the original supplied value and this standing user omission policy in evidence. Preserve genuine FSM headers/metadata and existing target records; a genuine gross-amount column remains blank in newly prepared create rows. This rule does not change the third-party/site REST `TaxGrossNetFlagCode` contract. USER-BU-LE-IGNORE-GROSS-20261115.

## Explicit LE discriminator serialization

`ZX_LEGAL_ENTITY_TAX_PROFILE.PartyTypeCode` must be `FIRST_PARTY` in the created CSV row, including the zero-row helper path. The EO-declared default does not justify a blank CSV cell: TC15 failed with null PartyTypeCode. Supply the fixed value only when omitted; reject blank/NULL/wrong explicit values. This is immutable create discriminator context despite the specialized EO/VO read-only declaration; see [primary evidence](../references/le-discriminator-create-context.md). No general read-only field override or update support is added.
