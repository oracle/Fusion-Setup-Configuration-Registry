# Native FSM mapping and validation rules

Verified against authenticated Oracle CodeSearch project `FUSIONAPPS_11.13.27.01.0_LINUX.X64` on 2026-11-24, matching the supplied export release. Repository-relative source paths and captured-source hashes are in [source-register.json](source-register.json), IDs SRC-SERVICE-VO, SRC-SERVICE-AM, SRC-SERVICE-CONTRACT, SRC-ENTITY-XML, SRC-ENTITY-JAVA, SRC-PARTY-VVO and SRC-UI-VO. Public 26D documentation remains supplementary.

## Import path and owner identity

`ApplicationEventClassTaxOptionsServiceAMImpl.importData` (300–466) reads ApplicationEventClass XML; it maps nonempty `SrvcPrvdrName` to `ServiceProviderName`, resolves `PartyTypeCode` plus `PartyName` using `PartyVVO.SearchbyPartyTypeCodeAndPartyName`, fills `FirstPtyOrgId` with the resulting `PartyTaxProfileId`, remaps primary keys using `AltKey`, calls `MigratorHelper.readXML`, and commits when running as the root AM. These are native migration internals, not instructions to call a guessed HTTP endpoint.

`PartyVVO` (30–63,141–185) exposes BU names with type `OU`, and Legal Entity names with type `FIRST_PARTY`. The LE branch requires an identifying registration. Both branches join existing PTPs. The query does not independently filter the joined PTP by its stored party type, and the importer takes `first()` rather than proving uniqueness. Therefore verify the exact owner, stored PTP type and unique target match independently before submission; a matching label alone is insufficient. Retain the canonical name exactly; do not silently trim or select the first ambiguous result.

**Copy mode can mutate a prerequisite.** If no owner/PTP is found, the importer’s copy-mode branch (370–434) may resolve a BU, create its OU profile and commit it. Require a verified existing prerequisite before any COTO load; do not enable copy mode as a workaround for a missing PTP. Prerequisite creation uses a separately reviewed and approved Party Tax Profile handoff.

## Matching and writable roles

The native entity alternate key (EO XML1233–1255) is ApplicationId, EntityCode, EventClassCode, FirstPtyOrgId, EffectiveFrom, EnabledFlag and nullable IndirectTaxOrWhtFlag. The exported eight-field key represents the owner through PartyName and PartyTypeCode instead of FirstPtyOrgId. Preserve both representations and prove their equivalence for the selected owner. A differently enabled/mode/date row is not permission to force another setup past overlap checks.

The service VO’s ApplicationId is the options entity field. ApplicationId1 and ApplicationShortName come from a read-only reference entity, joined by equal ApplicationId values (SQL59–60,84; XML95–101,365–378). Validate any supplied alias against the target application; never treat it as an independently writable application ID.

Audit attributes are read-only in the service view (143–157,273–294). PartyName/PartyTypeCode are read-only transient view fields consumed by the importer. ServiceProviderName is transient and participates in the entity’s service-insert behavior. The complete 56-field matrix distinguishes these roles. Service exposure does not establish correct CSV blank/default handling or authorize business updates.

## Active native validators

Only validators registered in EO XML are treated as guaranteed entity rules. The offline helper reproduces the listed pure predicates; it does not run Oracle validation or verify lookup membership.

| Control | Active native rule | Skill handling |
|---|---|---|
| Effective dates | EO XML1269–1283 rejects EffectiveTo before EffectiveFrom, ZX_DATE_RANGE_INVALID | Reject reversed/invalid dates; same day allowed; blank end preserved |
| Four rounding precedence fields | XML1284–1288 registers Java2151–2173, ZX_ROUNDG_PRECEDNCE_GAP | A later populated level requires the preceding level; all blank is permitted by this predicate |
| Tolerances | XML1289–1302 registers Java2246–2259, ZX_TOLERANCE_VALUE_NOT_ALLOWED | If AllowOverrideFlag=N, either nonnull TaxTolerance or TaxTolAmtRange is invalid, including zero; do not invent defaults when AllowOverrideFlag is omitted |
| Amount tolerance | EO XML713–719 registers GREATERTHAN0 on TaxTolAmtRange | Reject supplied zero/negative amount tolerance independently of AllowOverrideFlag; do not apply this amount-only rule to percentage |
| WHT controls | XML1550–1563, only when IndirectTaxOrWhtFlag=W; ZX_INV_CREATE_POINT_ERROR | Reject I/BOTH, B/INVOICE, P/INVOICE, P/BOTH for WhtCalcPointFlag/TaxAuthInvCreationPoint; also reject B with DetFactorTemplCode=WHTSTCC |
| Enabled WHT overlap | XML1543–1549 registers Java2322–2366 for EnabledFlag=Y and mode W | Run native validation against the resolver-selected target rows; touching date endpoints overlap |
| Enabled transaction-tax overlap | XML1564–1570 registers Java2376–2420 for EnabledFlag=Y and mode I or null | Preserve nullable mode; run native validation; do not substitute a local owner-name-only overlap algorithm |
| Provider-calculation application | XML1576–1591 when DetFactorTemplCode=ORA_PROVIDERCALCULATION; ZX_TAX_PARTNER_NOT_ALLOWED | ApplicationId must be 200,222,201,10477,10046 or401; this is a provider-specific source allowlist, not a general application allowlist |
| Provider overlap and subscription | XML1571–1575 and Java2430–2565; service insert Java38 onward | Native checks and service subscriptions have additional behavior; require selected provider evidence, explicit impact preview and native reconciliation |
| Yes/no and record type | XML1303–1542 registers LookupYesNoVA / LookupRecordTypeVA validations for named attributes | Use the actual registered attribute and lookup binding; never convert every Flag field to Boolean |

Java also contains `validateDuplicateRoundingLevel`, `validateExemptionOrder`, `validateManualLinRecalc` and older overlap/duplicate helpers. Their presence alone does not prove they are invoked by this FSM entry point. Do not add their behavior as a native import guarantee without a call site. The skill may flag a business concern for review without claiming a product rejection.

## Defaults and lookup provenance

EO XML explicitly defaults CtrlEffOvrdCalcLinesFlag=Y, AllowTaxParamExtnFlag=N and AllowUserApiExtnFlag=N. UI VO additionally has defaults such as HEADER and INVOICE. Those UI defaults do **not** automatically execute through the service VO. A defaulted EO attribute is still not proof that a serialized empty CSV value preserves that default. Obtain explicit input or verify the exact migration omission behavior; never silently apply every UI default.

UI VO binds lookup types ZX_ROUNDING_LEVEL, ZX_PTP_PARTY_TYPE, ZX_TAX_POINT_BASIS (excluding DELIVERY in that UI binding), ZX_INCL_TREATMENT_TYPE, ZX_WHT_CALC_POINT, ZX_TAX_AUTH_INV_CRT_POINT, ZX_YES_NO, ZX_TAX_TREATMENT and ZX_WHT_DATE_BASIS. Rounding precedence, exemption, offset and regime sets use separate context-sensitive VOs. These are lookup provenance and UI constraints; they are not proof of a public REST/BOSS resource or of identical enforcement by the importer.

Two earlier ambiguities are now narrower: native EO uses full INVOICE/PAYMENT/BOTH values in its WHT expression, so do not translate them to EDM I/P. CalcVarianceFlag has precision80 in the same-release EO as in the template; the older 26D database length1 description is not an import conversion rule. Actual target acceptance must still be verified.

## API/FSM validation policy

Current reference validation follows api-fsm-event-validation.md. UI bindings remain source provenance, not an authorized validation channel. A generic accounting event match and a historical COTO row alone are insufficient WHT-create proof; apply the documented AP WHT domain as well as current API/FSM checks.

## Remaining execution evidence

No live validation or import was run during skill generation. Before enabling candidate building/loading, establish field-specific migration allowlists, required-field/default/blank serialization, audit initialization, current event/regime/reference membership and exact package reconciliation. The source service advertises create/update/delete/merge, but the current skill must not interpret an identical-create request as an update or delete. Controlled negative imports and changed-state operations require their own reviewed scope and approval.

COTO-34 enforcement (`SRC-COTO-APPLICATION-TARGET-MAPPING`): a supplied nonblank ApplicationShortName must agree with the unique populated native target application join in the selected, environment-checked, hash-bound FSM baseline. Matching numeric IDs alone do not validate a short name. Reject contradictions and unknown/inconsistent/ambiguous mappings. Standalone request inspection requires `--application-baseline` for this evidence; request-provided row lists/mapping dictionaries do not prove target provenance. Missing aliases never justify guessing a mapping. Joined aliases remain excluded from updates.

## Provider evidence gate

Source `SRC-COTO-PROVIDER-SCOPE-GATE` adds deterministic scope/effectivity binding to the offline provider reference workflow. The source-backed application allowlist remains separate. Follow provider-evidence-contract.md and the task-owned CLI before preview; missing/inactive/mismatched proof cannot become a passed dependency through a status assertion. This check does not infer a universal pre-existing regime-subscription business requirement or a new provider-type allowlist; alternate applicability evidence remains a source-contract question.
