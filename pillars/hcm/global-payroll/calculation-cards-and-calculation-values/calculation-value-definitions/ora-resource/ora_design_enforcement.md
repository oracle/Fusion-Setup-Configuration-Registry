# Calculation Value Definitions Design Enforcement

## Released CVD-RBO33 Range Item and Range Item Override End Date

CVD-RBO33 is the released registered ADF REST Data Loader route for ordinary
Range Item and Range Item Override End Date requests. The current finder-visible registration must prove
the exact RangeItems user-key and parent-key order, boundary-as-of PatchUrl,
required routing fields, and payload exclusion of every routing field.

The operation selects one fresh exact terminal open-ended `RangeItems` target, accepts
any current parent semantics and business values that resolve through the
ordinary target contract, and authors one routing-only
RangeItems PATCH row through `../scripts/range_item_end_date_control.py`.
The target may retain the parent Calculation Type or use an override; that
distinction is preserved state and does not change the registered route.
The generated BO batch, when available, must contain exactly one UI-style
`END_DATE` update with an empty payload. Execution remains behind the normal
immutable preview and fresh approval gate. A terminal loader success is
incomplete until independent before/on/after reads prove the inclusive boundary
and preserve the parent, sibling Range Items, prior history, Allowed Overrides,
Override Usages, and unrelated collections. No proof-selection flag, disposable
fixture, fixed environment, business values, dates, IDs, or topology is required.

## Released Override Usage End Date

The registered-BO End Date route has passed both manual Data Load UI and FSCR
submission with independent boundary and preservation reconciliation. CVD-RBO32
uses the standard `../scripts/registered_child_contract.py` profile, ancestor
as-of-date routing, and explicit parent routing. No controlled-proof flag or
fresh disposable fixture is required. Local validation remains offline; every
actual load still needs current target/metadata validation, core Data Loader
approval, terminal loader detail, and independent readback.

The isolated explicit-parent Create comparison remains controlled and uses
`../scripts/override_usage_submission_control.py`. Its flag does not gate the
released End Date operation.

## Released CVD-RBO34 Override Usage Delete

CVD-RBO34 is the general registered-BO route for permanently deleting one
freshly selected Override Usage logical history. It authors one payload-free
`DELETE|OverrideUsages` row with `RangeMode=ZAP`, using the current seven-field
item key, current owning Allowed Override, operation-derived `SysEffectiveDate`,
and explicit parent identity only for routing. The operation is not restricted
to proof values, one physical-slice count, an open-ended or terminal slice,
sibling counts, or a particular parent/child topology.

Execution remains through `core.data-loader` after current registration,
complete hierarchy/timeline, immutable archive, and fresh approval checks.
Success requires one loaded and zero failed row plus complete independent reads
proving zero matching nested rows and zero exact-ID physical history while the
parent, owning Allowed Override, sibling usages, and unrelated collections are
unchanged. Product REST remains GET-only.

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by CVD.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at CVD.RELEASE_BLOCKED before task input validation, calculation-card or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Current Authority

CVD-HDL01 governs the released native HDL boundary, while CVD-RBO18,
CVD-RBO21, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27,
CVD-RBO28, CVD-RBO31, CVD-RBO32, CVD-RBO33, and CVD-RBO34 govern the released registered
ADF REST Data Loader child profiles, while CVD-RBO23, CVD-RBO29, and CVD-RBO30 govern the separate registered Value Definition
Group root Create, Delete, and Name Edit operations. The executable shapes are CVD-HDL04 native Parent Create, CVD-HDL10 combined Parent-plus-Range-Item
Create, CVD-HDL05 Range Item Create, CVD-HDL11 Range Item Override Create,
CVD-HDL12 Range Item Override Update, CVD-HDL13 Range Item Override Correct,
CVD-HDL07A metadata-driven Parent Correct, CVD-HDL07D Parent Correct with a
Name-key change,
CVD-HDL07B metadata-driven new-slice Parent Update, CVD-HDL07C childless
single-slice Parent Delete, CVD-HDL09A
  Range Item Correct, CVD-HDL09B Range Item Update, and CVD-HDL09D
Range Item Delete, CVD-RBO18 Allowed Override Create, CVD-RBO21 Override
Usage Create, CVD-RBO22 Allowed Override Correct, CVD-RBO28 Allowed Override
Update, CVD-RBO24 Allowed Override
End Date, CVD-RBO25 Allowed Override Delete, CVD-RBO26 Override Usage Correct,
  CVD-RBO27 Override Usage Update, CVD-RBO32 Override Usage End Date,
  CVD-RBO34 Override Usage Delete,
  CVD-RBO33 Range Item and Range Item Override End Date,
CVD-RBO31 Parent End Date,
and CVD-RBO23 Value Definition Group Create plus CVD-RBO29 Value Definition
Group Delete and CVD-RBO30 Value Definition Group Name Edit. Every other mutation
with a plausible but unproved native or registered route returns
`CVD_HDL_ROUTE_FROZEN`; an object area with no task-authorized write route
returns `UNSUPPORTED`.

## Registered-BO Boundary

Product REST is GET-only and is never a write fallback. Registered-child writes
are released only for the exact CVD-RBO18/CVD-RBO21 Create contracts; the
metadata-driven CVD-RBO22 Correct contract on one exact selected slice with retained
history and nested-usage preservation; the exact open-ended CVD-RBO24 End Date
contract with prior-history and nested-usage preservation; the exact target-bound
CVD-RBO25 Delete contract with product-managed scope observation; the metadata-driven, same-slice
CVD-RBO26 Override Usage Correct contract; and the metadata-driven, later-slice
CVD-RBO27 Override Usage Update contract; and the exact terminal open-ended
  CVD-RBO32 Override Usage End Date contract, the exact-history CVD-RBO34
  Override Usage Delete contract, and the exact terminal open-ended
  CVD-RBO33 Range Item and Range Item Override End Date contract, all executed through
`core.data-loader`. Their current ADF REST registration must be resolved
without a packaged or user-supplied registration ID and must match the complete
runtime-proven hierarchy. Every registered-child request that changes unproved
lifecycle/item-key/addressing semantics returns
`CVD_HDL_ROUTE_FROZEN` before archive authoring, approval, or dispatch. The
  separate flat registered root is released for CVD-RBO23 Create, CVD-RBO29
Delete, and CVD-RBO30 Name Edit through the same governed loader route; it is not a child profile or a product REST write.
CVD-RBO28 allows metadata-driven Allowed Override Update and reports whether
Fusion applied the requested value from the boundary or across logical history.
The same registered CVD root is released for CVD-RBO31 Parent End Date only:
one exact current open-ended parent, one inclusive boundary, one routing-only
root PATCH row, and complete boundary reconciliation.
Its RangeItems child is separately released for CVD-RBO33: one exact terminal
open-ended Range Item, one inclusive boundary, one routing-only child PATCH row,
and complete boundary plus preservation reconciliation.
Override Usage has CVD-RBO21 Create, CVD-RBO26 metadata-driven Correct,
CVD-RBO27 metadata-driven Update, CVD-RBO32 exact End Date, and CVD-RBO34
exact-history Delete. A new
current-template-writable business-field combination inside a released effect is
validated by live shape evidence and is not a new lifecycle profile.

## Unsupported and Pending Object-Area Matrix

Classify these object areas before collecting mutation-specific details. A
readable collection, product service operation, source fixture, or historical
registration design is evidence for discovery only; it does not authorize a
write and must not be replaced with another supported operation.

| Object area | Source-backed finding | Current classification | Required behavior |
|---|---|---|---|
| Value Definition Group lifecycle | `payrollValueDefinitionGroups` is a separate, flat, non-date-effective ADF REST root. CVD-RBO23 proves registered-root Create plus exact readback and separate parent consumption. CVD-RBO30 proves a Name-only Edit using one exact ValueGroupId/Name/PATCH row with identity, LDG, Base Name, and references preserved. CVD-RBO29 proves permanent Delete of one exact unreferenced group using ValueGroupId and RestAction plus target-absence readback. No effective-dated Correct, broader field Update, or End Date profile is released. | Create, Name Edit, and Delete released; other lifecycle actions `CVD_HDL_ROUTE_FROZEN` | Permit CVD-RBO23 Create, CVD-RBO30 Name Edit, and CVD-RBO29 Delete only. Never place a group row in `ValueDefinition.dat`, call product REST for a write, bundle parent Create, require zero references for Edit, substitute Delete for End Date, or infer a broader mutation from MERGE_DELETE metadata. |
| ValueUsages writes | The ADF REST service contract and source tests declare child Create/Delete capability, but the VBCS task exposes no write interaction, the current registered/native Data Loader contract has no ValueUsages write section, and no controlled runtime proof exists. | `UNSUPPORTED` | Permit read-only inspection through the expanded parent only. Refuse every Create, Correct, Update, End Date, or Delete request before mutation intake; do not construct a child URL, payload, DAT section, or substitute another child operation. |
| RelatedElements writes | RelatedElements is an effective-dated query-only projection backed by a read-only entity usage. The VBCS task uses GET-only retrieval and disables Add/Delete; no native or registered Data Loader write route exists. | `UNSUPPORTED` | Permit read-only inspection through the expanded parent only. Refuse every Create, Correct, Update, End Date, or Delete request before mutation intake and never infer a write contract from returned rows or links. |

## Native HDL Contract

The executable Data Loader objects are **Payroll Deduction Value Definition**
and the released **Payroll Deduction Range Item Override** Create, Correct, and Update
profiles. The first archive contains `ValueDefinition.dat`; its top discriminator
is `ValueDefinition`, and its supported child discriminator is `RangeItem`.
The second archive contains only `RangeItemOverride.dat` and uses the separate
LDG-level root discriminator `RangeItemOverride`. Native rows use delivered
business-key labels. Surrogate IDs, `RestAction`, `effectiveOf`, and product
REST headers are never DAT fields except that a Parent Correct containing a
`ValueDefinitionName` change authors the freshly resolved operation-local
`ValueDefnId` internally because the ordinary business key is itself changing.
That ID is never supplied by the user, displayed in the preview,
hardcoded, or reused across operations or environments. Normalize user and REST business dates as
ISO `YYYY-MM-DD`, but serialize every native HDL Date attribute as
`YYYY/MM/DD` with `../scripts/date_contract.py`. Every CVD-HDL04 parent create omits
`Language` and `SourceLang` so Fusion applies base-language defaulting; its
conditional fields come only from a resolved `parentPayloadShape`. The
Flat Amount/Money proof establishes the CVD-HDL04 operation and addressing
contract; it is not a value or combination allowlist. Any exact current
Calculation Type and applicable Unit of Measure, including customer-defined
values, is ordinarily eligible when current metadata, the live template,
resolver or typed-input semantics, dependency compatibility, and exact
read-back mappings completely resolve the same parent-Create contract. A
different business value or combination does not require its own runtime
proof. An incomplete field or reconciliation contract returns
`PAYLOAD_SHAPE_UNRESOLVED` before DAT authoring.
`RangeItemOverride` is released for CVD-HDL11 Create, metadata-driven CVD-HDL12
bound/result-field Update, metadata-driven CVD-HDL13 in-place Correct, and
CVD-RBO33 End Date through the registered RangeItems route. The native profiles
resolve writable fields from current metadata, typed-input or resolver
semantics, and exact read-back mappings. Delete and parent-, LDG-, type-, or
addressing-changing Updates remain frozen.

## Registered BO Contract

The registered CVD profiles use one archive member named
`payrollCalculationValueDefinitions.dat`. They are not native HDL and therefore
retain the registered ADF REST controls `effectiveOf` and `RestAction`. Body
dates and `RangeStartDate` use ISO `YYYY-MM-DD`. The current registration ID,
parent IDs, child IDs, LDG ID, card ID, and component ID are resolved fresh and
kept machine-only; none is a packaged constant or user input.

| Profile | Instruction and control | Exact authored fields |
|---|---|---|
| CVD-RBO18 Allowed Override Create | One AllowedOverrides MERGE routed as POST; effectiveOf RangeStartDate equals the row start | EffectiveStartDate, EffectiveEndDate, ValueDefnId, OverrideType, Prompt, LegislativeDataGroupId, effectiveOf, RestAction |
| CVD-RBO21 Override Usage Create | One OverrideUsages MERGE routed as POST through the complete three-level hierarchy; effectiveOf RangeStartDate equals the row start. The base row omits ValueSetCode. The conditional row adds exact live-resolved ValueSetCode in current template order only when current registration/template/attribute metadata proves it writable and read-back mapped. | EffectiveStartDate, EffectiveEndDate, AllowOverridesId, DirCardComponentDefId, LegislativeDataGroupId, optional metadata-proved ValueSetCode, effectiveOf, RestAction |
| CVD-RBO22 Allowed Override Correct | One AllowedOverrides MERGE routed as PATCH; effectiveOf uses RangeMode=CORRECTION and the retained row start | Stable pre-change item-key/routing fields, the ordered changed/supporting fields in `allowedOverrideCorrectionShape`, effectiveOf, RestAction |
| CVD-RBO28 Allowed Override Update | One AllowedOverrides MERGE routed as PATCH; effectiveOf uses RangeMode=UPDATE and the explicit later boundary | Stable pre-change item-key/routing fields, the ordered changed/supporting fields in `allowedOverrideUpdateShape`, effectiveOf, RestAction |
| CVD-RBO24 Allowed Override End Date | One AllowedOverrides MERGE routed as PATCH; effectiveOf uses RangeMode=END_DATE and the inclusive requested end date | AllowOverridesId, EffectiveStartDate, EffectiveEndDate, ValueDefnId, effectiveOf, RestAction |
| CVD-RBO25 Allowed Override Delete | One AllowedOverrides DELETE; effectiveOf uses RangeMode=DELETE_CHANGES and the selected physical slice start | AllowOverridesId, EffectiveStartDate, EffectiveEndDate, ValueDefnId, effectiveOf, RestAction |
| CVD-RBO26 Override Usage Correct | One OverrideUsages MERGE routed as PATCH; effectiveOf uses RangeMode=CORRECTION and the retained usage start; the seven current item-key fields identify the existing row and changed business fields are separate payload | Seven current item-key fields, AllowOverridesId, the ordered changed/supporting fields in `overrideUsageMutationShape`, effectiveOf, RestAction, SysEffectiveDate, ValueDefnId |
| CVD-RBO27 Override Usage Update | One OverrideUsages MERGE routed as PATCH; effectiveOf uses RangeMode=UPDATE and the explicit later boundary; the seven current item-key fields identify the existing open-ended row and changed business fields are separate payload | Seven current item-key fields, AllowOverridesId, the ordered changed/supporting fields in `overrideUsageMutationShape`, effectiveOf, RestAction, SysEffectiveDate, ValueDefnId |
| CVD-RBO32 Override Usage End Date | One OverrideUsages MERGE routed as PATCH; effectiveOf uses RangeMode=END_DATE and the inclusive requested end date; the current item keys, owning Allowed Override, derived ancestor date, and explicit parent ID are routing-only and produce an empty product JSON body | DirOverrideUsageId, EffectiveStartDate, EffectiveEndDate, DCCDDirCardComponentDefId, DCCDEffectiveStartDate, DCCDEffectiveEndDate, DCDDirCardDefinitionId, AllowOverridesId, SysEffectiveDate, effectiveOf, RestAction, ValueDefnId |
| CVD-RBO34 Override Usage Delete | One OverrideUsages DELETE; effectiveOf is exactly RangeMode=ZAP; the current seven-field item key, owning Allowed Override, operation-derived ancestor date, and explicit parent ID are routing-only and produce no product payload | DirOverrideUsageId, EffectiveStartDate, EffectiveEndDate, DCCDDirCardComponentDefId, DCCDEffectiveStartDate, DCCDEffectiveEndDate, DCDDirCardDefinitionId, AllowOverridesId, SysEffectiveDate, effectiveOf, RestAction, ValueDefnId |
| CVD-RBO31 Parent End Date | One root MERGE routed as PATCH; effectiveOf uses RangeMode=END_DATE and the inclusive requested end date; retained root keys and physical dates are routing-only and produce an empty product JSON body | ValueDefnId, EffectiveStartDate, EffectiveEndDate, effectiveOf, RestAction |
| CVD-RBO33 Range Item and Range Item Override End Date | One RangeItems MERGE routed as PATCH; effectiveOf uses RangeMode=END_DATE and the inclusive requested end date; retained child/parent IDs, physical dates, and boundary-as-of SysEffectiveDate are routing-only and produce an empty product JSON body. A retained or overridden Calculation Type and all result values remain preservation state, not payload. | RangeDefId, EffectiveStartDate, EffectiveEndDate, SysEffectiveDate, ValueDefnId, effectiveOf, RestAction |
| CVD-RBO23 Value Definition Group Create | One flat-root MERGE routed as POST in `payrollValueDefinitionGroups.dat`; no date or effectiveOf field | BaseName, LegislativeDataGroupId, Name, RestAction |
| CVD-RBO30 Value Definition Group Name Edit | One flat-root MERGE routed as PATCH in `payrollValueDefinitionGroups.dat`; no date, effectiveOf, BaseName, LDG, or other mutable field | ValueGroupId, Name, RestAction |
| CVD-RBO29 Value Definition Group Delete | One flat-root DELETE in `payrollValueDefinitionGroups.dat`; no date, effectiveOf, or mutable business field | ValueGroupId, RestAction |

### CVD-RBO31 Parent End Date — Released Registered Root

CVD-RBO31 is the released registered ADF REST Data Loader route for a general
Parent End Date request. Its exact source is one root row and no child section
or business payload field:

```text
METADATA|payrollCalculationValueDefinitions|ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction
MERGE|payrollCalculationValueDefinitions|<fresh ValueDefnId>|<retained start>|4712-12-31|RangeMode=END_DATE;RangeEndDate=<inclusive end date>|PATCH
```

The current registration must prove the root user-key order
`EffectiveStartDate,ValueDefnId`, the exact root `PatchUrl`, all five template
fields, and payload exclusion of the ID and both physical dates. `RestAction`
and `effectiveOf` are loader controls, so the intended downstream request is a
PATCH to the resolved root item with the END_DATE `Effective-Of` control and an
empty JSON object. A controlled registered-BO load proved this translation with
one loaded and zero failed row plus independent reads before, on, and after the
inclusive boundary. `../scripts/registered_child_contract.py` therefore
returns `scope=offline_only` and `executable=true` for `end_date_parent`.

The proof establishes the general addressing and lifecycle contract, not an
allowlist of proof data. Every operation must freshly resolve the selected
environment, parent, LDG, physical slice, ValueDefnId, current registration,
template, boundary, and preservation fingerprints. No proof environment,
record name, date, ID, registration artifact, archive, approval, or receipt may
be reused.

### CVD-RBO33 Range Item and Range Item Override End Date — General Registered-BO Operation

The released profile renders the root and RangeItems metadata sections plus one
selected routing-only RangeItems row, including a row with a Calculation Type
override:

```text
METADATA|payrollCalculationValueDefinitions|ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction
METADATA|RangeItems|RangeDefId|EffectiveStartDate|EffectiveEndDate|SysEffectiveDate|ValueDefnId|effectiveOf|RestAction
MERGE|RangeItems|<fresh RangeDefId>|<retained start>|4712-12-31|<inclusive end date>|<fresh ValueDefnId>|RangeMode=END_DATE;RangeEndDate=<inclusive end date>|PATCH
```

The current registration must prove RangeItems object keys
`RangeDefId,EffectiveStartDate,EffectiveEndDate`, parent keys
`EffectiveStartDate,ValueDefnId`, the exact boundary-as-of PatchUrl, the seven
routing fields, and payload exclusion of the IDs and dates. The intended
downstream request is one PATCH to the resolved RangeItems item with END_DATE
effectiveOf and an empty JSON object. Governed Data Loader execution established
this translation with one loaded and zero failed row, an exact generated batch,
and independent reads before, on, and after the inclusive boundary.

The proof establishes the general addressing and lifecycle contract, not an
allowlist. Every operation freshly resolves the selected environment, parent,
LDG, Range Item by business values, physical slice, RangeDefId, ValueDefnId,
registration, template, boundary, timeline, and preservation fingerprints. It
must not require the proof record's name, dates, IDs, parent or override
calculation type, unit,
bounds, result values, sibling count, child topology, environment alias, or
registration artifact.

### CVD-RBO32 Override Usage End Date — General Registered-BO Operation

The standard profile renders three hierarchy metadata sections and one selected
usage routing row. These sections describe the BO schema; they do not require a
business parent with exactly one Allowed Override or one usage, an isolated
parent, or any particular unrelated-child structure.

```text
METADATA|payrollCalculationValueDefinitions|ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction
METADATA|AllowedOverrides|AllowOverridesId|EffectiveStartDate|EffectiveEndDate|ValueDefnId|effectiveOf|RestAction
METADATA|OverrideUsages|DirOverrideUsageId|EffectiveStartDate|EffectiveEndDate|DCCDDirCardComponentDefId|DCCDEffectiveStartDate|DCCDEffectiveEndDate|DCDDirCardDefinitionId|AllowOverridesId|SysEffectiveDate|effectiveOf|RestAction|ValueDefnId
MERGE|OverrideUsages|<resolved usage ID>|<physical usage start>|<physical usage end>|<resolved component ID>|<physical component start>|<physical component end>|<resolved card ID>|<resolved owning override ID>|<inclusive end date>|RangeMode=END_DATE;RangeEndDate=<inclusive end date>|PATCH|<resolved parent ID>
```

Use the operation's inclusive boundary for both ancestor dates and retain all
seven usage item-key values:

```text
/payrollCalculationValueDefinitions/<SysEffectiveDate>,<ValueDefnId>/child/AllowedOverrides/<AllowOverridesId>,<SysEffectiveDate>/child/OverrideUsages/<DirOverrideUsageId>,<EffectiveStartDate>,<EffectiveEndDate>,<DCCDDirCardComponentDefId>,<DCCDEffectiveStartDate>,<DCCDEffectiveEndDate>,<DCDDirCardDefinitionId>
```

The current template, foreign-key routing, and payload exclusions must establish
an empty business payload. Retain the current usage end date in the item key;
the requested end date travels only in END_DATE control and ancestor addressing.
Never change the joined component's dates. An explicit resolved parent ID avoids
the implicit foreign-key lookup's dependency on equal owner/usage start dates.
`resolve_override_usage_end_date` owns fresh selection and metadata binding.

Both manual and FSCR registered-BO loads passed independent reconciliation for
this contract. Offline helpers therefore allow the standard profile without
proof flags but still report `scope=offline_only`; they do not claim a fresh
runtime success. Correct and Update also support the ancestor-date BO through ordinary
CVD-RBO26/CVD-RBO27 after separate reconciled loader proofs. Use
`../scripts/registered_child_contract.py` for registration, preflight, DAT and
lifecycle validation. Use `../scripts/override_usage_compatibility.py prepare`
to combine those checks and project the expected batch request, or its
`reconcile` command to compare an available actual batch with lifecycle evidence.
These are ordinary offline helpers; no controlled-proof flag or new fixture is required.

For both operations, derive routing-only `SysEffectiveDate` from the retained
usage EffectiveStartDate and `ValueDefnId` from its freshly resolved parent.
Append those two fields after `effectiveOf` and `RestAction` in the DAT.
Update's later boundary stays only in `effectiveOf`; never substitute it into
ancestor addressing. The seven physical item keys remain unchanged.
Parent and owner ranges must contain the routing date; their physical starts,
history lengths and sibling counts need not match the proof fixture.
Validate the current ancestor-as-of PatchUrl, template membership, routing
exclusions and FOREIGN_KEY parent mapping. Bind the complete live template and
schema fingerprint to the mutation shape. Only current-metadata-supported
business deltas enter the payload; neither routing field is editable business data.
A stale legacy DAT missing these fields is invalid against the revised BO.
Normal core Data Loader approval and independent lifecycle reconciliation remain
required; offline PASS does not claim a live load result.

All business values and hierarchy contents are selected by the user and resolved
fresh. Earlier history, other Allowed Overrides/usages, Range Items, Value Usages,
and Related Elements are preservation scope, not fixture-shape gates. Preserve
the existing exact-terminal/open-ended/no-future-slice eligibility checks:
ending through future slices would delete future changes and is a distinct
unproved destructive scope. Every execution retains current release, immutable
preview, core Data Loader approval, one submission, and independent boundary
and preservation reconciliation. No proof archive, target, approval, or receipt
is reusable; direct Product REST is not the skill execution route.

### CVD-RBO34 Override Usage Delete — General Registered-BO Operation

The released Delete profile uses the same current three-level hierarchy and
seven-field usage item key as the other Override Usage lifecycle profiles, but
it carries no business payload and uses ZAP semantics:

```text
METADATA|payrollCalculationValueDefinitions|ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction
METADATA|AllowedOverrides|AllowOverridesId|EffectiveStartDate|EffectiveEndDate|ValueDefnId|effectiveOf|RestAction
METADATA|OverrideUsages|DirOverrideUsageId|EffectiveStartDate|EffectiveEndDate|DCCDDirCardComponentDefId|DCCDEffectiveStartDate|DCCDEffectiveEndDate|DCDDirCardDefinitionId|AllowOverridesId|SysEffectiveDate|effectiveOf|RestAction|ValueDefnId
DELETE|OverrideUsages|<resolved usage ID>|<physical usage start>|<physical usage end>|<resolved component ID>|<physical component start>|<physical component end>|<resolved card ID>|<resolved owning override ID>|<current derived ancestor date>|RangeMode=ZAP|DELETE|<resolved parent ID>
```

Resolve every value from the selected current logical history. The selected
physical row supplies the complete current key, but the requested effect is
permanent removal of every date-effective record for that exact usage ID. A UI
HAR is mechanism evidence only; the registered-BO loader proof authorizes this
general route. Any complete history length of at least one is eligible. Earlier
or future slices, sibling usages, and unrelated child collections are readback
and preservation scope, not allowlists or blockers. `validate-override-usage-delete`
and the `delete_override_usage` profile in
`../scripts/registered_child_contract.py` own preflight, DAT validation, and
full-history reconciliation.

CVD-RBO22 changes any nonempty current-template-writable business-field shape
resolved through current lookups or typed-input rules while preserving every
other timeline slice and nested Override Usage. CVD-RBO24 closes one exact
open-ended row on an inclusive end boundary while preserving prior history and
nested usages, and CVD-RBO25 submits one exact selected physical-row Delete
while reporting Fusion's observed history and nested-usage scope. CVD-RBO26 changes any nonempty current-template-writable
business-field shape on one selected existing Override Usage while preserving
its physical identity, dates, ancestors, and omitted state. CVD-RBO27 preserves
those identities while splitting one open-ended usage at an explicit later
boundary and applying the same metadata-resolved field-shape contract in the new
slice. CVD-RBO28 reports its observed application scope instead of requiring a
particular physical-slice result. CVD-RBO32 closes one exact terminal open-ended
Override Usage on an inclusive boundary while preserving its prior timeline,
ancestors, siblings, omitted state, and unrelated collections. CVD-RBO33 closes
one exact terminal open-ended RangeItems target on an inclusive boundary while
preserving its retained or overridden Calculation Type, result values, parent,
timeline, siblings, Allowed Overrides/Usages, omitted state, and unrelated
collections. CVD-RBO34 permanently removes one exact Override Usage logical
history while preserving its ancestors, siblings, and unrelated collections.
Broader unproved Correct, Update, or addressing-changing shapes remain frozen.
CVD-RBO21 never infers ValueSetCode from proof evidence: it omits the
field when optional and not requested, and authors it only when the current
published registration and live template prove it writable, non-hidden,
non-excluded, correctly ordered, and read-back mapped and one exact TABLE value
set resolves live. If complete metadata explicitly does not support the field,
report field-level UNSUPPORTED; if evidence is incomplete or contradictory,
return PAYLOAD_SHAPE_UNRESOLVED or REGISTERED_BO_CONTRACT_DRIFT.

For the nine registered-child profiles, use
`../scripts/registered_child_contract.py` for deterministic DAT, registration,
collision-preflight, and reconciliation checks. The helper is validation-only:
it does not discover tenant values, authorize work, create ZIP files, access a
session, call Fusion, or replace the governed `core.data-loader` route.

For CVD-RBO23/CVD-RBO29/CVD-RBO30, use `../scripts/value_definition_group_contract.py` to validate
the current flat-root registration, operation-specific exact one-row DAT, scoped collision or
exact-target/reference state, retry eligibility, and reconciliation. It has the same non-mutating boundary as
the registered-child helper. The user supplies business Name and Base Name; the
LDG ID and registration ID are resolved internally for the current operation.

| Profile | Instruction and control | Exact authored fields |
|---|---|---|
| CVD-HDL04 Parent Create | One ValueDefinition MERGE; SET PURGE_FUTURE_CHANGES Y | Fixed fields BaseName, EffectiveStartDate, ValueGroupName, CalculationTypeName, LegislativeDataGroupName, and ValueDefinitionName; add only the resolved current-template-supported subset of CurrencyCode, Uom, DateMode, Periodicity, DatabaseItemName, and ValueIdentifier, with declared resolver lineage and read-back mapping for every conditional field |
| CVD-HDL10 Parent plus Range Item Create | One parent MERGE and one same-start child MERGE; SET PURGE_FUTURE_CHANGES Y | Parent fixed business fields plus only the conditional fields proved by `parentPayloadShape`; child EffectiveStartDate, LowValue, HighValue, LegislativeDataGroupName, and ValueDefinitionName plus only the current-template-supported result fields proved by `rangeItemResultShape` |
| CVD-HDL05 Range Item Create | Zero parent rows and one RangeItem MERGE; SET PURGE_FUTURE_CHANGES Y | EffectiveStartDate, LowValue, HighValue, LegislativeDataGroupName, and ValueDefinitionName plus only the current-template-supported result fields proved by `rangeItemResultShape` |
| CVD-HDL11 Range Item Override Create | One independent-root RangeItemOverride MERGE; SET PURGE_FUTURE_CHANGES Y | Fixed business fields EffectiveStartDate, LowValue, HighValue, CalculationTypeName, LegislativeDataGroupName, and ValueDefinitionName; the exact current-template-supported subset of Value1, Value2, and Value3 required by the resolved result shape; and only the exact set of additional business result fields for which current live metadata, a declared resolver, the live template, and a declared expanded-read reconciliation mapping each prove the field and value |
| CVD-HDL12 Range Item Override Update | One future-slice independent-root RangeItemOverride MERGE; SET PURGE_FUTURE_CHANGES N | Explicit new EffectiveStartDate; retained LowValue, HighValue, CalculationTypeName, LegislativeDataGroupName, and ValueDefinitionName; plus `authoredRangeItemFields`, consisting of the nonempty canonical `changedRangeItemFields` delta and only any supporting result fields proved required by `rangeItemOverrideUpdatePayloadShape` |
| CVD-HDL13 Range Item Override Correct | One in-place independent-root RangeItemOverride MERGE; SET PURGE_FUTURE_CHANGES N | Retained physical EffectiveStartDate, stable pre-change LowValue/HighValue address, CalculationTypeName, LegislativeDataGroupName, and ValueDefinitionName; plus `authoredRangeItemFields`, consisting of the nonempty canonical `changedRangeItemFields` delta and only supporting fields proved required by `rangeItemOverrideCorrectionShape` |
| CVD-HDL07A Parent Correct | One in-place ValueDefinition MERGE; SET PURGE_FUTURE_CHANGES N | Retained EffectiveStartDate and unchanged business identity, plus the nonempty changedParentFields subset proved writable by the current ValueDefinition template and correctionPayloadShape; business-label fields are resolved through current LOVs and every changed field has a changedParentReadbackMappings entry |
| CVD-HDL07D Parent Correct with Name Change | The same in-place correction contract when ValueDefinitionName is among changedParentFields; SET PURGE_FUTURE_CHANGES N | Fresh operation-local ValueDefnId, retained EffectiveStartDate, corrected ValueDefinitionName, and any additional live-template-supported changedParentFields with complete lookup and read-back mappings |
| CVD-HDL07B Parent Update | One future-slice ValueDefinition MERGE; SET PURGE_FUTURE_CHANGES N | Explicit new EffectiveStartDate plus the nonempty changedParentFields subset proved writable by the current ValueDefinition template and updatePayloadShape; every changed field has current resolver or valid typed-input semantics, dependency compatibility, and a changedParentReadbackMappings entry. Without a Name change, retain LegislativeDataGroupName and ValueDefinitionName as the business key. With a Name change, use a fresh operation-local ValueDefnId for addressing, author the requested ValueDefinitionName, and require zero proposed-Name collisions. |
| CVD-HDL07C Parent Delete | One complete-range ValueDefinition DELETE | EffectiveStartDate, EffectiveEndDate, LegislativeDataGroupName, ValueDefinitionName |
| CVD-HDL09A Range Item Correct | Zero parent rows and one in-place RangeItem MERGE; SET PURGE_FUTURE_CHANGES N | Retained EffectiveStartDate, LowValue, HighValue, LegislativeDataGroupName, and ValueDefinitionName plus `authoredRangeItemFields`, consisting of the nonempty canonical `changedRangeItemFields` delta and only any supporting result fields proved required by `rangeItemResultShape` |
| CVD-HDL09B Range Item Update | Zero parent rows and one future-slice RangeItem MERGE; SET PURGE_FUTURE_CHANGES N | Explicit new EffectiveStartDate; retained LowValue, HighValue, LegislativeDataGroupName, and ValueDefinitionName; plus `authoredRangeItemFields`, consisting of the nonempty canonical `changedRangeItemFields` delta and only any supporting result fields proved required by `rangeItemResultShape` |
| CVD-HDL09D Range Item Delete | Zero parent rows and one exact-target RangeItem DELETE | The current-template-required business-key and complete physical-date fields resolved from the selected target; no result value is defaulted or changed |

Every packet must be constructed deterministically from its exact profile in
this task-owned resource, validated against current live HDL metadata, and
reconciled using the operation-specific rules below. No table row broadens
these profiles.

The slash date rule applies only to native HDL rows in the table above. The
registered ADF REST-backed profiles retain the ISO contract defined in the
preceding section, including ISO body dates and `RangeStartDate` values.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Route classification | Match the request to GET-only product REST, one of the thirteen released native HDL profiles, CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO31, CVD-RBO32, CVD-RBO33, CVD-RBO34, CVD-RBO23, CVD-RBO29, CVD-RBO30, or a blocked operation. Parent Create, combined Parent-plus-Range-Item Create, ordinary Range Item Create/Correct/Update/Delete/End Date, Range Item Override Create/Correct/Update/End Date, Parent Correct/Update/End Date, Override Usage End Date/Delete, and Allowed Override Correct/Update derive eligible targets and values from current metadata and read-back mappings rather than proof-fixture labels. Range Item and Range Item Override End Date normalize to CVD-RBO33. Parent Update permits ValueDefinitionName through the same metadata-driven field contract plus fresh ValueDefnId addressing and zero-collision validation. |
| 2 | Scope allowlist | Reject resources and actions outside the current CVD task allowlist. |
| 3 | Dependency and lookup integrity | Require exact scoped references and current response links. |
| 4 | DAT allowlist | Require the exact operation-specific contract. Native HDL rejects RestAction, effectiveOf, unproved sections, and surrogate IDs except for the freshly resolved operation-local ValueDefnId required when Parent Correct or Parent Update changes Name. Parent lifecycle operations author only current-template-supported `changedParentFields`; Range operations author only current-template-supported `authoredRangeItemFields` or `changedRangeItemFields` proved by the applicable result shape. Delete carries only resolved target-key fields. Parent Update retains ValueDefinitionName as the business key when Name is unchanged; when Name changes, it addresses the target by fresh ValueDefnId and authors the requested ValueDefinitionName as a changed field. CVD-RBO18/CVD-RBO22/CVD-RBO24/CVD-RBO25/CVD-RBO26/CVD-RBO27/CVD-RBO28/CVD-RBO32/CVD-RBO33/CVD-RBO34 require their exact registered-child controls, metadata-resolved changed/supporting fields where applicable, and operation-local IDs. CVD-RBO32, CVD-RBO33, and CVD-RBO34 permit only their exact authored routing fields in the Registered BO Contract above, including derived SysEffectiveDate where applicable and explicitly resolved parent identity; none is a business payload field. CVD-RBO21 requires the proved base fields and permits only the conditional ValueSetCode variant derived from current registration/template/attribute metadata and an exact live TABLE lookup; it rejects ValueSetId and every unproved extra field. CVD-RBO23 requires its exact flat-root POST fields and no date/effectiveOf. CVD-RBO30 requires exactly ValueGroupId, Name, and RestAction PATCH in one root MERGE and forbids BaseName, LDG, dates, effectiveOf, and every other field. CVD-RBO29 requires only ValueGroupId and RestAction in one root DELETE and likewise forbids dates/effectiveOf. Every profile rejects any extra field or section. |
| 5 | Semantic review | For parent Create, use the exact live Calculation Type and current field-state evidence to resolve preliminary UOM applicability; collect an exact UOM only when applicable; then finalize `parentPayloadShape`. For every Range create or lifecycle operation, resolve `rangeItemResultShape` or `rangeItemOverrideUpdatePayloadShape` from the exact type/unit, current template, declared resolvers or typed-input contracts, dependency compatibility, and exact read-back mappings; do not encode a Cartesian product of labels and slots. Correct/Update additionally require a nonempty `changedRangeItemFields` delta; Update proves the terminal open-ended timeline, later unoccupied boundary, stable target key, and sibling/unrelated-child preservation; Delete proves exact target addressing and preservation without requiring a particular result shape or sibling count. Parent Correct/Update apply the analogous metadata-driven changed-field contract. |
| 6 | Lifecycle gate | For every allowed native mutation, require immutable preview, archive fingerprint, explicit confirmation, idempotency state, and reconciliation strategy before handoff. Parent Correct, Update, and Delete additionally bind and revalidate the selected-target fingerprint. |
| 7 | Secret and receipt hygiene | Ensure state, logs, diagnostics, and receipts contain no credentials or session secrets. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any product REST write is proposed | Error | | Method is POST, PATCH, PUT, or DELETE on a product resource | Refuse the request; product REST is GET-only for this task | No |
| An isolated UI HAR, screenshot, or manual readback is offered as Parent End Date execution authority | Error | find_parent_definition | The evidence proves only a VBCS-internal `/hcmRestApi/rest/rv:<resource-view>/...` PATCH with an opaque item key, or it is proposed as authority for a direct Product REST or native HDL write | Classify the observation as `runtime_verified_ui` only. CVD-RBO31 is released by its independent registered-BO loader proof, not by the UI evidence. Never copy the opaque item key, HAR, environment identity, proof values, or UI session material into a payload, registry, or reusable route. Resolve every execution input and registration fresh through the released workflow. | No |
| An isolated UI HAR, screenshot, or manual readback is offered as Override Usage End Date execution authority | Error | find_override_usage_receipt | The evidence proves only a VBCS-internal PATCH with an opaque seven-part item key, END_DATE header, and empty JSON body, or it is proposed as authority for a direct Product REST write | Classify the observation as `runtime_verified_ui` only. It establishes the downstream mechanism but not a governed execution route. CVD-RBO32 is released only through its registered-BO loader contract. Never copy the UI URL, opaque key, environment, proof values, cookies, or session material; resolve every target and registration value fresh. | No |
| An isolated UI HAR, screenshot, or manual readback is offered as Range Item or Range Item Override End Date execution authority | Error | find_range_item | The evidence proves only a VBCS-internal RangeItems PATCH with an opaque item key, END_DATE header, and empty JSON body, or it is proposed as authority for direct Product REST or native HDL | Classify the observation as mechanism evidence only. The observed target may contain a Calculation Type override, but CVD-RBO33 is released by its independent registered-BO loader proof. Never copy the UI URL, opaque key, environment, proof values, cookies, or session material; resolve every target and registration value fresh. | No |
| A CVD-RBO31 archive is handed off | Error | resolve_parent_end_date | The exact open-ended target, complete timeline/topology/pagination, inclusive boundary, current root registration, target or topology fingerprint, immutable archive hash, or fresh approval is missing or stale; the DAT differs from the exact routing-only root PATCH row; or a business field, child section, UI URL, or proof-derived value is present | Re-read the exact selected parent and current registration, rebuild the one-row CVD-RBO31 archive with `../scripts/registered_child_contract.py`, rehash it, and require fresh target-bound approval. Dispatch once through `core.data-loader`; never call Product REST or reuse a proof artifact. | Yes before dispatch; no automatic retry afterward |
| CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO31, CVD-RBO32, CVD-RBO33, or CVD-RBO34 is proposed | Error | resolve_registered_cvd_business_object | The current registration is not finder-visible through core.data-loader, differs from the exact applicable hierarchy contract, or the plan contains a packaged/user-supplied registration ID | Return REGISTERED_BO_DISCOVERY_UNAVAILABLE or REGISTERED_BO_CONTRACT_DRIFT; repair the registration visibility/metadata through its owning process and never fall back to Product REST | Yes, before archive generation |
| A setup-task CSV archive is supplied to this native-HDL contract | Error | | The plan attempts to parse, convert, validate, or dispatch CSV through the native-HDL rules | Stop this HDL route and return the request to the catalog-supported CSV workflow declared in `SKILL.md`; do not convert CSV to DAT | Yes, by routing before native-HDL authoring |
| Any operation other than search/read, the exact HDL04 parent create, HDL10 combined parent-plus-Range-Item create, HDL05 Range Item create, HDL11 Range Item Override Create, HDL12 Range Item Override Update, HDL13 Range Item Override Correct, HDL09A Range Item Correct, HDL09B Range Item Update, HDL09D Range Item Delete, metadata-driven HDL07A/HDL07D Parent Correct, metadata-driven HDL07B Parent Update, HDL07C Parent Delete, CVD-RBO18 Allowed Override Create, CVD-RBO21 Override Usage Create, CVD-RBO22 Allowed Override Correct, CVD-RBO28 Allowed Override Update, CVD-RBO24 Allowed Override End Date, CVD-RBO25 Allowed Override Delete, CVD-RBO26 Override Usage Correct, CVD-RBO27 Override Usage Update, CVD-RBO32 Override Usage End Date, CVD-RBO34 Override Usage Delete, CVD-RBO33 Range Item or Range Item Override End Date, CVD-RBO31 Parent End Date, CVD-RBO23 Value Definition Group Create, CVD-RBO29 Value Definition Group Delete, or CVD-RBO30 Value Definition Group Name Edit is proposed for execution | Error | | The operation is outside the current route registry | Return UNSUPPORTED for ValueUsages or RelatedElements writes because no task-authorized write route exists. Return CVD_HDL_ROUTE_FROZEN for other concrete but unproved mutation profiles. Perform zero mutation intake, archive authoring, approval, or write. | No |
| A CVD-RBO18 archive is handed off | Error | find_allowed_override | The target/LOV/collision evidence is stale; an active child matches the `AllowedOverrideFUK1`-equivalent parent/date/type/legislation/LDG key regardless of Prompt; the ZIP is not one payrollCalculationValueDefinitions.dat member; metadata or field order differs; dates are not ISO; effectiveOf does not equal RangeStartDate plus the row start; RestAction is not POST; or the DAT contains COMMENT, ValueSetCode, language fields, or another row | Block any entity-key collision before preview. Otherwise rebuild from fresh CVD-RBO18 evidence, validate with the task-local helper, rehash, and require new approval | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO21 archive is handed off | Error | find_override_usage_receipt | The ancestor/card/component/duplicate evidence is stale; the complete three-level registration is missing; the ZIP or DAT differs from the current metadata-derived base or conditional ValueSetCode shape; a requested Value Set was omitted; ValueSetId or another unproved field is present; or the exact TABLE lookup, field-writability/exclusion/mandatory evidence, schema fingerprint, or read-back mapping is absent/stale | Rebuild from fresh CVD-RBO21 registration and LOV evidence, validate with the task-local helper, rehash, and require new approval. If complete current metadata explicitly does not support ValueSetCode, disclose that field-level limitation before offering a separately chosen base Create. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO22 archive is handed off | Error | resolve_allowed_override_correction_shape | The exact selected target slice, current state, physical range, timeline/nested-usage fingerprint, collision/dependency evidence, pagination receipt, self link, mutation shape, read-back mappings, registration PatchUrl, target fingerprint, or archive hash is stale; the DAT differs from the exact metadata-resolved PATCH correction; or an unrequested/unwritable field or row is present | Re-read the complete parent collection, rebuild from fresh CVD-RBO22 evidence, validate with the task-local helper, rehash, and require new approval. Existing history and nested usages are preserved state, not eligibility blockers. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO28 archive is handed off | Error | resolve_allowed_override_update_shape | The selected target is not one exact terminal open-ended row, a future slice exists, the boundary is not later and unoccupied, the current item key/state, hierarchy/timeline/nested-usage fingerprint, mutation shape, dependency/collision/read-back evidence, registration PatchUrl, target fingerprint, or archive hash is stale; or the DAT differs from the exact metadata-resolved PATCH Update | Re-read the complete hierarchy, rebuild from fresh CVD-RBO28 evidence, validate with the task-local helper, rehash, and require new approval. Never freeze or fail the route merely because Fusion may expose the requested value across logical history. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO24 archive is handed off | Error | find_allowed_override | The target is not one exact open-ended physical slice; timeline, nested-usage preservation, or pagination evidence is incomplete; the inclusive end boundary is outside the retained range; registration PatchUrl, target fingerprint, or archive hash is stale; the DAT differs from the exact END_DATE PATCH profile; or another field/row is present | Re-read the complete parent collection, timeline, and nested usages; rebuild from fresh CVD-RBO24 evidence; validate with the task-local helper; rehash; and require new approval. History and nested usages do not block End Date when their preservation evidence is complete. Never substitute Delete. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO25 archive is handed off | Error | find_allowed_override | The exact selected physical target, complete timeline/nested-usage topology, pagination, registration PatchUrl, target fingerprint, or archive hash is missing or stale; the DAT differs from the exact DELETE_CHANGES DELETE profile; or another field/row is present | Re-read the complete parent collection, timeline, and nested-usage topology; rebuild from fresh CVD-RBO25 evidence; validate with the task-local helper; disclose permanent and potentially broader product-managed removal; rehash; and require new approval. Multiple slices and nested usages are observations, not blockers. Never substitute End Date. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO26 archive is handed off | Error | resolve_override_usage_mutation_shape | The selected usage, seven pre-change item-key fields, current business state, mutation shape, resolver/dependency/collision/read-back evidence, complete read receipts, registration PatchUrl, target fingerprint, or archive hash is stale; a key field contains a requested replacement rather than its current value; the DAT differs from the exact metadata-resolved PATCH correction; or an unrequested/unwritable field or row is present | Re-read the complete parent and exact usage detail, rebuild every changed-field resolver/dependency check, validate with the task-local helper, rehash, and require new approval. Never substitute Update. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO27 archive is handed off | Error | resolve_override_usage_mutation_shape | The selected usage is not one exact terminal open-ended slice, a future slice exists, the earlier-history fingerprint changed, the boundary is not later, any seven-field pre-change item-key value or current business value is stale, the mutation shape or resolver/dependency/collision/read-back evidence changed, the registration PatchUrl/target/hash is stale, the DAT differs from the metadata-resolved PATCH Update, or an unrequested/unwritable field or row is present | Re-read the complete timeline and exact usage detail, rebuild every changed-field check from current evidence, validate with the task-local helper, rehash, and require new approval. Earlier slices are preservation evidence. Never substitute Correct, End Date, or Delete. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO32 archive is handed off | Error | resolve_override_usage_end_date | The selected usage is not one exact terminal open-ended slice, a future slice exists, the complete timeline or hierarchy fingerprint changed, the inclusive boundary is outside the retained range, any seven-field item-key value is stale, the OverrideUsages PatchUrl/registration/target/hash changed, the DAT differs from the exact routing-only END_DATE PATCH row, or a business payload field or extra row is present | Re-read the complete parent hierarchy and exact usage detail, rebuild the CVD-RBO32 DAT with `../scripts/registered_child_contract.py`, rehash, and require fresh target-bound approval. Dispatch once through `core.data-loader`; never call Product REST, reuse proof values, or substitute Delete. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO32 result is reconciled | Error | resolve_override_usage_end_date | Loader detail does not prove one loaded and zero failed row, more than one submission occurred, complete reads do not prove the selected physical usage on the inclusive boundary, the date-aware prior-day count, and absence on the next day, EffectiveEndDate differs, a new usage slice appears, or ancestors, siblings, omitted fields, prior timeline, and unrelated collections changed | Classify as CONTRACT_INCOMPLETE, READBACK_MISMATCH, or OUTCOME_UNKNOWN; preserve the exact request and receipt and never replay automatically | No automatic write retry |
| A CVD-RBO34 archive is handed off | Error | resolve_override_usage_delete | The exact usage logical history, current seven-field item key, current owner/parent route, complete timeline, registration, target, or archive hash changed; the DAT differs from one payload-free DELETE row with exact `RangeMode=ZAP`; or a business payload field or extra row is present | Re-read the complete parent hierarchy and exact usage history, rebuild the CVD-RBO34 DAT with `../scripts/registered_child_contract.py`, rehash, and require fresh target-bound approval. Dispatch once through `core.data-loader`; never call Product REST, reuse proof values, or substitute End Date. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO34 result is reconciled | Error | resolve_override_usage_delete | Loader detail does not prove one loaded and zero failed row, more than one submission occurred, reads are incomplete, any nested row or exact-ID physical history remains, or the parent, owning Allowed Override, sibling usages, or unrelated collections changed | Classify as CONTRACT_INCOMPLETE, READBACK_MISMATCH, or OUTCOME_UNKNOWN; preserve the exact request and receipt and never replay automatically | No automatic write retry |
| A registered-child result is reconciled | Error | find_parent_definition | Loader detail is not one loaded/zero failed row, more than one submission occurred, the complete expanded parent read is absent, the requested child result is absent/duplicated/mismatched, or an ancestor/sibling changed | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay the write automatically | No automatic write retry |
| A CVD-RBO28 result is reconciled | Error | find_allowed_override | The requested mapped values do not match on the boundary, omitted/ancestor/sibling/nested-usage state drifted, or complete before/on-boundary reads cannot classify the observed scope | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN and do not replay. If requested values match on the boundary, record `allowedOverrideUpdateScope` as `boundary_only` when prior state remains before the boundary or `logical_history` when the requested state is also visible before it; either product-managed scope is a completed skill operation and is reported to QA. | No automatic write retry |
| A supported mutation is collecting input | Error | | A surrogate ID is requested or displayed, the next dependency lookup is skipped, or the response ends without the next missing business question | Apply the input-kind and continuation contract in ora_input_validation.md, keep IDs in machine state, and continue with the next label-based or free-form question | Yes, before preview |
| A supported native HDL mutation advances toward dispatch | Error | | A stage in the Governed Write Sequence below is skipped or reordered, approval is absent or not hash-bound, the archive changed, or upload/initiation would repeat | Stop at the first unmet stage; rebuild or reapprove as required and never replay a write automatically | Yes before upload; no automatic retry after dispatch |
| A supported native HDL mutation is reconciled | Error | find_parent_definition | Parent and Range Items do not come from the required complete expanded parent GET, or the direct /child/RangeItems link was used | Reject the evidence and repeat only the collection-level expanded parent GET; never retry or reconstruct the direct child route | Yes, with a fresh read-only GET |
| A CVD-HDL10 combined create resolves its Legislative Data Group | Error | find_legislative_data_group | The selected Legislative Data Group does not resolve exactly in the current operation | Keep the plan in collecting until the user selects one exact Legislative Data Group | Yes, before archive generation |
| A CVD-HDL10 combined create resolves its Value Definition Group | Error | find_value_definition_group | The selected existing Value Definition Group does not resolve exactly in the selected scope | Keep the plan in collecting until the user selects one exact existing group | Yes, before archive generation |
| A CVD-HDL10 combined create resolves its Calculation Type | Error | find_calculation_type | The selected Calculation Type is absent or ambiguous, or `parentPayloadShape` and `rangeItemResultShape` cannot establish its current parent fields, child result slots, and read-back mappings | Preserve the exact business selection and resolve the missing metadata. Return NOT_FOUND, AMBIGUOUS, or PAYLOAD_SHAPE_UNRESOLVED as applicable; never substitute Flat Amount. | Yes, before archive generation |
| A CVD-HDL10 combined create resolves its Unit of Measure | Error | find_unit_of_measure_code | An applicable Unit is absent or ambiguous, forbidden by the resolved parent shape, or incompatible with the resolved child result shape | Resolve the applicable current tenant value and rerun both shapes. Do not substitute Money or reject an exact customer-defined value solely because it was not a proof fixture. | Yes, before archive generation |
| A CVD-HDL10 combined create resolves its supplied Currency | Error | find_currency | A supplied Currency does not resolve exactly | Keep the plan in collecting until the user selects one exact Currency | Yes, before archive generation |
| A CVD-HDL10 combined create validates its local scope | Error | resolve_range_item_result_shape | The parent duplicate count is not zero, the child date differs from the parent date, range bounds or result inputs are invalid for the resolved shape, dependency compatibility fails, or either live template section/read-back contract is incomplete | Ask only for the unresolved business value or repair the current metadata mapping. Do not author an archive or ask for approval while the parent or child shape is incomplete. Environment classification is handled by central execution policy, not this business-shape gate. | Yes, before archive generation |
| A CVD-HDL10 archive is handed off or reconciled | Error | find_parent_definition | The archive does not contain the requested parent and same-start Range Item in one member, any authored parent/result field falls outside its resolved shape, its hash/schema evidence is stale, loader success is absent, or one expanded read does not prove the exact requested parent and child with every mapped value | Rebuild before approval or classify the dispatched result as incomplete; fingerprint and preserve all requested and unexpected sibling/unrelated-child state rather than relying on a proof-fixture count. Never replay a write. | Yes before dispatch; no automatic retry afterward |
| A CVD-HDL05 child create is planned | Error | resolve_range_item_result_shape | The exact parent is unresolved; a surrogate ID is authored; the proposed interval is a duplicate or conflicts under the resolved bound semantics; a required result input is missing or invalid; dependency compatibility fails; or current template/read-back mapping is incomplete | Keep the plan in preflight and ask only for the unresolved business value. Existing Range Items or unrelated child families are fingerprinted for preservation and are not eligibility blockers. Environment classification is handled by central execution policy. | Yes, before archive generation |
| A CVD-HDL05 archive is handed off | Error | resolve_range_item_result_shape | The DAT has a parent MERGE, another child section, an end date, an ID, a REST/language field, anything other than the one requested RangeItem MERGE using fixed keys plus `authoredRangeItemFields`, or stale parent/duplicate/template/resolver/read-back/dependency evidence | Rebuild from the current CVD-HDL05 target and `rangeItemResultShape`, rehash, and require a new preview and approval | Yes, before preview |
| A CVD-HDL11 Range Item Override Create is planned | Error | find_parent_definition | More than one parent is selected; the requested open-ended row is incompatible with the parent's effective range; its Calculation Type or applicable Unit of Measure does not resolve exactly in the current tenant; its required result-slot shape is unresolved; complete existing-Range-Item or unrelated-child preservation fingerprints are missing; the proposed lower bound exists; a type-comparable interval overlaps; central environment authorization is not ready; or live RangeItemOverride template preflight has not completed | Keep the plan in preflight; accept every exact delivered or customer-defined live type/unit value and every compatible parent shape rather than applying a Flat Amount/Money, child-count, unrelated-child, or task-local environment gate | Yes, before archive generation |
| A CVD-HDL11 archive is handed off or ready to dispatch | Error | find_parent_definition | The ZIP is not exactly one RangeItemOverride.dat; the DAT lacks SET PURGE_FUTURE_CHANGES Y; it has anything other than one RangeItemOverride MERGE whose fixed keys and resolved result fields follow current live-template order; it includes an end date, target ID, REST/language field, COMMENT, parent row, extra member, or unproved optional field; or its parent/type/unit/preservation/schema/Task Hook/hash evidence is stale | Invalidate approval and rebuild from the exact CVD-HDL11 profile and current read-only evidence | Yes before dispatch; no automatic retry afterward |
| A CVD-HDL11 result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed row; the complete expanded parent GET does not prove Range Item count N -> N+1; any pre-existing Range Item or unrelated child fingerprint changed; the requested row is absent or duplicated; any authored Value1, Value2, or Value3 fails its type-aware mapping to RangeValueA, RangeValueB, or RangeValueC; any additional authored result field lacks or fails its declared expanded-read mapping; or the new row is not open-ended | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay the write automatically | No automatic write retry |
| A CVD-HDL12 Range Item Override Update is planned | Error | resolve_range_item_override_update_shape | The exact target or complete timeline is unresolved; a future target slice exists; the boundary is not later or is occupied; canonical current-versus-requested comparison produces no `changedRangeItemFields`; `authoredRangeItemFields` contains anything beyond that delta plus live-contract-required support; an authored result lacks current template support, valid resolver or typed-input semantics, dependency compatibility, or a unique exact read-back mapping; the exact current `RangeItemOverride.dat` root discriminator/schema is absent; type/parent/LDG or physical dates would change; the pre-change bounds are not retained as stable target-address evidence; or requested bounds reverse or overlap a type-comparable sibling | Return to the next unresolved business choice or metadata mapping. A metadata-validated requested bound change is permitted business data and is not an identity change. Existing siblings and unrelated child families are fingerprinted for preservation, not treated as blockers. Do not author an archive, request approval, or substitute another lifecycle action. | Yes, before archive generation |
| A CVD-HDL12 archive is handed off or ready to dispatch | Error | resolve_range_item_override_update_shape | The ZIP is not exactly one `RangeItemOverride.dat`; the DAT lacks `SET PURGE_FUTURE_CHANGES N`; it is not one MERGE using the explicit boundary, retained key fields, and exact `authoredRangeItemFields`; it contains an end date, ID, REST/language field, COMMENT, parent row, extra member, or unproved result field; its shape was derived from anything other than the exact current `RangeItemOverride.dat` root discriminator/schema; or its target/timeline/sibling/template/resolver/read-back/dependency/Task Hook/hash evidence is stale | Invalidate approval and rebuild from fresh CVD-HDL12 reads and the current live template; require a new immutable preview and approval. | Yes before dispatch; no automatic retry afterward |
| A CVD-HDL12 result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed row; complete expanded-parent reads immediately before, on, and after the boundary do not prove the old mapped state through the day before, one new open-ended target slice from the boundary with every requested `rangeItemReadbackMappings` value, retained type/parent/LDG and omitted fields, and unchanged preflight preservation fingerprints | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay the write automatically. | No automatic write retry |
| A CVD-HDL13 Range Item Override Correct is planned | Error | resolve_range_item_override_correction_shape | The exact physical target or complete preservation evidence is unresolved; canonical current-versus-requested comparison produces no `changedRangeItemFields`; `authoredRangeItemFields` contains anything beyond that delta plus current-contract-required support; an authored bound/result lacks current template support, valid resolver or typed-input semantics, dependency compatibility, or a unique read-back mapping; the exact current `RangeItemOverride.dat` root schema is absent; requested bounds reverse or overlap a comparable sibling; or physical dates/type/parent/LDG/addressing would change | Ask only for the unresolved business value or metadata mapping. Existing history, siblings, and unrelated child families are fingerprinted for preservation, not treated as blockers. Do not constrain eligibility to the controlled proof's type, unit, bounds, result slot, or child counts. | Yes, before archive generation |
| A CVD-HDL13 archive is handed off or ready to dispatch | Error | resolve_range_item_override_correction_shape | The ZIP is not exactly one `RangeItemOverride.dat`; the DAT lacks `SET PURGE_FUTURE_CHANGES N`; it is not one MERGE using the retained physical start, stable pre-change address, exact business identity, and `authoredRangeItemFields`; it contains an end date, ID, REST/language field, COMMENT, parent row, extra member, or unproved result field; or its target/timeline/sibling/template/resolver/read-back/dependency/Task Hook/hash evidence is stale | Invalidate approval and rebuild from fresh CVD-HDL13 reads and the current live template; require a new immutable preview and approval. | Yes before dispatch; no automatic retry afterward |
| A CVD-HDL13 result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed row; complete expanded-parent reads at the selected start and a later in-range date do not prove the same single physical slice, unchanged physical dates and identity, every requested mapped bound/result value, no new future slice, and unchanged parent/sibling/unrelated-child fingerprints | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay the write automatically. | No automatic write retry |
| A CVD-HDL09D Range Item Delete resolves its parent | Error | find_parent_definition | The parent was not resolved before Range Item selection, expanded-parent pagination is incomplete, or sibling/unrelated-child fingerprints are missing | Refresh the exact parent and complete child collections before target selection. Existing siblings or other child families do not block an exact targeted Delete. | Yes, before archive generation |
| A CVD-HDL09D Range Item Delete resolves its item | Error | resolve_range_item_result_shape | The target was not selected through CVD-HDL09S; more than one physical row matches its business key/date identity; its complete timeline or current schema/Task Hook evidence is missing; or the exact physical-row Delete key cannot be constructed from the current template | Return to label-only Range Item selection or complete the missing metadata. Do not select the first match, narrow eligibility by calculation type/result slot, require the target to be the sole Range Item, or reject a complete multi-slice timeline. Retain all slices for the QA-facing effect preview and post-load scope observation. | Yes, before archive generation |
| A CVD-HDL09D archive is handed off or dispatched | Error | find_range_item | The DAT is not exactly one current-template-compliant business-key RangeItem row using the DELETE instruction, its complete physical identity or target/timeline/sibling fingerprint changed, the archive hash changed, or a write would be replayed | Invalidate approval and rebuild from fresh read-only evidence; never replay an uncertain write | Yes before dispatch; no automatic retry afterward |
| A CVD-HDL09D result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed child rows, the parent is absent, post-load reads cannot classify which target slices remain, or a preflight other-logical-Range-Item or unrelated-child fingerprint changed | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request, and do not replay it. When reads are complete, record `rangeItemDeleteScope` and report Fusion's observed target-timeline effect without making a particular slice/history result a task-local success gate. | No automatic write retry |
| A CVD-HDL09A Range Item Correct is planned | Error | resolve_range_item_result_shape | The exact physical target is unresolved; canonical current-versus-requested comparison produces no `changedRangeItemFields`; `authoredRangeItemFields` contains anything beyond that delta plus live-contract-required support; an authored result lacks current template support, valid resolver or typed-input semantics, dependency compatibility, or a unique exact read-back mapping; parent/LDG/dates/immutable identity would change; the pre-change bounds are not retained as stable target-address evidence; or requested bounds reverse or overlap a type-comparable sibling | Ask only for the unresolved business value or report a no-op. A metadata-validated requested bound change is permitted business data and is not an identity change. Preserve every exact live-validated result value and do not substitute Value1. | Yes, before archive generation |
| A CVD-HDL09B Range Item Update is planned | Error | resolve_range_item_result_shape | The exact terminal open-ended target or complete timeline is unresolved; a future slice exists; the later boundary is invalid or occupied; canonical current-versus-requested comparison produces no `changedRangeItemFields`; `authoredRangeItemFields` contains anything beyond that delta plus live-contract-required support; an authored result lacks current template support, valid resolver or typed-input semantics, dependency compatibility, or a unique exact read-back mapping; parent/LDG/immutable identity would change; the pre-change bounds are not retained as stable target-address evidence; or requested bounds reverse or overlap a type-comparable sibling | Ask only for the unresolved business value, boundary, or metadata mapping. A metadata-validated requested bound change is permitted business data and is not an identity change. Fingerprint and preserve siblings, unrelated child collections, and historical slices; do not treat their presence as a blocker. | Yes, before archive generation |
| A CVD-RBO33 archive is handed off | Error | resolve_range_item_end_date | The selected RangeItems target is not one exact terminal open-ended slice; a future slice exists; pagination, timeline, parent, sibling, Allowed Override/Usage, or unrelated-collection fingerprints are incomplete or changed; the inclusive boundary is outside the retained range; the RangeItems registration, target, or archive hash changed; the DAT differs from the exact routing-only END_DATE PATCH row; or a business payload field or extra row is present | Re-read the complete parent and target timeline, rebuild the CVD-RBO33 DAT with `../scripts/range_item_end_date_control.py`, rehash, and require fresh target-bound approval. Dispatch once through `core.data-loader`; never call Product REST, reuse proof values, require a disposable fixture, or substitute native HDL/Delete. A Calculation Type override is preservation state and is not a blocker. | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO33 result is reconciled | Error | resolve_range_item_end_date | Loader detail does not prove one loaded and zero failed row, more than one submission occurred, complete reads do not prove the selected physical RangeItems target through the inclusive boundary and absent the next day, EffectiveEndDate differs, a new slice appears, or target Calculation Type/results, parent, siblings, prior history, Allowed Overrides/Usages, omitted fields, or unrelated collections changed | Classify as CONTRACT_INCOMPLETE, READBACK_MISMATCH, or OUTCOME_UNKNOWN; preserve the exact request and receipt and never replay automatically | No automatic write retry |
| A Parent Correct resolves its target and requested state | Error | resolve_parent_correction_shape | Environment classification is missing; the exact effective slice is unresolved; the request has no actual delta; a changed field is absent from the current template or lacks an exact lookup/read-back mapping; BaseName, LegislativeDataGroupName, EffectiveStartDate, EffectiveEndDate, or another immutable identity/control would change; or a shape-dependent change is incompatible with retained children | Ask only for the unresolved business value or environment classification. Preserve every exact REST/LOV-proven customer-defined value. Do not call a target production merely because classification is absent, do not require childless state, and do not replace live metadata with Currency/Name allowlists. | Yes, before archive generation |
| A CVD-HDL07A archive is handed off | Error | resolve_parent_correction_shape | The DAT omits SET PURGE_FUTURE_CHANGES N; is not exactly one in-place parent MERGE; contains anything outside retained identity plus changedParentFields; includes a surrogate ID, REST/language field, unchanged requested field, or stale schema/lookup/read-back evidence | Rebuild from the selected slice and current correctionPayloadShape, then require a new immutable preview and approval | Yes, before preview |
| A confirmed CVD-HDL07A archive is ready to dispatch | Error | find_parent_definition | A fresh exact expanded read or archive rehash differs from the approved target fingerprint or SHA-256 | Invalidate approval, rebuild from current state, and request a new approval; do not dispatch | Yes, with fresh read-only evidence |
| A Parent Correct includes Name among its changed fields | Error | find_parent_definition | The corrected Name is blank or unchanged; complete scoped pagination finds another exact proposed-Name match; BaseName or another immutable key would change; or ValueDefnId was not resolved from the fresh exact target | Return to business-label target or requested-state collection; never ask the user for ValueDefnId. Name may be corrected together with other live-template-supported fields. | Yes, before archive generation |
| A CVD-HDL07D archive is handed off | Error | resolve_parent_correction_shape | The DAT lacks SET PURGE_FUTURE_CHANGES N; is not exactly one ValueDefinition MERGE using fresh ValueDefnId, retained EffectiveStartDate, corrected ValueDefinitionName, and only the other proved changedParentFields; includes BaseName, LDG/date changes, REST/language fields, or a user-supplied/reused ID; or its schema, target, collision, Task Hook, or hash evidence is stale | Rebuild from current correctionPayloadShape and fresh operation-local reads, then require a new immutable preview and approval | Yes, before preview |
| A Parent Correct result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed row; the selected slice does not retain the same physical dates and immutable identity; any changed field fails changedParentReadbackMappings; any unchanged field, child, or unrelated physical slice changed; or a corrected Name still conflicts | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the receipt, and do not replay the write | No automatic write retry |
| A CVD-HDL07B Parent Update resolves its target and boundary | Error | find_parent_definition | Environment classification is missing; the target was not explicitly selected through CVD-HDL07S; the selected slice is not the exact terminal open-ended slice; complete timeline evidence is absent; a future slice or occupied boundary exists; the new boundary is not after the selected physical start; or BaseName, LDG, an existing slice start, or a pre-existing historical boundary would change outside Fusion's expected closure of the selected terminal slice on the day before the new boundary | Resolve only the missing classification, label-based target, timeline, or boundary evidence. A requested ValueDefinitionName change is validated by resolve_parent_update_shape rather than treated as target drift. Environment classification feeds central authorization and is not a task-local production/nonproduction eligibility rule. Do not author an archive or ask for approval until the target is exact. | Yes, before archive generation |
| A CVD-HDL07B Parent Update resolves its requested state | Error | resolve_parent_update_shape | The current-to-requested delta is empty; a changed field is absent from or nonwritable in the current template; a required live resolver is unresolved or ambiguous; a typed-input field lacks declared validation semantics; an exact read-back mapping is absent; a dependency compatibility check fails; or a requested Name is blank, collides, or lacks fresh ValueDefnId addressing | Ask only for the unresolved business value or correct the invalid field. Preserve every exact live-validated customer-defined value. Treat Name like another metadata-driven changed field after applying its addressing and collision requirements; do not replace current metadata with a packaged field/value allowlist. | Yes, before archive generation |
| A Name-changing CVD-HDL07B preview is prepared | Error | resolve_parent_update_shape | The preview omits the current Name, requested Name, effective boundary, or the possible historical Name effect | Include this disclosure in the normal business preview: Fusion may apply the new Name to earlier versions as well as from the requested date; readback will report its actual scope. Bind the existing approval to that preview. Name Update remains available for QA; do not add a separate waiver or second approval. | Yes, by completing the preview |
| A CVD-HDL07B archive is handed off | Error | resolve_parent_update_shape | The DAT omits SET PURGE_FUTURE_CHANGES N; is not exactly one parent MERGE; does not use the explicit boundary; contains anything outside changedParentFields and proved supporting identity; includes EffectiveEndDate, BaseName, an unrelated surrogate ID, REST/language field, an unchanged requested field, or stale target/timeline/template/resolver/read-back/dependency evidence; or a Name-changing row lacks its fresh ValueDefnId and requested ValueDefinitionName | Rebuild from the exact selected terminal slice and current updatePayloadShape, then require a new immutable preview and approval | Yes, before preview |
| A confirmed CVD-HDL07B archive is ready to dispatch | Error | find_parent_definition | A fresh exact expanded read, complete timeline and future-slice check, child/historical-slice fingerprint, resolved delta, boundary-occupancy check, or archive rehash differs from the approved target fingerprint, boundary, updatePayloadShape, or SHA-256 | Invalidate approval, rebuild from current state, and request a new approval; do not dispatch | Yes, with fresh read-only evidence |
| A CVD-HDL07B result is reconciled | Error | find_parent_definition | Loader detail does not prove one loaded and zero failed row; the prior-day read does not show the old slice and old mapped values through the day before the boundary, except that a requested Name change is evaluated separately as product-managed scope; the boundary/following-day reads do not show one new open-ended slice with every changedParentReadbackMappings value; an omitted field, child, historical non-Name value, or unrelated collection changed; or stable BaseName/LDG identity differs | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and complete preservation evidence, and do not replay it. For a requested Name change, classify the complete before/on/after and history evidence through parent_update_contract.py. Accept verified boundary-only or logical-history scope, but report logical-history propagation with an explicit QA warning that Name changed on earlier versions. Do not claim a boundary-only rename for that result. Missing or inconsistent scope remains unverified. The Name exception never permits changes to children, omitted non-Name fields, or unrelated records. | No automatic write retry |
| A CVD-HDL07C Parent Delete is planned | Error | find_parent_definition | Authoritative environment classification is missing; the target was not explicitly selected through CVD-HDL07S for this operation; it has children, lacks complete timeline evidence, or does not have exactly one physical slice | Resolve only the missing classification, label-only target selection, child evidence, or timeline proof. Production or nonproduction classification is not a task-local business-shape gate; central execution policy determines whether the classified target may be mutated and supplies the destructive-action approval boundary. Do not author an archive or request execution approval until the plan is complete. | Yes, before archive generation |
| A CVD-HDL07C archive is handed off | Error | find_parent_definition | The DAT has anything other than exactly one complete-range ValueDefinition row using the DELETE instruction, contains a child/ID/REST/language field, or its schema/Task Hook evidence is stale | Rebuild from the exact CVD-HDL07C profile and restart validation | Yes, before preview |
| A confirmed CVD-HDL07C archive is ready to dispatch | Error | find_parent_definition | A fresh exact expanded read, complete timeline check, or archive rehash differs from the approved target fingerprint or SHA-256 | Invalidate approval, rebuild from current state, and request a new approval; do not dispatch | Yes, with fresh read-only evidence |
| A CVD-HDL07C result is reconciled | Error | find_parent_definition | Loader detail does not prove one successful Delete row or any complete exact Name-and-LDG read at the former start, following day, or later date still finds the parent | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request, and do not replay it | No automatic write retry |
| Parent create is planned | Error | find_value_definition_group | The same plan creates a new value definition group | Complete CVD-RBO23 as a separate registered-root operation, reconcile it exactly, and only then prepare a new parent-Create plan using that verified group | Yes, through two distinct previews and approvals |
| CVD-HDL04 parent create resolves its Calculation Type | Error | find_calculation_type | The selected Calculation Type is not one exact current CalculationTypeVO row | Resolve the selection again. Do not substitute Flat Amount and do not reject an exact customer-defined label merely because it is absent from the packaged map | Yes, before shape resolution |
| CVD-HDL04 parent create resolves an applicable Unit of Measure | Error | find_unit_of_measure_code | The selected Unit of Measure is not one exact current PAY_UNITS row or is forbidden by the resolved parent shape | Resolve an applicable selection again. Do not substitute Money and do not reject an exact non-Money value solely because of its code | Yes, before archive generation |
| CVD-HDL04 parent create is planned | Error | resolve_parent_payload_shape | parentPayloadShape does not identify the semantic type, applicable unit, required/optional/forbidden fields, live-template membership, resolver lineage, and readable reconciliation mapping for every conditional field | Return PAYLOAD_SHAPE_UNRESOLVED, retain the exact business selections, and stop before DAT authoring. Never guess a field set or call the LOV value invalid | Yes, with current metadata or an explicit missing business value |
| A CVD-HDL04 parent shape uses values or a combination different from historical proof fixtures | Error | resolve_parent_payload_shape | The exact current Calculation Type or applicable Unit of Measure is unresolved, or parentPayloadShape lacks current template membership, resolver or typed-input semantics, dependency compatibility, or an exact read-back mapping for an authored field | Retain the exact business selections and return PAYLOAD_SHAPE_UNRESOLVED until the missing contract evidence is complete. When the complete shape resolves, continue through the ordinary immutable preview and approval gates; never require a separate QA proof solely because the values or combination differ from a historical fixture. | Yes, before DAT authoring |
| Parent create is handed to Data Loader | Error | find_legislative_data_group | LegislativeDataGroupName is absent, or LegislativeDataGroupId or LegislationCode appears in the DAT | Re-resolve the selected LDG and author only its exact business name | Yes, before archive generation |
| Parent create is handed to Data Loader | Error | find_value_definition_group | ValueGroupName is absent or mismatched, or ValueGroupId appears in the DAT | Re-resolve the current-operation group and author only its exact business name | Yes, before archive generation |
| Parent create is handed to Data Loader | Error | find_calculation_type | CalculationTypeName is absent or mismatched, or CalcTypeId or CalculationTypeId appears in the DAT | Re-resolve the current-operation type and author only its exact business name | Yes, before archive generation |
| Parent create is handed to Data Loader | Error | | The DAT filename is not ValueDefinition.dat, the discriminator is not ValueDefinition, the row is not one MERGE, an authored Date is not YYYY/MM/DD, or it contains REST controls, surrogate IDs, Language, or SourceLang | Rebuild from the exact CVD-HDL04 profile and serialize its normalized ISO business dates through `../scripts/date_contract.py` | Yes, before preview |
| Parent create is handed to Data Loader | Error | | Live native HDL hierarchy, attributes, or UCM template was not refreshed, does not exactly match, or changed after archive generation | Stop and rebuild from current metadata | Yes, before preview |
| A CVD-HDL04 FM parent is planned | Error | find_database_item | The required database item does not resolve exactly, DatabaseItemId would be exposed/authored, DatabaseItemName is absent from the live template, or its REST read-back mapping is missing | Resolve the business item again and author only DatabaseItemName; otherwise keep the payload shape unresolved | Yes, before archive generation |
| CVD-HDL04 parent conditional fields are planned | Error | resolve_parent_payload_shape | A supplied field is forbidden by the resolved shape, a required field is missing, or an authored conditional field lacks current template support, a declared resolver where applicable, or an exact readable reconciliation mapping | Reject an inapplicable extra field or collect the missing business value. If evidence is insufficient, return PAYLOAD_SHAPE_UNRESOLVED; never silently remove or guess a requested value | Yes, before archive generation |
| A Create command shares an operation ID or business-value provenance with a prior run | Error | | The new operation inherited inputs, IDs, lookup results, defaults, drafts, payloads, archives, approvals, or receipts | Allocate a new operation ID, initialize empty collecting state, and resolve the current command independently | Yes, before any lookup or authoring |
| A CVD-RBO23 Value Definition Group Create is planned | Error | resolve_registered_value_definition_group_business_object | The current registered root is absent/drifted, Name or Base Name is missing/unsafe, the LDG does not resolve exactly, pagination is incomplete, a partial/multiple collision exists, or one exact group already exists | Stop before approval. For one exact existing group return ALREADY_EXISTS and offer separate parent consumption; otherwise resolve the stated blocker. Never author dates, effectiveOf, IDs supplied by the user, a parent row, or a product REST write. | Yes, before archive generation |
| A CVD-RBO23 archive is handed off | Error | resolve_registered_value_definition_group_business_object | The ZIP is not exactly one `payrollValueDefinitionGroups.dat`; its field order differs from BaseName, LegislativeDataGroupId, Name, RestAction; it has anything other than one root MERGE routed as POST; or its schema/duplicate/hash evidence is stale | Rebuild with `../scripts/value_definition_group_contract.py`, obtain a new hash-bound preview, and require separate approval | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO23 result is reconciled | Error | find_value_definition_group | Loader detail does not prove one loaded and zero failed row, pagination is incomplete, or exact scoped REST readback does not find exactly one requested Name+BaseName+LDG group | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay automatically | No automatic write retry |
| A CVD-RBO30 Value Definition Group Name Edit is planned | Error | resolve_value_definition_group_edit_target | The current registration/Edit fields drifted, target/proposed-name/reference pagination is incomplete, zero or multiple exact current targets exist, the requested Name is missing/unsafe/unchanged/colliding, or preservation evidence is incomplete | Stop before approval. Resolve one exact target and a distinct collision-free Name, retain BaseName/LDG/ValueGroupId/reference fingerprints, and never request IDs or impose a zero-reference gate. | Yes, before archive generation |
| A CVD-RBO30 archive is handed off | Error | resolve_registered_value_definition_group_business_object | The ZIP is not exactly one `payrollValueDefinitionGroups.dat`; its field order differs from ValueGroupId, Name, RestAction; it has anything other than one root MERGE with RestAction PATCH; it contains BaseName, LDG, dates/effectiveOf, or another field; or target/collision/reference/schema/hash evidence is stale | Rebuild with `../scripts/value_definition_group_contract.py`, obtain a new hash-bound preview, and require separate approval | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO30 result is reconciled | Error | resolve_value_definition_group_edit_target | Loader detail does not prove one loaded and zero failed row, reads are incompletely paginated, the requested Name is not exactly present, the former Name remains for the same group, or ValueGroupId/BaseName/LDG/references changed | Classify as CONTRACT_INCOMPLETE, READBACK_MISMATCH, or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay automatically | No automatic write retry |
| A CVD-RBO29 Value Definition Group Delete is planned | Error | resolve_value_definition_group_delete_target | The current registration/keys drifted, target pagination is incomplete, zero or multiple exact Name+BaseName+LDG matches exist, references are incompletely read or nonzero, or permanent removal was not disclosed | Stop before approval. Resolve one exact target, require zero references, disclose that the non-date-effective group is permanently removed, and never substitute End Date or request ValueGroupId from the user. | Yes, before archive generation |
| A CVD-RBO29 archive is handed off | Error | resolve_registered_value_definition_group_business_object | The ZIP is not exactly one `payrollValueDefinitionGroups.dat`; its field order differs from ValueGroupId, RestAction; it has anything other than one root DELETE with RestAction DELETE; it contains dates/effectiveOf or mutable business fields; or its target/reference/hash evidence is stale | Rebuild with `../scripts/value_definition_group_contract.py`, obtain a new hash-bound destructive preview, and require separate approval | Yes before dispatch; no automatic retry afterward |
| A CVD-RBO29 result is reconciled | Error | resolve_value_definition_group_delete_target | Loader detail does not prove one loaded and zero failed row, either read is incompletely paginated, the exact target remains, or a reference exists | Classify as CONTRACT_INCOMPLETE or OUTCOME_UNKNOWN, preserve the request and receipt, and never replay automatically | No automatic write retry |
| A parent create plan lacks current-operation user-selection provenance for Value Definition Group, Calculation Type, or applicable Unit of Measure | Error | find_value_definition_group | A value was inherited or an unselected lookup result was used | Present complete in-scope choices and remain collecting until the user selects every unresolved value | Yes, before authoring |
| Parent create archive is handed off | Error | | Exact immutable preview, SHA-256, live validation, Task Hook validation, current approval, or exact read-back plan is missing | Complete the native HDL lifecycle gate first | Yes |
| A prior mutation outcome is unknown | Error | find_parent_definition | A replay is proposed before request and exact parent reconciliation | Reconcile first; never retry blindly | No |
| A mutation response is treated as completion | Error | | Data Loader detail status or exact parent read-back is missing or mismatched | Keep the operation in verification and do not replay | No |
| State or diagnostics are persisted | Error | | Password, token, cookie, authorization header, CSRF value, or raw secret is present | Remove secret material and retain only credential references/environment alias | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_legislative_data_group | Before any scoped read or mutation plan | LDG ID, Name, LegislationCode | ora_reference_lookups.md |
| resolve_registered_cvd_business_object | Before CVD-RBO18/CVD-RBO21/CVD-RBO22/CVD-RBO24/CVD-RBO25/CVD-RBO26/CVD-RBO27/CVD-RBO28/CVD-RBO31/CVD-RBO32/CVD-RBO33/CVD-RBO34 DAT authoring, approval, and dispatch | Current finder-resolved registration ID, root/template identity, validated sections/fields, exact applicable hierarchy metadata, and schema fingerprint. Every CVD-RBO21 Create also requires ordered OverrideUsages template fields plus complete ValueSetCode visibility, writability, exclusion, mandatory, and read-back evidence. The base shape is eligible only when this current field contract proves ValueSetCode optional; the conditional shape additionally requires the live TABLE lookup. CVD-RBO22/CVD-RBO24/CVD-RBO25/CVD-RBO28 require AllowedOverrides PatchUrl; CVD-RBO26/CVD-RBO27 require the ancestor-as-of OverrideUsages PatchUrl, seven physical item keys, retained-start SysEffectiveDate and explicit ValueDefnId routing; CVD-RBO32/CVD-RBO34 require the ancestor-as-of PatchUrl, SysEffectiveDate and explicit ValueDefnId template support, FOREIGN_KEY mapping, and empty-payload behavior. CVD-RBO31 requires the root user-key order, root PatchUrl, root template controls, and exclusion of the ID and physical dates from the product payload. CVD-RBO33 requires the RangeItems object/parent key order, boundary-as-of PatchUrl, routing fields, and payload exclusions. | ora_reference_lookups.md |
| resolve_parent_end_date | Before CVD-RBO31 archive authoring, approval, dispatch, and reconciliation | One exact current open-ended parent selected by business values, complete pagination/timeline/expanded topology, explicit inclusive boundary, target and topology fingerprints, current registered-root receipt, exact one-row DAT validation, and before/on/after reconciliation plan | ora_reference_lookups.md |
| resolve_override_usage_end_date | Before CVD-RBO32 archive authoring, approval, dispatch, and reconciliation | One exact terminal open-ended usage selected through business labels, all seven current item-key values, complete hierarchy/timeline/pagination, explicit inclusive boundary, target and preservation fingerprints, current registered-hierarchy receipt, exact one-row DAT validation, and before/on/after reconciliation plan | ora_reference_lookups.md |
| resolve_override_usage_delete | Before CVD-RBO34 archive authoring, approval, dispatch, and reconciliation | One exact current Override Usage selected through business labels, all seven current item-key values, complete hierarchy/timeline/pagination with at least one physical slice, target and preservation fingerprints, current registered-hierarchy receipt, exact one-row ZAP DELETE validation, and full-history absence reconciliation plan | ora_reference_lookups.md |
| resolve_range_item_end_date | Before CVD-RBO33 Range Item or Range Item Override archive authoring, approval, dispatch, and reconciliation | One exact terminal open-ended RangeItems target selected through parent and business values, complete timeline/expanded-parent/pagination evidence, retained Calculation Type/results, explicit inclusive boundary, target/sibling/unrelated-child fingerprints, current RangeItems registration receipt, exact one-row DAT validation, and before/on/after reconciliation plan | ora_reference_lookups.md |
| find_calculation_type | Parent Create and any Range result-shape resolution, including CVD-HDL11/CVD-HDL12/CVD-HDL13 | CalculationTypeId retained machine-only, exact current name, and semantic code when returned or resolved | ora_reference_lookups.md |
| resolve_parent_payload_shape | Standalone CVD-HDL04 after exact Calculation Type selection; finalize after exact UOM selection only when preliminary field-state evidence makes UOM applicable | Preliminary UOM applicability, semantic type, applicable unit when any, required/optional/forbidden parent fields, authored field set, resolver lineage, template fingerprint, and read-back mappings | ora_reference_lookups.md |
| resolve_parent_correction_shape | Parent Correct after exact parent and effective-slice selection | Requested post-correction state, actual field delta, live template membership, exact LOV receipts, immutable identity, child-compatibility result, changedParentFields, and changedParentReadbackMappings | ora_reference_lookups.md |
| resolve_parent_update_shape | Parent Update after exact terminal-slice selection and later-boundary validation | Requested post-update state, actual field delta including ValueDefinitionName when requested, live template membership and writability, exact resolver receipts or declared typed-input validations, stable BaseName/LDG/date keys, fresh ValueDefnId and zero-collision evidence for a Name change, retained existing slice starts and pre-existing historical boundaries, expected terminal-slice split semantics, dependency compatibility, child and historical-slice fingerprint, changedParentFields, and changedParentReadbackMappings | ora_reference_lookups.md |
| resolve_range_item_result_shape | CVD-HDL10, CVD-HDL05, CVD-HDL09A, CVD-HDL09B, and CVD-HDL09D after exact parent/type/unit and, for lifecycle work, exact child selection | Semantic bound/result signature; unique read-back mappings; current-template-writable bound/result fields; resolver or typed-input validation; canonical changedRangeItemFields; exact supporting fields; post-change ordering/overlap receipt; and target/timeline/preservation fingerprints. Existing-row mutations retain the pre-change target address. CVD-HDL09D instead requires the exact selected physical-row DELETE key plus complete timeline observation evidence. | ora_reference_lookups.md |
| resolve_range_item_override_update_shape | CVD-HDL12 after exact override target and terminal-slice selection | Exact current RangeItemOverride.dat root/schema; stable pre-change address; retained type/parent/LDG identity; current/requested bound/result state; canonical changed/authored fields; post-change ordering/overlap receipt; resolver/typed-input/dependency/read-back evidence; collection completeness; boundary availability; and target/timeline/preservation fingerprints | ora_reference_lookups.md |
| resolve_range_item_override_correction_shape | CVD-HDL13 after exact physical override-slice selection | Exact current RangeItemOverride.dat root/schema; stable pre-change address and retained physical dates; retained type/parent/LDG identity; current/requested bound/result state; canonical changed/authored fields; post-change ordering/overlap receipt; resolver/typed-input/dependency/read-back evidence; collection completeness; and target/timeline/preservation fingerprints | ora_reference_lookups.md |
| resolve_allowed_override_correction_shape | CVD-RBO22 after exact physical-row selection | Stable pre-change item key, canonical requested business-field delta, current template/attribute writability, resolver or typed-input receipts, dependency/collision evidence, ordered changed/supporting fields, exact read-back mappings, and hierarchy/timeline preservation fingerprints | ora_reference_lookups.md |
| resolve_allowed_override_update_shape | CVD-RBO28 after exact terminal-row selection | Stable pre-change item key, explicit later boundary, canonical requested business-field delta, current template/attribute writability, resolver or typed-input receipts, dependency/collision evidence, ordered changed/supporting fields, exact read-back mappings, and hierarchy/timeline/nested-usage fingerprints | ora_reference_lookups.md |
| resolve_override_usage_mutation_shape | CVD-RBO26/CVD-RBO27 after exact physical-usage selection | Seven pre-change item-key fields, canonical requested business-field delta, current template/attribute writability, resolver or typed-input receipts, dependency/collision evidence, ordered changed/supporting fields, exact read-back mappings, and hierarchy/detail/timeline preservation fingerprints | ora_reference_lookups.md |
| find_unit_of_measure_code | Parent Create and any Range result-shape resolution when the parent/type semantics make a unit applicable | UnitOfMeasure code and meaning | ora_reference_lookups.md |
| find_value_definition_group | Parent create, group Create collision/reconciliation, group Name Edit target/collision/reconciliation, or group Delete target/absence reconciliation | Existing ValueGroupId, Name, BaseName, and complete-pagination receipt | ora_reference_lookups.md |
| find_value_definition_group_references | CVD-RBO30 preservation preflight/reconciliation or CVD-RBO29 Delete preflight/reconciliation | Complete reference count and fingerprint for the operation-local ValueGroupId | ora_reference_lookups.md |
| resolve_value_definition_group_edit_target | CVD-RBO30 preflight, pre-dispatch refresh, and reconciliation | Current registration, exact current/proposed-name receipts, machine-only ValueGroupId, retained BaseName/LDG, and complete reference fingerprint | ora_reference_lookups.md |
| resolve_value_definition_group_delete_target | CVD-RBO29 preflight, pre-dispatch refresh, and reconciliation | Current registration, exact target/absence receipt, zero-reference receipt, and target fingerprint | ora_reference_lookups.md |
| resolve_registered_value_definition_group_business_object | CVD-RBO23 Create, CVD-RBO30 Name Edit, or CVD-RBO29 Delete before authoring, approval, and dispatch | Current finder-resolved registration ID, flat/non-date-effective root identity, template, operations, applicable Create fields/user key, Edit fields/writability, or Delete keys, and schema fingerprint | ora_reference_lookups.md |
| find_parent_definition | Exact reads, reconciliation, or Parent Correct/Update/Delete target validation | Effective slice, immutable business identity, every current and requested parent field, operation-local IDs, child snapshots, links, complete timeline state, and proposed-Name collision receipt when applicable | ora_reference_lookups.md |
| find_range_item | Ordinary Range Item or CVD-HDL12/CVD-HDL13 Range Item Override target selection, validation, and reconciliation after the parent resolves | Exact range bounds, type-specific result state, physical effective range, internal child identity, complete target timeline, and sibling/unrelated-child fingerprints; internal IDs remain machine-only | ora_reference_lookups.md |
| extract_active_resource_links | GET navigation, reconciliation, and future native HDL investigation | Current item/collection links, opaque keys, physical effective range, retrieval time | ora_reference_lookups.md |
| find_database_item | CVD-HDL04 when its resolved shape requires a database item | Internal DatabaseItemId and business DatabaseItemName | ora_reference_lookups.md |
| find_currency | Parent create with an explicit currency, Parent Correct when Currency is changed, or Parent Update when Currency is among changedParentFields | CurrencyCode and Name | ora_reference_lookups.md |
| find_override_type | CVD-RBO18 or CVD-RBO22/CVD-RBO24/CVD-RBO25/CVD-RBO28 retained-type validation, or read-only Allowed Override semantics | Eligible OverrideType code and meaning | ora_reference_lookups.md |
| find_allowed_override | CVD-RBO18 duplicate validation, CVD-RBO21/CVD-RBO26/CVD-RBO27/CVD-RBO32/CVD-RBO34 parent selection, CVD-RBO22 target/collision/reconciliation, CVD-RBO28 Update eligibility/reconciliation, CVD-RBO24 End Date eligibility/reconciliation, CVD-RBO25 Delete eligibility/reconciliation, and registered-child effective-range resolution | Exact Allowed Override identity, owning Value Definition, Override Type, current/requested Prompt state, effective slice, nested usage count, pagination and timeline receipts, physical slice count, links, collision/boundary state, lifecycle eligibility, and observed update/delete scope | ora_reference_lookups.md |
| find_calculation_component | CVD-RBO21 Create, CVD-RBO26/CVD-RBO27 current/replacement component validation, CVD-RBO32 retained item-key validation, or read-only Override Usage semantics | Current and requested component IDs, business labels, and owning card ID | ora_reference_lookups.md |
| find_table_value_set | CVD-RBO21 Create when Value Set is supplied or current metadata marks ValueSetCode mandatory; any supported Range result shape requiring ValueSetName; read-only Usage Rule semantics; or native HDL investigation | Exact Code and Meaning, TABLE validation type, value data type, unique-match count, and complete-pagination receipt | ora_reference_lookups.md |
| find_override_usage_receipt | CVD-RBO21 duplicate/reconciliation, CVD-RBO26/CVD-RBO27/CVD-RBO32/CVD-RBO34 target/key/duplicate/reconciliation, or read-only Override Usage inspection, including nested reads that return 404 with reconstructed ancestor keys | Exact usage ID, seven current item-key values, effective slice and timeline, owning Allowed Override, current/requested component, retained card/LDG/value set, boundary state, and joined display values | ora_reference_lookups.md |

## Governed Write Sequence

Every supported mutation follows this order. Only upload and initiation are
writes; all earlier Fusion calls are read-only discovery or validation.

| Sequence | Stage | Required Result |
|---|---|---|
| 1 | Fresh operation state | Allocate a new operation ID and empty operation-local business state. |
| 2 | REST GET discovery | Resolve every user-facing choice in the selected environment and scope. |
| 3 | Target or duplicate check | Prove one eligible target or zero exact create duplicates, as required by the operation. |
| 4 | Live loader metadata validation | Refresh the relevant native HDL business object or exact registered ADF REST hierarchy, fields, and UCM template through core/data-loader. |
| 5 | Deterministic DAT/ZIP generation | Construct from the exact operation-specific task-owned profile and validate the unuploaded archive. |
| 6 | Immutable preview and SHA-256 | Show business-facing values, row counts, expected effect, and the exact archive hash. |
| 7 | Standalone approval | Accept only the exact standalone approve bound to operation ID, environment, archive hash, and target fingerprint when applicable. |
| 8 | Pre-dispatch revalidation | Rehash the archive and refresh stale-sensitive target or duplicate evidence; invalidate approval on any change. |
| 9 | Data Loader upload | Upload the approved archive once and persist the receipt immediately. |
| 10 | Data Loader initiation | Initiate the uploaded request once and persist its request/process identifier immediately. |
| 11 | Automatic read-only polling | Poll the same request until terminal, then retrieve its detail result or log without requiring another user prompt. |
| 12 | Authoritative reconciliation | Run the operation-specific expanded parent GET and classify completion only when loader detail and read-back agree. |
| 13 | Multi-DAT continuation checkpoint | When the active user prompt has an ordered plan containing more than one independent `.dat` load, report the just-reconciled load, state the completed/total count and every remaining business-facing load, explicitly say the overall prompt is not complete, and ask whether to proceed with the next load. Do not advance automatically. |

Never replay upload or initiation after an uncertain response. Reconcile the
existing request by persisted identifiers and read-only history before another
write can be considered.

### CVD-MULTI-DAT-CONTINUATION

Apply this checkpoint only when the released operation routing has already
determined that one user prompt requires two or more independent `.dat` loads.
It does not force decomposition or replace a valid combined profile. Maintain
one ordered prompt-level load plan while giving every load its own operation
state, immutable archive, preview, approval, dispatch, terminal result, and
authoritative reconciliation.

After each load reconciles, use `../scripts/load_sequence_contract.py` to
evaluate the ordered plan. If any load remains, tell the user which load just
completed, report `completed/total`, list the remaining loads by business
effect, state that the original prompt is not yet complete, and ask whether to
continue with the next named load. A user response to continue authorizes only
preparation of that next load; it never replaces its immutable preview or the
approval workflow owned by `core.data-loader`. Do not prepare the next load
after a failed or uncertain result, and never report the overall prompt complete
until every planned load has independently reconciled.

## QA-Facing Preview and Effect Contract

An executable mutation reaches approval only after one complete business-facing
summary has been produced. The summary must show:

- operation label and plain-language effect;
- environment, Legislative Data Group, effective context, and every selected
  parent or child by business label;
- user-supplied values, reused current-operation values, and disclosed defaults
  or derived business values, without showing internal IDs, source keys, opaque
  links, semantic implementation codes, or registered-object identifiers;
- current values and requested values for lifecycle changes, including the
  physical slice or new effective boundary when applicable;
- expected business-record count and submitted loader-row count, with the
  discriminator breakdown when an archive contains more than one row;
- duplicate, target, timeline, child-count, schema, and live-LOV checks relevant
  to the selected profile;
- operation-specific restrictions, permanence or effective-dating warnings,
  expected reconciliation result, archive member, and SHA-256; and
- a direct immediate next step stating that no write has occurred and how to
  approve the exact immutable preview through the governed handoff.

Use the following effect language and counts. A loader row is an instruction;
an effective-dated Update can create a new physical slice even though one MERGE
row is submitted.

The table below is the released proof baseline. A later contribution
may add or broaden a profile only after its exact controlled runtime proof,
authoritative read-back, task-local contract, and regression coverage are all
complete. For metadata-driven Parent and Range profiles, a new exact tenant
value or a new combination of fields already proved writable by the current
live template, current resolvers or declared typed-input semantics, dependency
checks, and read-back mappings is not a new profile and does not require its own
Cartesian runtime proof. Parent and Range Update additionally require the
proved later-slice lifecycle, terminal open-ended timeline, stable key, and
complete sibling/history preservation contract. Range Delete requires exact
target addressing and the corresponding non-target preservation fingerprint.
A genuinely new lifecycle effect, addressing strategy, effective-dated Parent
Name change, parent/LDG/type identity change, or field lacking that evidence is
a profile broadening and remains frozen.

| Profile | Operation effect shown to the user | Expected business records affected | Submitted loader rows |
|---|---|---:|---:|
| CVD-HDL04 Parent Create | Create one new open-ended Calculation Value Definition | 1 new parent | 1 parent MERGE |
| CVD-HDL10 Parent plus Range Item Create | Create one new open-ended parent and all requested validated same-start Range Items | 1 new parent plus N requested children | 1 parent MERGE plus N child MERGE rows |
| CVD-HDL05 Range Item Create | Create one new open-ended Range Item under the selected unchanged parent | 1 new child | 1 child MERGE |
| CVD-HDL11 Range Item Override Create | Create one new open-ended Range Item Override while preserving the selected parent, every pre-existing Range Item, and every unrelated child family | 1 new independent-root override | 1 root MERGE |
| CVD-HDL12 Range Item Override Update | Retain the selected override's mapped prior state through the day before the boundary and create one new open-ended slice with the requested metadata-validated bound/result delta while preserving Calculation Type, parent, LDG, omitted fields, siblings, and unrelated children | 1 logical override with 2 resulting effective slices | 1 root MERGE |
| CVD-HDL13 Range Item Override Correct | Correct the requested metadata-validated bound/result delta on the selected existing physical override slice in place; retain its dates, Calculation Type, parent, LDG, omitted fields, other history, siblings, and unrelated children, and create no new slice | 1 existing override slice corrected | 1 root MERGE |
| CVD-RBO18 Allowed Override Create | Create one Allowed Override under the selected unchanged parent | 1 new child | 1 child MERGE routed as POST |
| CVD-RBO21 Override Usage Create | Create one Override Usage under the selected unchanged Allowed Override | 1 new grandchild | 1 grandchild MERGE routed as POST |
| CVD-RBO22 Allowed Override Correct | Correct the requested metadata-validated business-field delta on one exact selected physical slice in place; retain its item key/dates, omitted fields, other timeline slices, and nested Override Usages, and create no new slice | 1 existing child slice corrected | 1 child MERGE routed as PATCH |
| CVD-RBO28 Allowed Override Update | Submit the requested metadata-validated business-field delta at one explicit later boundary on an exact terminal open-ended target; retain its item key, omitted fields, parent, siblings, and nested usages. Reconcile and report whether Fusion exposes the new state only from the boundary or across logical history; do not require one physical-slice pattern. | 1 logical child updated; observed scope reported as `boundary_only` or `logical_history` | 1 child MERGE routed as PATCH |
| CVD-RBO24 Allowed Override End Date | Keep the selected exact open-ended Allowed Override active through the inclusive requested end date, then make it inactive; retain its prior history, nested usages through the boundary, and configuration, and do not delete it | 1 selected existing child slice end-dated; prior slices and nested usages preserved | 1 child MERGE routed as PATCH |
| CVD-RBO25 Allowed Override Delete | Permanently remove through DELETE_CHANGES for the exact selected Allowed Override physical row; disclose that Fusion controls whether the effect is slice-only, logical-history-wide, or includes nested usages, and report the observed scope for QA; this is not End Date | 1 selected child target; observed history/usage effect reported | 1 child DELETE |
| CVD-RBO26 Override Usage Correct | Correct the requested metadata-validated business-field delta on the selected existing Override Usage in place; retain its seven-field item key, physical dates, omitted fields, and ancestors | 1 existing grandchild slice corrected | 1 grandchild MERGE routed as PATCH |
| CVD-RBO27 Override Usage Update | Retain every earlier slice and prior business state through the day before the boundary, then create one new open-ended usage slice with the requested metadata-validated business state while preserving the seven-field item key, omitted fields, ancestors, siblings, and applicable-date usage count | 1 logical grandchild with its existing history plus 1 new effective slice | 1 grandchild MERGE routed as PATCH |
| CVD-RBO32 Override Usage End Date | Keep the selected exact terminal open-ended Override Usage active through the inclusive requested end date, then make it inactive while preserving its seven-field identity, prior timeline, ancestors, siblings, omitted state, and unrelated collections; do not delete it | 1 selected existing grandchild slice end-dated | 1 grandchild MERGE routed as PATCH |
| CVD-RBO34 Override Usage Delete | Permanently remove every date-effective record for one exact selected Override Usage while preserving its parent, owning Allowed Override, sibling usages, and unrelated collections; this is not End Date | 1 logical grandchild history removed | 1 grandchild DELETE |
| CVD-RBO33 Range Item and Range Item Override End Date | Keep the selected exact terminal open-ended RangeItems target active through the inclusive requested end date, then make it inactive while preserving its Calculation Type, result values, physical identity, parent, prior timeline, siblings, Allowed Overrides/Usages, omitted state, and unrelated collections; do not delete it | 1 selected existing child slice end-dated | 1 child MERGE routed as PATCH |
| CVD-RBO31 Parent End Date | Keep the selected exact open-ended Calculation Value Definition active through the inclusive requested end date, then make it inactive while preserving its configuration, prior timeline, child topology through the boundary, and surrounding parents; do not delete it | 1 selected existing parent slice end-dated | 1 root MERGE routed as PATCH |
| CVD-RBO23 Value Definition Group Create | Create one new non-date-effective Value Definition Group in the selected LDG; do not create a Calculation Value Definition in the same operation | 1 new group | 1 root MERGE routed as POST |
| CVD-RBO30 Value Definition Group Name Edit | Change only the Name of one exact non-date-effective Value Definition Group; preserve Base Name, LDG, identity, and every existing reference | 1 existing group renamed | 1 root MERGE routed as PATCH |
| CVD-RBO29 Value Definition Group Delete | Permanently remove one exact non-date-effective Value Definition Group only after proving that no Calculation Value Definition references it; this is not End Date | 1 existing group removed | 1 root DELETE |
| CVD-HDL07A Parent Correct | Correct the requested live-template-supported business fields in the selected physical slice in place; retain immutable identity, start/end dates, children, and unrelated slices and create no new slice | 1 existing parent slice corrected | 1 parent MERGE |
| CVD-HDL07D Parent Correct with Name Change | Correct Name and any other live-template-supported requested fields in the selected physical slice in place using a fresh machine-only identity; retain Base Name, LDG, dates, children, and unrelated slices and create no new slice | 1 existing parent slice corrected | 1 parent MERGE |
| CVD-HDL07B Parent Update | Retain the prior mapped business state through the day before the boundary and create one new open-ended slice on the boundary with the requested runtime-validated changed-field delta, while preserving Base Name, LDG, omitted fields, children, and historical slices. Name is eligible in the delta; reconciliation records whether Fusion exposes the requested Name from the boundary or across logical history. | 1 logical parent with one additional effective slice | 1 parent MERGE |
| CVD-HDL07C Parent Delete | Permanently remove the selected childless, single-slice parent; this is not End Date | 1 parent removed | 1 parent DELETE |
| CVD-HDL09A Range Item Correct | Correct the requested metadata-validated bound/result fields in the selected physical child slice in place; retain physical dates, parent, LDG, Calculation Type, omitted fields, siblings, and unrelated children | 1 existing child slice corrected | 1 child MERGE |
| CVD-HDL09B Range Item Update | Retain the prior mapped business state through the day before the boundary and create a new open-ended child slice with the requested metadata-validated bound/result delta | 1 logical child with 2 resulting effective slices | 1 child MERGE |
| CVD-HDL09D Range Item Delete | Permanently remove through Delete for the exact selected Range Item physical row; disclose that Fusion controls whether the effect is slice-only or logical-history-wide, retain the parent and unrelated logical Range Items in observation scope, and report the observed result for QA; this is not End Date | 1 selected child target; observed timeline effect reported | 1 child DELETE |

`Create` adds the records listed above. `Correct` changes only the resolved
requested field delta inside the selected existing physical slice and preserves
its dates, children, immutable identity, and unrelated slices. `Update`
preserves history and creates the stated effective split at the explicit later
boundary. `End Date` keeps the exact eligible row active through the stated
inclusive boundary and does not delete it. `Delete` permanently removes the exact eligible target described in
the preview; it must never be presented as an end date or silently substituted
for one. If the effect or count cannot be stated exactly, the operation is not
ready for approval.

## Registered Value Definition Group Mutation Handoff

For CVD-RBO23 Create, return an operation plan containing:

- environment alias and exact selected LDG business name without credentials;
- user-supplied group Name and Base Name, with the internally resolved LDG and
  registration IDs omitted from the user-facing preview;
- current finder-resolved proof that `payrollValueDefinitionGroups` is a flat,
  non-date-effective ADF REST registered root using the live
  `payrollValueDefinitionGroups.dat` template;
- complete scoped pagination proving zero exact Name+BaseName+LDG match and zero
  Name-only or BaseName-only collision;
- exactly one root MERGE routed as POST with ordered fields BaseName,
  LegislativeDataGroupId, Name, and RestAction, validated through
  `../scripts/value_definition_group_contract.py`;
- the expected business effect of one new group, one submitted loader row, the
  exact scoped REST reconciliation, archive SHA-256, idempotency key, and expiry;
- a statement that no write has occurred and separate confirmation is required;
  and
- after terminal exact reconciliation only, an immediate offer to prepare a
  separate parent Create using the verified group. That second operation must
  refresh its lookups and receive its own preview and approval.

One exact pre-existing group is `ALREADY_EXISTS`: submit no row and offer it for
the separate parent operation. A partial/multiple collision is `CONFLICT`.
Unknown outcomes are reconciled before any new archive; a prior archive is
never replayed.

For CVD-RBO30 Name Edit, return a separate operation plan containing:

- environment alias plus exact selected LDG, current Name, Base Name, and
  requested Name without credentials or IDs;
- complete fresh lookup proof of exactly one current target, zero other
  requested-name matches, and a complete current reference fingerprint;
- current finder-resolved proof that the flat non-date-effective registration
  exposes the ordered Edit fields ValueGroupId, Name, and RestAction with Name
  writable;
- exactly one root MERGE row containing only the internally resolved
  ValueGroupId, requested Name, and RestAction PATCH, validated through
  `../scripts/value_definition_group_contract.py`;
- the immutable archive SHA-256, expected one-group/one-row effect, exact
  requested/former-name and preservation reconciliation plan, and separate
  approval requirement; and
- a statement that no write has occurred. After dispatch, mark success only for
  one loaded/zero failed row, one exact requested-name target, zero former-name
  targets, stable ValueGroupId/BaseName/LDG, and unchanged reference fingerprint.

An unchanged requested Name is `NO_OP`; a proposed-name collision is `CONFLICT`.
Existing references are preserved and do not block Name Edit. Correct, End Date,
and edits to fields other than Name remain frozen.

For CVD-RBO29 Delete, return a separate operation plan containing:

- environment alias plus the exact selected LDG, Name, and Base Name without credentials or IDs;
- complete fresh lookup proof of exactly one group and zero referencing Calculation Value Definitions;
- current finder-resolved proof that the flat non-date-effective registration exposes DELETE with ordered keys ValueGroupId and RestAction;
- explicit disclosure that this permanently removes the selected group and is not End Date;
- exactly one root DELETE row containing only the internally resolved ValueGroupId and RestAction DELETE, validated through `../scripts/value_definition_group_contract.py`;
- the immutable archive SHA-256, expected one-row effect, target-absence and zero-reference reconciliation plan, and separate destructive approval requirement; and
- a statement that no write has occurred. After dispatch, mark success only for one loaded/zero failed row plus complete target absence and zero references.

## Native HDL Mutation Handoff

For CVD-HDL04, return an operation plan containing:

- environment alias and resource path without credentials;
- operation and support status;
- proof that Calculation Type and every applicable Unit of Measure are exact
  current tenant LOV matches, including customer-defined labels and non-Money
  units when selected;
- the resolved `parentPayloadShape`, including semantic type,
  required/optional/forbidden fields, resolver lineage, current template
  fingerprint, exact authored field set, and readable mapping for every
  conditional field;
- effective start date and the open-ended native HDL create profile;
- native business object, `ValueDefinition.dat` filename, `ValueDefinition`
  discriminator, six fixed business fields, only the resolved conditional
  fields, and one parent row;
- proof that the DAT contains LegislativeDataGroupName, ValueGroupName, and
  CalculationTypeName and omits their surrogate IDs and LegislationCode;
- resolved business labels in both preview and DAT, with IDs retained only as
  internal read evidence;
- resolved references with source resolver and retrieval time;
- expected exact read-back for every authored conditional field;
- expected business effect and date-effective warning where applicable;
- archive SHA-256, idempotency key, reconciliation lookup, and expiry;
- a statement that no write has occurred and separate confirmation is required.

For CVD-HDL05, return the same environment, immutable hash, confirmation, and
reconciliation controls plus the exact parent and LDG labels; child Effective
Start Date and bounds; the resolved `rangeItemResultShape`, `authoredRangeItemFields`,
and `rangeItemReadbackMappings`; duplicate/overlap evidence under the resolved bound
semantics; `ValueDefinition`/`RangeItem` schema fields; preflight sibling and
unrelated-child fingerprints; zero parent rows; and one requested child row.
Existing siblings are not blockers. Never expose or author parent or child IDs.

For CVD-HDL11, return the same controls plus the exact parent and LDG labels,
explicit Effective Start Date, From, To, exact current tenant Calculation Type
and applicable Unit of Measure, every input required by the resolved result
shape, parent-range compatibility, complete preservation fingerprints for all
existing Range Items and unrelated child families, zero lower-bound matches,
and zero type-comparable interval overlaps.
Delivered and customer-defined labels are equally eligible when their live
LOV rows and semantic payload shape resolve. Show one `RangeItemOverride.dat`
member, the fixed business keys and resolved result fields in current live
template order, one independent root `MERGE`, `SET PURGE_FUTURE_CHANGES Y`,
archive SHA-256, and the preservation fingerprints. Reconciliation requires
loader detail with one loaded and zero failed rows and one complete expanded
parent GET proving the unchanged parent, every pre-existing Range Item and
unrelated child, Range Item count `N -> N+1`, exactly one requested open-ended
row, every authored `Value1`/`Value2`/`Value3`
mapped type-aware to `RangeValueA`/`RangeValueB`/`RangeValueC`, every additional
authored result field matched through its predeclared expanded-read attribute,
and unchanged fingerprints for every other child collection. If any authored field has no readable
current mapping, the result shape is unresolved and cannot reach preview.

For CVD-HDL12, return the same operation-bound lifecycle controls plus the
selected parent and LDG labels; pre-change target bounds and physical range;
retained calculation type; current mapped bound/result state and requested delta;
`rangeItemOverrideUpdatePayloadShape`, `changedRangeItemFields`, and
`rangeItemReadbackMappings`; explicit later boundary; proof of one exact selected
terminal open-ended target, complete timeline, no future target slice, and an
unoccupied boundary; current live `RangeItemOverride.dat` schema; `SET
PURGE_FUTURE_CHANGES N`; one independent-root `MERGE`; archive SHA-256; and
target, timeline, sibling, and unrelated-child fingerprints. Show no IDs. Bind
approval to the operation, environment, archive hash, selected pre-change target,
fingerprints, resolved bound/result shape, and boundary. Immediately before dispatch,
rehash the archive and repeat the exact expanded-parent target/timeline reads.
Reconciliation requires one loaded and zero failed row plus complete
expanded-parent reads immediately before, on, and after the boundary, proving
  the old mapped state through the day before, one new open-ended slice
  from the boundary with every changed bound/result field matched through
  `rangeItemReadbackMappings`, retained type/parent/LDG and omitted fields, and
  unchanged sibling/unrelated-child fingerprints. This Update profile does not
  act as Correct, End Date, Delete, or a parent-, LDG-, type-, or
  addressing-changing edit.

For CVD-HDL13, return the same operation-bound lifecycle controls plus the
selected parent and LDG labels; pre-change target bounds and retained physical
range; retained Calculation Type; current mapped bound/result state and the
requested in-place delta; `rangeItemOverrideCorrectionShape`,
`changedRangeItemFields`, `authoredRangeItemFields`, and
`rangeItemReadbackMappings`; proof of one exact selected physical slice; the
current live `RangeItemOverride.dat` schema; `SET PURGE_FUTURE_CHANGES N`; one
independent-root `MERGE`; archive SHA-256; and target, timeline, sibling, and
unrelated-child fingerprints. Show no IDs and request no new effective
boundary. Bind approval to the operation, environment, archive hash, selected
pre-change target and retained dates, fingerprints, and resolved bound/result
shape. Immediately before dispatch, rehash the archive and repeat the exact
expanded-parent target reads. Reconciliation requires one loaded and zero
failed row plus complete expanded-parent reads at the retained start and a
later in-range date, proving the same one physical slice, every corrected
bound/result field through `rangeItemReadbackMappings`, unchanged physical
dates/type/parent/LDG and omitted fields, no new future slice, and unchanged
sibling/unrelated-child fingerprints. End Date, Delete, and identity- or
addressing-changing edits remain frozen.

For CVD-RBO18, return the environment and governed lifecycle controls plus the
parent and LDG business labels, selected Override Type label, Prompt, exact
parent physical range, zero active duplicate proof, current registered hierarchy
fingerprint, and one `payrollCalculationValueDefinitions.dat` member. Show one
AllowedOverrides POST row with ISO dates and route-owned `effectiveOf`, but keep
all runtime IDs machine-only. Bind approval to the exact ZIP SHA-256, target
fingerprint, duplicate receipt, and registration fingerprint. Reconciliation
requires one loaded and zero failed row plus one complete expanded parent GET
showing exactly one requested child.

For CVD-RBO21, return the same controls plus the parent, Allowed Override,
Calculation Card, Calculation Component, and LDG business labels, the selected
Allowed Override physical range, zero exact usage duplicate proof, and the
complete three-level registration fingerprint. If Value Set is omitted and
optional, show the base OverrideUsages POST row and say that no Value Set will
be assigned. If supplied or mandatory, also show its business meaning and exact
Code, the current writable-field and TABLE-lookup receipts, and one POST row
containing `ValueSetCode` at its live-template position. Never show or author
`ValueSetId`, and never silently remove a requested Value Set. Keep every runtime
ID machine-only. Bind approval to the ZIP, target, duplicate, registration, and
complete ValueSetCode field-contract/row-shape fingerprint for either the base
or conditional row.
Reconciliation requires one loaded and zero failed row plus one complete
expanded parent GET proving the unchanged ancestors and exactly one requested
nested usage, including exact ValueSetCode equality when it was authored or
explicit ValueSetCode absence when the optional field was omitted.

For CVD-RBO26, return the same environment, hash, confirmation, and
single-submission controls plus the parent, Allowed Override, selected usage,
LDG, retained usage range, and current/requested values for every changed field
by business labels. Include complete expanded-parent and exact-usage receipts,
`overrideUsageMutationShape`, field-specific resolver/dependency/collision
receipts, the seven-field pre-change item-key receipt, read-back mappings,
target fingerprint, and registration fingerprint containing the exact
OverrideUsages PatchUrl. Show one `payrollCalculationValueDefinitions.dat`
member and one metadata-resolved OverrideUsages `MERGE` routed as `PATCH`, with
exact correction `effectiveOf`. Keep all key values and runtime IDs machine-only.
Reconciliation requires one loaded and zero failed row plus complete reads
proving the same physical usage/dates, every requested mapped field equal, and
all omitted fields/ancestors/siblings/unrelated collections unchanged.

For CVD-RBO27, return those same controls plus the explicit later boundary and
complete timeline receipt identifying one exact terminal open-ended slice, no
future slice, and unchanged earlier-slice fingerprints. Show current/requested
values for every changed field, retain omitted business state, usage identity,
ancestors, siblings, and usage count, and show one metadata-resolved
OverrideUsages `MERGE` routed as `PATCH` with exact `RangeMode=UPDATE`
effectiveOf. Keep the seven pre-change item-key values and runtime IDs
machine-only. Reconciliation requires one loaded and zero failed row, every
earlier slice unchanged, the prior mapped state through the day before the
boundary, one new open-ended slice with every requested mapped value from the
boundary, agreement between expanded-parent/exact-usage reads, and no unrelated
change.

For CVD-RBO32, return the same environment, hash, confirmation, and
single-submission controls plus the parent, Allowed Override, selected Override
Usage, LDG, retained open-ended usage range, explicit inclusive end date,
complete usage timeline, seven-field current item-key receipt, hierarchy and
unrelated-collection fingerprints, and current registration fingerprint
containing the exact OverrideUsages PatchUrl. Show one
`payrollCalculationValueDefinitions.dat` member and one routing-only
OverrideUsages `MERGE` routed as `PATCH` with exact
`RangeMode=END_DATE` effectiveOf. Show no runtime IDs and no business payload
field. Reconciliation requires one loaded and zero failed row plus complete
independent reads proving the selected physical usage on the inclusive boundary,
the expected prior-day count from `Override Usage End Date readback` in
ora_reference_lookups.md, absence on the following day, exact EffectiveEndDate
equality, no new usage
slice, and unchanged prior timeline, ancestors, siblings, omitted state, and
unrelated collections. Do not describe this as Delete or call Product REST.

For CVD-RBO34, return the same environment, hash, confirmation, and
single-submission controls plus the parent, owning Allowed Override, selected
Override Usage, complete logical timeline and pagination receipts, seven-field
current item-key receipt, sibling/unrelated-collection fingerprints, and current
registration fingerprint. The preview must state that all date-effective
records for the selected usage will be permanently removed. Show one
`payrollCalculationValueDefinitions.dat` member and one routing-only
`DELETE|OverrideUsages` row with exact `RangeMode=ZAP`; show no business payload
field or runtime ID. Reconciliation requires one loaded and zero failed row,
zero matching nested rows, zero exact-ID physical history, and unchanged parent,
owner, siblings, and unrelated collections. Do not describe this as End Date or
call Product REST.

For CVD-RBO33, return the same environment, hash, confirmation, and
single-submission controls plus the parent/LDG labels, selected Range Item by
business bounds and physical start, retained open-ended range, explicit
inclusive end date, complete timeline, sibling and unrelated-child fingerprints,
expanded Allowed Override/Usage preservation evidence, and current registration
fingerprint containing the exact RangeItems PatchUrl. Show one
`payrollCalculationValueDefinitions.dat` member and one routing-only RangeItems
`MERGE` routed as `PATCH` with exact `RangeMode=END_DATE` effectiveOf. Show no
runtime IDs and no business payload field. Reconciliation requires one loaded
and zero failed row plus complete independent reads proving the selected
physical Range Item through the inclusive boundary, absence the following day,
exact EffectiveEndDate equality, no new slice, and unchanged parent, prior
timeline, siblings, Allowed Overrides/Usages, omitted state, and unrelated
collections. Do not describe this as Delete or call Product REST.

For CVD-RBO22, return the same environment, hash, confirmation, and
single-submission controls plus the parent/LDG labels, selected Allowed Override,
retained physical range, current/requested values for every changed field,
`allowedOverrideCorrectionShape`, field-specific resolver/dependency/collision
receipts, read-back mappings, complete timeline/nested-usage preservation
fingerprints, pagination receipt, target fingerprint, and registration
fingerprint including the AllowedOverrides PatchUrl. Show one
`payrollCalculationValueDefinitions.dat` member and one metadata-resolved
AllowedOverrides `MERGE` routed as `PATCH`, with exact correction `effectiveOf`.
Keep runtime IDs machine-only. Reconciliation requires one loaded and zero
failed row plus a complete expanded-parent read proving the same physical
row/dates, every requested mapped value, and every omitted field, retained
timeline slice, nested usage, ancestor, sibling, and unrelated child unchanged.

For CVD-RBO28, return the same controls plus the parent/LDG labels, selected
Allowed Override, retained physical range, explicit later boundary,
current/requested values for every changed field, `allowedOverrideUpdateShape`,
field-specific resolver/dependency/collision receipts, read-back mappings,
complete timeline/nested-usage fingerprints, target fingerprint, and current
registration fingerprint including the AllowedOverrides PatchUrl. Show one
`payrollCalculationValueDefinitions.dat` member and one metadata-resolved
AllowedOverrides `MERGE` routed as `PATCH` with exact `RangeMode=UPDATE`
effectiveOf. Preview that Fusion may apply the requested field from the boundary
only or across logical history. Reconciliation requires one loaded and zero
failed row, the requested mapped state on the boundary, unchanged omitted and
surrounding state, and a reported `allowedOverrideUpdateScope` of
`boundary_only` or `logical_history`; neither observed scope is a skill-side
failure.

For CVD-RBO24, return the same environment, hash, confirmation, and
single-submission controls plus the parent and LDG business labels; selected
Allowed Override Prompt and Override Type; retained physical start and current
open-ended end; inclusive requested end date; zero nested usages; complete
pagination and single-slice timeline receipts; current target fingerprint; and
current registration fingerprint including the AllowedOverrides PatchUrl. Show
one `payrollCalculationValueDefinitions.dat` member and one AllowedOverrides
`MERGE` routed as `PATCH`, with exact `RangeMode=END_DATE` effectiveOf. Keep
every runtime ID machine-only. Reconciliation requires one loaded and zero
failed row; exact target presence before and on the inclusive boundary; target
absence on the following day; unchanged parent, siblings, and unrelated child
collections; and no new physical slice. Do not describe this as Delete.

For CVD-RBO25, return the same controls plus the parent and LDG business labels;
selected Allowed Override Prompt, Override Type, and physical range; complete
nested-usage topology, pagination, and timeline receipts; explicit permanent
and potentially broader product-managed removal disclosure; current target fingerprint; and current
registration fingerprint including the AllowedOverrides PatchUrl. Show one
`payrollCalculationValueDefinitions.dat` member and one AllowedOverrides
`DELETE` with exact `RangeMode=DELETE_CHANGES` effectiveOf starting at the
selected physical slice start. Keep every runtime ID machine-only.
Reconciliation requires one loaded and zero failed row; complete reads at the
former start and later timeline samples; and unchanged parent, non-target
siblings, and unrelated child collections. Record `allowedOverrideDeleteScope`
and the observed nested-usage result for QA. Do not treat slice-only,
logical-history, nested-usage cascade, or retained-target behavior as a task-local
success gate, and do not describe this as End Date.

For CVD-HDL10, return the same controls plus the full parent business preview;
the resolved `parentPayloadShape`; every requested same-start Range Item with its
bounds, `rangeItemResultShape`, `authoredRangeItemFields`, and
`rangeItemReadbackMappings`; zero-parent duplicate proof; within-batch
duplicate/overlap receipt; both validated template sections; one parent row; and
the exact requested child-row count. Use the exact CVD-HDL10
profile in this resource and bind approval to the exact archive SHA-256 and both
resolved shapes. Reconciliation must use one complete expanded parent GET and
prove the exact parent and all requested Range Items with every mapped value. Any
unexpected child is an outcome mismatch, not a preflight type/value allowlist.

For CVD-HDL09A, return the same operation-bound lifecycle controls plus a
business-facing preview containing the CVD-HDL09S-selected parent and LDG
  labels, item physical start/end dates, pre-change bounds, current mapped
  bound/result state, requested `changedRangeItemFields`, derived `authoredRangeItemFields`,
`rangeItemReadbackMappings`, `SET
PURGE_FUTURE_CHANGES N`, zero parent rows, one `RangeItem` `MERGE`, archive
SHA-256, and target/sibling fingerprints. Bind approval to the operation ID,
environment, archive hash, selected target, and resolved result shape.
Immediately before dispatch, rehash the archive and repeat the exact expanded
  parent GET and target selection; any pre-change address, date, current value,
shape, hash, or fingerprint change invalidates approval. Reconciliation requires
one successfully loaded Range Item with zero failed rows and complete expanded
parent GETs at the selected slice start, its end when finite, and the immediately
adjacent dates before and after each representable boundary. Prove the selected
  physical range did not split or move, every authored mapped bound/result
match, adjacent history remains unchanged, and siblings and unrelated child
collections retain their fingerprints. Keep every surrogate ID in machine
evidence.

For CVD-HDL09B, return the same operation-bound lifecycle controls plus a
business-facing preview containing the CVD-HDL09S-selected parent and LDG
  labels, current item physical range, pre-change bounds, current mapped
  bound/result state, explicit later update boundary, requested `changedRangeItemFields`,
derived `authoredRangeItemFields`, `rangeItemReadbackMappings`, `SET PURGE_FUTURE_CHANGES N`, zero parent rows, one
`RangeItem` `MERGE`, archive SHA-256, and target/timeline/sibling fingerprints.
Bind approval to the operation ID, environment, archive hash, selected target,
resolved result shape, and update boundary. Immediately before dispatch, rehash
the archive and repeat the exact expanded parent GET and target selection; any
target, boundary, result shape, hash, or fingerprint change invalidates
approval. Reconciliation requires one successfully loaded Range Item with zero
failed rows and complete expanded parent GETs on the day before the boundary,
the boundary, and the following day. The old slice must retain its prior mapped
  business state and end the day before the boundary; the new slice must start on
  the boundary, remain open-ended, retain its parent/LDG/type identity, show every
  requested mapped bound/result on both post-boundary reads, and preserve siblings, unrelated
children, and earlier history. Keep every surrogate ID in machine evidence.

For CVD-HDL09D, return the same operation-bound lifecycle controls plus the
selected Range Item business values and complete physical identity; the complete
logical timeline and physical-slice count; the resolved exact selected-row DELETE
key; preflight parent, other-logical-Range-Item, and unrelated-child fingerprints; one child `DELETE`;
archive SHA-256; and target fingerprint. Reconciliation must prove the exact
selected timeline after Fusion processing while the parent, every other logical
Range Item, and every unrelated child collection remains observable against its
preflight fingerprint. Record `rangeItemDeleteScope` and report the exact
remaining/removed target slices for QA. A particular calculation type, result
slot, sole-child count, empty unrelated collection, or multi-slice target is not
an eligibility or success condition.

For CVD-HDL07A, return the same environment and lifecycle controls plus the
operation-bound CVD-HDL07S business target, unchanged physical range and
immutable identity, requested post-correction state, resolved actual delta,
correctionPayloadShape, changedParentFields, changedParentReadbackMappings,
retained child/timeline fingerprint, exact `ValueDefinition` schema, `SET
PURGE_FUTURE_CHANGES N`, one parent `MERGE`, archive SHA-256, and
selected-target fingerprint. Before dispatch,
rehash the archive and refresh the exact target; any mismatch invalidates
approval. Reconciliation requires exact expanded parent reads for the selected
slice and complete comparison of every changed field, unchanged field, child,
and unrelated slice. Keep every surrogate ID in machine evidence.

For CVD-HDL07D, return the same operation-bound controls when Name is included
in the requested delta, plus the current and corrected Name, unchanged Base
Name/LDG/physical range, retained children and unrelated-slice fingerprint,
complete proposed-Name collision scan, correctionPayloadShape, exact live
`ValueDefinition` schema, `SET PURGE_FUTURE_CHANGES N`, one parent `MERGE`,
archive SHA-256, and selected-target fingerprint. Resolve
`ValueDefnId` freshly from the exact target and keep it machine-only even though
the DAT uses it to preserve identity while `ValueDefinitionName` changes.
Reconciliation requires exact expanded parent reads for the retained slice,
proving the same ID/range/immutable identity, every requested changed field,
unchanged children and unrelated slices. Parent Update may use the same fresh-ID
addressing pattern when Name participates in its effective-dated delta.

For CVD-HDL07B, return the same operation-bound target and lifecycle controls
plus authoritative environment classification; the exact terminal open-ended
slice and complete timeline with no future slice; the explicit later unoccupied
boundary; requested post-update state; resolved nonempty delta;
`updatePayloadShape`; `changedParentFields`; `changedParentReadbackMappings`;
stable Base Name, LDG, existing slice starts and pre-existing historical
boundaries, plus the expected terminal-slice closure; retained child and
historical-slice fingerprint; exact `ValueDefinition` schema; `SET
PURGE_FUTURE_CHANGES N`; one parent `MERGE`; archive SHA-256; and target
fingerprint. When Name changes, also return the current and requested Name,
complete proposed-Name collision scan, and a freshly resolved machine-only
ValueDefnId used for DAT addressing. Include the possible historical Name effect
in the business preview before the existing execution approval. Build and validate
the actual DAT with ../scripts/parent_update_contract.py using the current ordered
template fields, validated changed/supporting fields, and native date serialization.
Supply the selected parent's exact retained LDG business name as `ldg_name`.
The helper must author `LegislativeDataGroupName` even when a Name change uses
`ValueDefnId`: native HDL still needs that scope to resolve business references
such as `ValueGroupName`. This derived identity context is not an editable delta
or caller-supplied supporting field. Require live-template membership and reject
an LDG-less rename DAT before archive preparation.
Use its name_scope_disclosure function for the Name-change preview. The helper
performs no discovery, authorization, archive creation, or external call.
Before dispatch, rehash the archive and
refresh the target, timeline, boundary, delta, dependencies, children, and
history. Reconciliation must prove the closed prior slice, one new open-ended
slice with every requested mapped value on and after the boundary, and unchanged
omitted fields, children, historical slices, and unrelated collections. For a
Name change, read by the operation-local ValueDefnId before, on, and after the
boundary and record `nameApplicationScope`. A verified logical-history result
remains available to QA and must carry a warning that the rename also affected
earlier versions; do not describe it as boundary-only. An inconsistent or incomplete
result remains unverified. Use the helper's reconciliation on parent-only
snapshots and the complete parent timeline, deriving collection exclusions from
the governed `resource_describe` receipt rather than a caller-provided field list.
Validate child timelines independently through `preserved_before` and
`preserved_after`, and cross-check every expanded collection against the matching
timeline projected at its actual request date, as specified in
ora_reference_lookups.md. Missing or contradictory evidence cannot yield Updated.
A scheduled child transition in as-of
expansions is not itself a preservation failure; an actual child timeline change
is. Keep unrelated preservation checks. Environment classification feeds
central authorization; it is not a task-local production/nonproduction
eligibility gate.

For CVD-HDL07C, return the same operation-bound target and lifecycle controls
plus complete timeline provenance, proof of exactly one physical slice and zero
children, the exact complete physical range, one parent `DELETE`, archive
SHA-256, and a target-and-timeline fingerprint. Before dispatch, rehash the
archive and refresh both the target and timeline. Reconciliation requires one
successful loader Delete row and complete exact Name-and-LDG absence reads at
the former start date, following day, and a later date.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CVD.CHECK_RELEASE | decision | 2 | design_enforcement | supported->CVD.VALIDATE_INPUT;unsupported->CVD.RELEASE_BLOCKED;blocked->CVD.RELEASE_BLOCKED | CVD.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later calculation design rules |
| CVD.ENFORCE_DESIGN | decision | 7 | design_enforcement | compliant->CVD.EXECUTION_GATE;noncompliant->CVD.HANDLE_ERROR | CVD.APPLY_DEFAULTS | stop | Dependencies, references, and defaults are ready for review |

## Minimum Release Enforcement Source

- Developer instruction: all Calculation Cards and Calculation Values tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
