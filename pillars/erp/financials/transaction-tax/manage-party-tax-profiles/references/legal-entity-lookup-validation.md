# Legal Entity rounding and invoice-inclusive lookup validation

USER-LE-PROFILE-LOOKUPS-20261115 selects these exact lookup types for Legal Entity Tax Profile inputs:

| Setting | FSM attribute | Lookup type |
|---|---|---|
| Rounding Rule | RoundingRuleCode | ZX_ROUNDING_RULE |
| Rounding Level | RoundingLevelCode | ZX_ROUNDING_LEVEL |
| Set Invoice Values as Tax Inclusive | InclusiveTaxFlag | ZX_INCLUSIVE_TAX |

Use `core.fusion-api.apps-common.lookups` through `core.fusion-api.rest-api-client` for read-only target lookup validation before candidate readiness. Read their current instructions; discover the exact type using Common, Standard, Generic, then Set-Enabled as applicable, stopping on the first exact parent match. Use only the discovered category's documented child contract; a lookup type is not a callable URL. No UI, BOSS, SQL or lookup maintenance is introduced. Auth/privilege errors stop discovery rather than implying absence.

Accept an exact LookupCode first, otherwise a unique exact Meaning in the selected language and lookup context. Read all filtered pages to hasMore=false; validate parent/type, pagination progress, duplicate/conflicting observations, enabled state and applicable start/end dates. Carry required set/context values for generic/set-enabled types; do not assume a global set. Escape query literals and use the shared client parameter encoding. Resolve display input to canonical LookupCode for the FSM field; never serialize translated labels or infer a fixed Y/N or boolean domain for InclusiveTaxFlag. ZX_INCLUSIVE_TAX determines its accepted codes.

Preserve supplied nonblank values. Do not add new defaults or mandatory-field requirements. The existing LE RoundingRuleCode=NEAREST and RoundingLevelCode=HEADER default policies remain; validate their effective values against the respective lookup too, recording supplied/defaulted provenance. An omitted/null/blank InclusiveTaxFlag stays unspecified, with no new default or lookup call; keep its defaulting separate from the BU subscription policy.

Complete no-match or disabled/date-inapplicable code is invalid; multiple matching meanings or conflicting results are ambiguous; denied, unavailable, malformed or incomplete results are blocked, not invalid input. Ask for a correction/selection or needed context without inventing codes or substituting a different lookup type. Keep unresolved lookup verification as a field validation gap and block readiness of affected rows. Offline type checks do not establish target lookup membership.

Retain environment, retrieval time, exact type/category/parent, query, language/set and validation-date context, complete pages, original input, resolved LookupCode and validation outcome. Lookup membership is separate from field create support and FSM serialization. Keep target template/create-support checks, PTP existence verification, Task Hook and exact-package approval. This instruction update does not establish live lookup exposure or a successful import.


Create support for these three fields is established by [the reviewed LE VO/entity/import path](le-rounding-inclusive-create-support.md). The specialized entity supplies HEADER/NEAREST defaults and preserves default/current rounding values on null; InclusiveTaxFlag has no skill default. Its native inherited validator uses ZX_YES_NO, while the user-selected input-validation lookup remains ZX_INCLUSIVE_TAX. Both the workflow preflight and native import acceptance remain relevant; do not silently coerce one domain into the other.
