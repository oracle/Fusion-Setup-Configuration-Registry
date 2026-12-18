# Third-party profile lookup validation

USER-THIRD-PARTY-LOOKUPS-20261115 selects these lookup types for Third Party Tax Profile inputs. Apply to supported THIRD_PARTY and THIRD_PARTY_SITE settings; do not change BU/LE policies.

| Setting | Business attribute | Lookup types |
|---|---|---|
| Rounding Rule | RoundingRuleCode | ZX_ROUNDING_RULE |
| Rounding Level | RoundingLevelCode | ZX_ROUNDING_LEVEL |
| Set Invoice Values as Tax Inclusive | InclusiveTaxFlag | ZX_INCLUSIVE_TAX |
| Tax Classification Code | TaxClassificationCode | ZX_WEB_EXP_TAX_CLASSIFICATIONS; ZX_INPUT_CLASSIFICATIONS; ZX_OUTPUT_CLASSIFICATIONS |

## Read and match

Before readiness of a missing-profile candidate, use core.fusion-api.apps-common.lookups through core.fusion-api.rest-api-client for read-only exact-type discovery and lookup-code retrieval. Read the shared instructions. Discover Common -> Standard -> Generic -> Set-Enabled as applicable, stopping on the first exact type parent; do not construct a child URL without category/parent verification. No page LOV, BOSS, database query or lookup maintenance is introduced. An auth/privilege failure stops discovery, rather than implying absent lookup/value.

Use the exact selected target, language, validation date and required set/application/context values. Read every applicable page through hasMore=false; verify counts/offset progress, parent/type and conflicting observations. Require enabled and date-applicable codes. Match exact LookupCode first; otherwise resolve one exact Meaning in the declared context. Preserve original display input, resolved code and lookup type; serialize canonical codes rather than translated labels. Do not hard-code seeded lists or apply LE rounding defaults to third-party settings. Omitted/null/blank settings remain unspecified and require no lookup; explicitly supplied false/N is a value and must be validated.

For TaxClassificationCode, search all three declared types and retain complete coverage/outcomes for each. Do not silently choose a type based only on customer/supplier role. Apply any independently established application, configuration-owner or set constraints when the selected lookup contract requires them. If needed context is unknown, ask for it; do not invent a filter. Multiple display matches resolving to different codes, or conflicting eligibility/meaning across types, require user clarification/selection. The same canonical code observed consistently in multiple types is not automatically multiple distinct values: retain every matching type and provenance. Complete missing/inactive matches are invalid. A partial/unavailable/denied type search is unresolved, not proof that the other types contain the only match. Lookup membership is separate from broader tax-classification eligibility.

## Inclusive flag representation

Resolve the supplied code or Meaning through ZX_INCLUSIVE_TAX before offline helper intake. For boolean input accepted by the REST helper, use its equivalent Y/N business code as lookup input and validate it. After resolution, map Y -> true and N -> false only for the existing verified boolean REST contract. If the lookup returns another code that cannot be represented by the supported create field, report a serialization/support gap; do not coerce it to true or false. For a DAT attribute declared as one-character text, serialize validated Y/N, never Python True/False. Retain original input, lookup code and representation mapping together. An omitted value stays omitted; no new N default is introduced for InclusiveTaxFlag.

## Outcomes and evidence

A complete no-match/disabled/date-inapplicable value is invalid; multiple unresolved meanings or conflicts are ambiguous; denied, unavailable, malformed, cross-target or incomplete evidence is blocked. These outcomes stop readiness of affected rows. Do not bypass failed lookup validation with a UI/alternate type or treat offline normalization as live verification.

Each supplied setting's referenceChecks entry binds environment, verified=true, field, normalized helper value and sourceRef, plus lookupType identifying the verified matching type. For InclusiveTaxFlag also retain lookupCode and representation mapping; the helper verifies Y/N-to-boolean consistency. For TaxClassificationCode retain searchedLookupTypes for all three types with the underlying complete results and context in the referenced evidence. The offline helper checks the declared binding and attestation; the active workflow verifies raw target evidence, currency, enabled/date/context and ambiguity before marking it verified. A bare local PASS cannot replace the actual lookup read.

Retain exact requests, lookup category/parent, all pages, retrieval time, language/date/set context, lookup code/meaning, supplied/defaulted status, outcome and evidence digests. Keep owner-role/name validation, PTP existence checks, template/create-support validation, actual DAT checks, Task Hook and exact-package approval separate. This authoring change does not prove live lookup exposure or import acceptance.
