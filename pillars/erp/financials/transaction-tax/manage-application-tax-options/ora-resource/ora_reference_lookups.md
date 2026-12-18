# Reference Lookups

Source IDs resolve in ../references/source-register.json.

## Local Lookups

These resolvers evaluate supplied/current evidence and document the internal FSM handoff. Internal AM/VO/EO symbols are not public REST endpoints. No BOSS/REST contract was verified or invented. Do not execute SQL from this skill.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_business_unit | Applicable fields only | Name; EnterpriseId | ApplicationTaxOptionsServiceAMImpl.importData -> BusinessUnitPVO.findByAltKey BuAltKeyByName [Name,EnterpriseId] | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Zero match removes row with warning; processed count includes skipped row. Multiple matches must be rejected before submission; helper behavior not separately reviewed. Block ambiguous target; never select first |
| resolve_application | Applicable fields only | ApplicationShortName | ApplicationPVO.findByAltKey ApplicationShortName | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; No match leaves ApplicationId unresolved; downstream validation rejects or reports failure; exact friendly diagnostic unverified. Block ambiguous target; never select first |
| resolve_event_context | Applicable fields only | EventClassCode; EntityCode | ApplicationEventClassMappingVO.findByAltKey [EventClassCode,ApplicationId,EntityCode] | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; No match leaves mapping unresolved; nullable identity and WHT distinction require exact evidence. Full mapping EO key unresolved. Block ambiguous target; never select first |
| resolve_hierarchy | Applicable fields only | DefOptionHier1Code; DefOptionHier2Code; DefOptionHier3Code; DefOptionHier4Code; DefOptionHier5Code; DefOptionHier6Code; DefOptionHier7Code | LookUpHier2VVO / application-selected lookup type; prior selection filters | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; UI source proves LOV filtering; complete FSM membership rejection and order7 domain are not demonstrated. Preserve gap; do not claim arbitrary code is validated. Block ambiguous target; never select first |
| resolve_choice_flags | Applicable fields only | InclusiveTaxUsedFlag; TaxUseCustomerExemptFlag; TaxUseProductExemptFlag; TaxUseLocExcRateFlag; TaxAllowCompoundFlag; UseTaxClassificationFlag; AllowTaxRoundingOvrdFlag; HomeCountryDefaultFlag | ZX_YES_NO EO ListValidation | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Invalid code raises ZX_INVALID_VALUE. Block ambiguous target; never select first |
| resolve_currency | Applicable fields only | TaxCurrencyCode | CurrencyLovVO FND_CURRENCIES_VL | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; UI LOV source only; import foreign-reference validation not confirmed. Missing source is an evidence gap, not a valid currency. Block ambiguous target; never select first |
| resolve_classification | Applicable fields only | TaxClassificationCode | Input/output classification VOs by application; BU set via ZX_TDS_UTILITIES_PKG.get_setid_from_cache | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Null when required raises ZX_REQUIRED_VALUE; irrelevant classification is cleared by validateEntity. Full PL/SQL internals not reviewed. Block ambiguous target; never select first |
| resolve_rounding | Applicable fields only | TaxRoundingRule | LookupPVO ZX_ROUNDING_RULE | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Invalid code raises ZX_INVALID_VALUE; full seeded inventory not reviewed. Block ambiguous target; never select first |
| resolve_record_type | Applicable fields only | RecordTypeCode | LookupPVO ZX_RECORD_TYPE | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Invalid code raises ZX_INVALID_VALUE; do not assume observed values exhaustive. Block ambiguous target; never select first |
| resolve_tax_method | Applicable fields only | TaxMethodCode | LookupPVO ZX_TAX_METHOD_OPTIONS | Retain canonical CSV code and reference evidence; internal IDs remain server-derived | Stop affected row; Source defines LOV and EBTAX default; exact invalid-code import behavior not verified. Block ambiguous target; never select first |
| resolve_existing_options | Create-if-absent | Fresh exact-task normalized export plus complete six-field key | Exact equality including nullable event/entity/WHT context; more than one match blocks | EXISTS, ABSENT or AMBIGUOUS with source hash | Zero is absence only if export complete and scope correct; unavailable export is UNKNOWN |
| resolve_optional_references | Any optional reference supplied | Supplied hierarchy/classification/currency/rounding/method fields | Dispatch each supplied field to its named source-bounded resolver; no unsupplied-field lookup | Canonical code and evidence status | Never convert a partial source mechanism into target existence proof |
| derive_create_defaults | Omitted create fields only | EO Attribute DefaultValue in SRC-ATO-EO | TaxMethodCode=EBTAX; UseTaxClassificationFlag=Y; RecordTypeCode=USER_DEFINED | Only omitted fields; retain explicit blank and serialize approved defaults | No inferred value for any other field |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Public preflight unavailable | If the exact FSM resolver is source-confirmed, record preflight unavailable and retain normal immutable preview/approval. Zero or multiple successful matches remain data issues. |
| Partial resolver evidence | See references/evidence-boundaries.md. UI LOV membership alone does not prove import rejection. Keep affected capability blocked or use a separately recorded exact-field application-validation exception where allowed; never override identity, audit, malformed or proven-invalid values. |
| Business name and code supplied | Both must resolve to the same unique context; no first-match, fuzzy or numeric-ID substitution. |
| Missing BU on import | Hook can remove row, warn and increment processed count; reconcile actual persisted key before completion. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.LOOKUPS | decision | 3 | evaluate_result | resolved->ATO.DEFAULTS;unresolved->ATO.BLOCKED | ATO.DEPENDENCIES | stop | Classify exact applicable lookup evidence |

## Reference evidence binding

A `satisfied` prerequisite must carry an independently reviewed evidence reference
and an exact `binding` object: `taskCode`, `environment` (the baseline
`ProcessEnv`), `baselineSha256`, `operationId`, `action`, complete `targetKey`
(including nullable context), the normalized requested `value`, and the complete normalized `requestedValues`
(including omitted-create defaults). Supply one
receipt per operation/field/resolver. The adapter compares these against the
actual baseline and operation during normalization, build, validation and
reconciliation. Legacy unbound receipts, stale or mismatched bindings and
`developer_override`/`implementor_override` prerequisite statuses cannot satisfy
a reference check. Refresh evidence after any relevant change.

Binding proves correspondence, not evidence authenticity or live membership.
The assisted caller must review the referenced source and its exact scope; do
not manufacture bindings to make an unverified lookup pass. A separately
permitted exception must use its own governed contract. Updates and rollback are unsupported; reference receipts never authorize changing an existing setup.
