# PJC Value Set Reference Lookups

Sources: reviewed PJC design v0.2, sections 5–7 and 9;
the prior PJC UI/REST investigation; and the referenced Apps Common Value Sets
contract. Use the common capability for reads, not a PJC transport implementation.
The inspected export is not a complete inventory or proof of seeded protection.
The developer confirmed the recorded module table as the reviewed local PJC
reference. Current Fusion reads remain authoritative for actual configuration.
The developer-directed 2026-10-26 UI inspection in ora_input_validation.md
corroborates existing parent selection/display and the tested TABLE metadata;
it does not establish a new live API resolver, same-package parent ordering or
consuming-usage attribute metadata. The developer explicitly restricted this
skill to Project Costing value sets on 2026-10-28 and excluded COA qualifier
authoring. The design gate owns that scope boundary; it does not require a
COA metadata resolver for ordinary PJC preparation. Do not substitute browser
navigation for a declared lookup contract.
Native artifact handoff follows
[Task Hook](../../../../../../core/data-loader/task-hook/SKILL.md)
and [task export](../../../../../../shared/setup-export/task-level-export/SKILL.md#after-download).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJC.VS.REFERENCES | step | 20 | reference_lookup | resolved->PJC.VS.DEPENDENCIES;issues->PJC.VS.ERROR | PJC.VS.INPUT | stop | Evaluate only applicable resolvers in the order below; export-only requests need no value-set lookup |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_pjc_module | New definition ownership or existing-set scope verification | Customer business-area name or known module key; selected environment; reviewed PJC business-area/module-key/type associations below; exact existing-set owner when applicable | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes through core.fusion-api.rest-api-client BOSS route with boss_scope; use the verified module-schema and paging contract below | moduleGUID on the verified target response, moduleName, userModuleName, moduleType and moduleKey; retain the response schema and evidence reference | Complete relevant paging, then match the exact business name against moduleName or userModuleName, or a supplied exact moduleKey. Restrict the match to the reviewed PJC module key/type; generic names such as Accounting are not globally unique. For existing sets require agreement with the owner returned by find_pjc_value_set. Never use historical IDs as target defaults | Returned moduleGUID to native FSM ModuleId for the verified response schema; business area, module key/type and target-bound evidence. A target exposing documented moduleId needs its own schema/mapping confirmation before use | No match, ambiguity, schema mismatch, incomplete pages or conflicting owner evidence holds preparation. Ask for business clarification rather than an ID. Do not use alternativeId or BOSS $id as the native owner, add unreviewed PJC modules merely because they appear in taxonomy, or create setup to probe an ID |
| find_pjc_value_set | Review, new-code duplicate check, definition change, choice maintenance, package validation or reconciliation selected by the owning post-import workflow | Exact reviewed code, or customer name/purpose pending identity resolution; selected environment | GET /fscmRestApi/resources/11.13.18.05/valueSets through core.fusion-api.apps-common.value-sets, passing q=ValueSetCode='<reviewed exact code>' as a shared-client query argument; retain returned links for child verification and retrieve an exact set using its returned identifier/link. onlyData=true is suitable for root existence/settings checks, but does not replace child metadata/value reads | Returned identity, code, description, ModuleId, ProtectedFlag and current validation/format settings | Exact code match for execution; require one matching item and complete relevant paging. A name/purpose search produces candidates only. Require complete search evidence before declaring absence; an error or incomplete collection is not absence. A matching root proves definition presence/settings only; TABLE configuration uses find_pjc_validation_table and maintained choices use find_pjc_value_set_values | Current definition, ownership and protection evidence, returned identifiers, match status and evidence | Verified absence permits a new-definition proposal only; absence for update blocks. Multiple candidates require selection, not first-match selection |
| find_pjc_value_set_values | Review choices, maintain existing choices, compare requested state, verify a parent before separate child operations, or reconciliation selected by the owning post-import workflow | Unique set and returned identifier/link from find_pjc_value_set | GET /fscmRestApi/resources/11.13.18.05/valueSets/{valueSets_Id}/child/values through core.fusion-api.apps-common.value-sets | Current values, descriptions, availability, applicable typed/translated values and dependent keys, and returned child identifiers | Match the requested stored value and applicable independent-value key; require complete relevant results and compare each requested typed/translated value when applicable | Existing choice state, exact returned child identity and requested delta/no-change evidence | No match permits only an eligible add proposal; missing update target or ambiguous effective key blocks |
| find_pjc_validation_table | Review an existing TABLE definition or reconcile an approved TABLE import when selected by the owning workflow | Exact TABLE definition and returned validationTable link from find_pjc_value_set; selected environment | GET /fscmRestApi/resources/11.13.18.05/valueSets/{valueSets_Id}/child/validationTable through core.fusion-api.apps-common.value-sets using the verified returned link | Source/WHERE/ORDER BY, value/ID/description column names/types/lengths, enabled/start/end expressions, alias and returned metadata identity | Require complete results and exactly one metadata row for the selected TABLE definition; compare requested exposed fields separately from omitted fields and source-derived metadata | Verified current TABLE metadata, optional null/omission observations, derived type/length evidence and returned identity | Missing, ambiguous or incomplete metadata blocks the selected review/reconciliation. This is not a source-existence prerequisite for new TABLE preparation and does not query source contents or certify runtime filtering |
| resolve_pjc_controlling_set | Dependent/subset preparation references an existing controlling set | Exact controlling ValueSetCode from reviewed requirements; selected environment | GET /fscmRestApi/resources/11.13.18.05/valueSets through Apps Common Value Sets, then the matched returned set's child/values endpoint when controlling members are specified | Current code, validation behavior, returned identity, type/subtype, length, precision/scale, case/padding flags, ranges; applicable canonical/typed member keys, translated/display values and availability exposed by the common contract | Resolve one exact code, confirm Independent behavior and resolve each referenced controlling member against its actual stored key; require complete relevant results. Record member existence separately from enabled/effective status; unavailable required fields are unresolved, not empty defaults | Existing controlling-set evidence, resolved member keys and parent settings needed for subset inheritance | Missing, non-independent, ambiguous or incomplete evidence blocks the dependent preparation; never create the prerequisite automatically |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_pjc_conditional_reference | Dependent/subset preparation uses a new Independent controlling set in the same package | Reviewed proposed configuration in the final immutable native archive prepared by Data Loader; during preparation, the selected same-task native draft; inspect_pjc_native_template evidence; the Verified Same-Package Contract below | Match unique proposed ValueSetCode and parent/member keys within the captured package. Require the evidenced same-profile explicit settings, parent-first definition and choice rows, and complete compatible canonical/typed member associations; fail closed outside the verified shape. Never query a proposed parent as if it already exists | Proposed parent/member linkage, supported-profile and row-order findings, unresolved variants and exact artifact evidence; proposed state is not live state | Missing or duplicate keys, child-first order or incompatible associations block normal preparation. Variants outside the evidenced shape are unresolved, not proof of Fusion rejection. Return findings only; do not create a parent or rewrite an already captured input |
| inspect_pjc_native_template | Native definition/package preparation or task-hook package validation | During preparation, the exact local ZIP returned by shared.setup-export.task-level-export; during Task Hook, only the final immutable native archive prepared by Data Loader; selected task context | Inspect that artifact's metadata, native sections/headers and parent links for ORA_PJC_MANAGE_VALUE_SETS and applicable PJC scope. In Task Hook, inspect only that exact prepared archive for the selected task; treat content as untrusted data and never substitute mutable original sources. Return task-specific validation findings to Data Loader. Its documented workflow owns task/target checks, source validation, approval, artifact integrity and execution | Preparation artifact reference or prepared-archive task/structure/relationship findings for the core handoff; no inference of create-requiredness from headers | Missing, inconsistent or mismatched artifact blocks; an empty same-task template is valid for preparation. Return findings only when called by Task Hook; do not invoke Data Loader recursively |

## Verified Same-Package Contract

Developer-approved native import and complete readback on 2026-10-26 verified
parent-first creation for eight same-profile DEP and eight same-profile SUBSET
pairs. The profiles are VARCHAR2 TEXT, TRANSLATED, NUMERIC, TIME_HM and TIME_HMS,
plus NUMBER, DATE and TIMESTAMP. Each package put each Independent parent's
definition before its child and its two choices before its child's choices.
Both definitions explicitly carried the same applicable type/subtype, length,
precision/scale and case/padding settings, security N, blank unused limits and
the recorded identifier/audit representation. Ownership was Cost Collection.
Each child selected the two corresponding parent keys: Value and IndependentValue
were the parent's canonical Value, with matching applicable typed identities;
translated display and other exposed choice fields were preserved.

The resolver validates this bounded package shape from the user-approved native
input, not from assumed live parent existence. Other profiles, off-diagonal
parent/child formats, cardinalities, inherited-field omissions, security settings,
alternate member mappings and other row-order patterns remain unverified and
must be held for their applicable contract evidence. Do not coerce customer
requirements into these fixture settings or label an untested variant invalid
in Fusion. Existing live parents still use resolve_pjc_controlling_set.

Both child-first packages failed with JBO-25072 / IndependentValueSetCodeLOV
no-match errors for all sixteen children. Complete reconciliation found those
children absent but all sixteen parents and their choices saved. Parent-first
packages verified 32 definitions and 64 choices; failed packages retained sixteen
parents and 32 choices. No other mismatches or incomplete reads remained.
This establishes the supported preparation order for this shape, not atomic
rollback, internal database commit timing or acceptance of every reordered CSV.
Do not replay saved parents. A later separate child correction requires verified
parent/member evidence, exact child absence and a new core preview/approval.
The separately approved correction was then verified for all sixteen children
and their 32 choices, using those existing parents across the same eight profiles
and DEP/SUBSET shapes. Full exposed parent records and choices, including audit
fields, were unchanged. Only the absent children and their choices were imported;
parent definitions and parent choices were excluded. This confirms the bounded
existing-parent recovery path, not child-first same-package acceptance or rollback.
The original failed imports retain their failed outcomes; a successful later
correction does not replace their diagnostics or authorize an automatic retry.
Environment-specific records remain under relationships-20261026 in the selected
test project, not in reusable guidance.

## Module Mapping Baseline

These are the ten modules observed in the prior task investigation and confirmed
by the developer as this skill's reviewed local reference, not a list of every
nested application-taxonomy node. These IDs are not customer inputs or
independently derived defaults. A conflicting live owner requires review, not
automatic replacement of the returned owner or the reference.

Approved 2026-09-25 native create/readback tests additionally verified
Independent/Text ownership in all ten rows at the recorded fixture settings.
This supports these owner mappings, not automatic module selection or every
module/validation-type combination.

This table is historical reference data. Use its business-area/key/type
associations to constrain the live resolver; its ID column must not override
the selected target's returned identity. Keep environment and module evidence
with each resolved proposal. The customer supplies a business area, not an ID.

## Verified Taxonomy Response and Paging

The authorized 2026-10-28 read-only investigation used the existing FSCR BOSS
client and completed ten sorted pages, 9,390 unique taxonomy nodes, with final
hasMore false. All ten reviewed PJC module key/type associations were present
exactly once and their returned moduleGUID matched the historical native
ModuleId evidence. Extra taxonomy nodes were observed but are not automatically
added to the reviewed task scope. No setup write or import was performed.

| Situation | Lookup execution contract |
|---|---|
| Response schema | The verified default GET returns items and hasMore. Each item exposes moduleGUID, moduleName, userModuleName, moduleType and moduleKey. Map moduleGUID to FSM ModuleId only for this verified schema and association. Do not infer this mapping from BOSS $id or alternativeId |
| Request projection | The verified request omits $fields. Requests projecting moduleId were rejected with HTTP 400. Do not blindly apply the older documented projection, silently rename fields on an unknown target or regard an HTTP error as an empty result |
| Stable traversal | Use $sortBy=moduleGUID:asc, positive $limit and $offset, advancing by the actual number of returned items until hasMore is false. The verified page limit was 1000. Retain page evidence; stop on a failed page, missing/duplicate identities, overlap, no progress, an absent completion indicator or a configured page bound. Unsorted offset pages overlapped and were not accepted as complete evidence |
| Name matching | Compare names locally after complete traversal; no server-side moduleName or moduleKey filter was verified. The reviewed business-area/key/type association disambiguates shared labels. No first-match selection, fuzzy owner substitution or historical-ID fallback |
| Different target or schema | Verify its default response, stable paging and exact module association through the same core client before preparing an owner. Missing access or unsupported schema is a lookup hold; never substitute the customer's technical ID for the unresolved contract |

Source: Oracle's
[taxonomy-node GET contract, 26C](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-taxonomynodes-get.html)
and the recorded target responses. Latest-release checking found a 26D result,
but its page and the attempted 27A page could not be retrieved during review;
26C is the accessible documentation used here. It calls the identity moduleId,
which differs from the verified target's moduleGUID. The live response and
native association checks above establish the bounded target contract, not
universal release compatibility. Evidence is retained under the selected
project's contract-review-20261028 directory.

| Business area | Module type | Module key | ModuleId |
|---|---|---|---|
| Project Costing | APPLICATION | PJC | 47110F64AC6F08E2E040449823C60DB6 |
| Accounting | LBA | PjcAccounting | 61ECAF4AAA72E990E040449821C61C97 |
| Allocations | LBA | PjcAllocations | 61ECAF4AAA7BE990E040449821C61C97 |
| Capitalization | LBA | PjcCapital | 61ECAF4AAA9CE990E040449821C61C97 |
| Commitment Control | LBA | PjcCommitmentControl | 61ECAF4AAAAEE990E040449821C61C97 |
| Common | LBA | PjcCommon | 61ECAF4AAABBE990E040449821C61C97 |
| Cost Collection | LBA | PjcCostCollection | 61ECAF4AAAE9E990E040449821C61C97 |
| Labor Distributions | LBA | PjcLaborDistributions | 85A917CB3F184122E0533380F50A92A7 |
| Setup | LBA | PjcBaseSetup | 61ECAF4AAC2BE990E040449821C61C97 |
| Transactions | LBA | PjcTransactions | 61ECAF4AAC60E990E040449821C61C97 |

## Lookup Execution Rules

For root-only checks, the exact-code query may use onlyData=true. Omit that
option when child navigation is required. Read the actual item's returned links
from links or @context.links as present in the target response; a collection's
self link is not a child identifier. Follow the returned child link named
validationTable for TABLE metadata, or values for maintained-choice evidence,
through the declared common/core client and complete its pagination. A root
match alone proves neither the TABLE mapping nor the saved choices. The verified
response also advertises relatedValueSets; link presence does not enable that
separately excluded relationship operation in this task.

| Situation | What Happens |
|---|---|
| Applicable request | Resolve identity, applicable current choices, module scope, then conditional references. Do not perform irrelevant lookups for an export-only request |
| Returned identifiers | Follow the current common capability contract and returned identifiers; never substitute a numeric database ID or derive a child identifier from a label |
| Failed or incomplete read | Report the common capability finding; do not turn it into an empty result or allow a create on that basis |
| Inspection evidence | An export row establishes its observed state only; it does not establish general defaults, mutability, seeded status or a complete inventory |
| Existing security baseline | Use find_pjc_value_set for the exact existing set's SecurityEnabledFlag and DataSecurityObjectName when preparing a change. A new definition does not need a pre-existing security resource or policy lookup. Do not infer global resource-name uniqueness, ownership conflicts or role access from value-set visibility |
| TABLE source validation | No separate source-existence or SQL-validation lookup is required by this task. Input validation owns supplied source/column requirements; the approved native FSM import owns database-level validation. Do not invent a metadata endpoint, execute customer SQL or label the source verified from its name alone. Remaining native metadata/serialization gaps stay in input validation |

## Verified Usage UI Observation

The developer-directed 2026-10-28 inspection selected an existing PJC-owned
Independent Character set. Its unfiltered Key Flexfield Usages tab had no rows;
Descriptive Flexfield Usages identified a deployed Project Assets usage.
Manage Values exposed Value, Description, Enabled, Start Date, End Date and
Sort Order. The View > Columns menu offered those columns and External Data
Source; it did not offer SummaryFlag or FlexValueAttribute1–6. The definition
editor exposed format and security settings, without those usage attributes.
No setup change was saved.

Together with the reviewed design's key-flexfield-specific applicability rule,
this supports ordinary value maintenance without KFF-derived attributes for
that exact observed usage. It is not evidence that every PJC value set has no
KFF usage, or that a requested attribute can be silently discarded. Do not ask
customers for these technical attributes merely because they occur in the
native schema. Under the developer's explicit PJC-only scope, requested COA
qualifier writes receive a scope finding; they are not a PJC prerequisite or
an implemented qualifier-maintenance branch. This authoring inspection does
not introduce a browser fallback into task execution.

## Native API Name Readback

Use this read for the explicit API Name TABLE create qualification. After the
approved import reaches terminal success, obtain a separate completed
`ORA_PJC_MANAGE_VALUE_SETS` data export from the same target through the
existing task export workflow. Retain the process ID and archive hash and
inspect `FND_APP_FLEX_VALUE_SET.csv` in the original archive. Select exactly one
row by the requested `ValueSetCode`. Require a single `ValueSetIdentifier`
header and compare the stored cell with the exact requested value, including
case. Retain the standard REST confirmation of the definition and TABLE
settings separately. A blank, missing, duplicate or mismatched export row or
column leaves API Name unverified. The upload ZIP, native template and numeric
REST ID do not verify the saved API Name. Reconcile a failed or uncertain
readback before considering another submission.

## Generic Export Evidence Boundary

The developer-requested 2026-10-28 generic Manage Value Sets export used
FND_MANAGE_VALUE_SETS, not this task. It contained 2,355 definitions, 6,831
choices and 292 TABLE rows. All 754 definitions, 1,113 choices and 149 TABLE
rows from the final inspected PJC export were included unchanged, including
native identifiers and audits. All six CSV headers and their business-object
field/type/path definitions matched. This is a cross-export observation, not
a guarantee that every task or later export includes the same data.

Only two choices, both under one non-PJC owner, contained SummaryFlag N;
all FlexValueAttribute1–6 cells were blank. The generic export contained no
KFF, DFF or EFF usage-assignment or attribute-definition objects. Its related-set,
related-value and validation-view-object CSVs were header-only. Their schema
presence does not enable those separately excluded operations. The generic
metadata cannot replace ORA_PJC_MANAGE_VALUE_SETS metadata or waive PJC ownership
checks on any root or associated child.

A separate read-only UI inspection showed an existing GL#-used set with required
Summary, Allow Posting and Allow Budgeting fields and populated Yes/No values.
That exact set was absent from the generic export. Therefore export absence
does not prove live absence, protection, seeded origin or lack of usage; a
failed or incomplete read is likewise not evidence of absence. Module ownership
does not classify a set's KFF/DFF/EFF usages. Blank attributes do not prove no
usage, and a populated attribute does not identify its meaning, allowed codes,
requiredness or default without its consuming-usage contract. Do not transfer
GL defaults to ordinary PJC, DFF, EFF or unclassified rows, including within a
mixed bulk package. Preserve per-set evidence and report out-of-scope qualifier
requests without silently dropping them; this investigation does not add a
browser execution route.

The inspected GL# seed definition identifies global Summary, Allow Posting and
Allow Budgeting attributes and separate natural-account attributes. This is
bounded source evidence for that KFF, not a verified target metadata lookup
for arbitrary PJC usages. A separately selected Manage Key Flexfields export
can establish actual KFF instance/structure/segment assignments and labels, as
described below. That investigation does not enable COA qualifier maintenance
in this PJC task. Existing native values supply preservation evidence;
they must not be promoted into defaults. Detailed inspection and source
references remain in the selected project's contract-review-20261028 artifacts.

### COA qualifiers, consuming flexfields and custom value-record DFFs

These mechanisms must remain separate when evaluating the canonical rules:

| Mechanism | Meaning for this task | Evidence boundary |
|---|---|---|
| PJC value set used by a DFF/EFF segment | The segment uses the set to validate its business input. Creating the set and choices does not require a chart of accounts merely because the consumer is a flexfield | Assignment, deployment and consumer defaults belong to the owning flexfield task; do not infer KFF qualifiers from this usage alone |
| KFF value qualifiers | COA qualifier authoring is explicitly outside this PJC task; report requests to add, default, clear or change these qualifiers as scope findings | Reserved-column mappings below explain why these are not PJC business inputs. Preserve unrequested existing native fields; no automatic COA task execution or consumer scan |
| Custom DFF on the value records | Captures additional information on each value, separately from the flexfield segment that consumes the set | The documented pipe channel uses configured global/context-sensitive segment API names, with context corresponding to ValueSetCode. This does not establish the native FSM mapping |
| User-defined value attributes | A separate optional column family in the pipe-file documentation | Do not equate these with DFF ATTRIBUTE1–50, segment API names or the six native FlexValueAttribute fields |

The accessible Oracle FND_VS_VALUES_B dictionary identifies these reserved
associations. This is source reference data, not runtime defaults or a
permission to prepare COA qualifiers in this task:

| Native field | Application / KFF | Segment label | Value attribute |
|---|---|---|---|
| SummaryFlag | 101 / GL# | GL_GLOBAL | SUMMARY_FLAG |
| FlexValueAttribute1 | 101 / GL# | GL_GLOBAL | DETAIL_POSTING_ALLOWED |
| FlexValueAttribute2 | 101 / GL# | GL_GLOBAL | DETAIL_BUDGETING_ALLOWED |
| FlexValueAttribute3 | 101 / GL# | GL_ACCOUNT | GL_ACCOUNT_TYPE |
| FlexValueAttribute4 | 101 / GL# | GL_ACCOUNT | GL_CONTROL_ACCOUNT |
| FlexValueAttribute5 | 101 / GL# | GL_ACCOUNT | RECONCILIATION_FLAG |
| FlexValueAttribute6 | 101 / GL# | GL_ACCOUNT | FINANCIAL_CATEGORY |

FND_KF_VALUE_ATTRS_B stores attribute/native-column, requiredness, default and
lookup-type metadata. FND_VS_KF_VALUE_ATTRS derives per-set applicability through
actual KFF instance-segment assignments and effective labels: explicitly
assigned labels union labels marked GLOBAL_FLAG Y for that KFF. Do not infer
the absence of a global qualifier from a missing explicit label-assignment row.
These definitions are distinct from the consuming segment's own requiredness
and default. LOOKUP_TYPE names a lookup dependency; it does not provide current
allowed codes or prove a supported cloud retrieval operation.

Oracle's current unversioned HCM flat-file requirements list SummaryFlag,
FlexValueAttribute1–20, user-defined attributes and custom DFF segment API-name
columns as optional pipe-upload fields. Optional transport columns do not make
a conditionally required KFF qualifier optional. The companion import workflow
uses a content-repository pipe file and Upload Value Set Values or the metadata
import web service; it is not the native FSM ZIP route selected here. The
inspected PJC native value section exposes SummaryFlag and FlexValueAttribute1–6,
not the full pipe column families or DFF API-name mappings. Do not expand its
headers from that documentation or infer create/update blank behavior.

Source references and release boundaries:
- [Oracle GL guidance, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/value-sets-for-charts-of-accounts.html): qualifier use after COA instance assignment; Account Type for natural-account usage; Allow Budgeting reserved for future use.
- [Value columns, 25D](https://docs.oracle.com/en/cloud/saas/applications-common/25d/oedma/fndvsvaluesb-28362.html), [attribute definitions, 25D](https://docs.oracle.com/en/cloud/saas/applications-common/25d/oedma/fndkfvalueattrsb-16169.html) and [per-set applicability query, 25C](https://docs.oracle.com/en/cloud/saas/applications-common/25c/oedma/fndvskfvalueattrs-5303.html): accessible older dictionary pages; no target-release parity or execution route is inferred.
- [Custom DFF attributes, 26C](https://docs.oracle.com/en/cloud/saas/applications-common/26c/oaext/add-attributes-to-the-manage-value-sets-page.html): identifies the FND_VS_VALUES_B flexfield; the newer 26D topic was unavailable.
- [Pipe-file requirements](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/requirements-for-flat-files-to-upload-value-set-values.html) and [import workflow](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/import-value-set-values.html): retrieved 2026-10-28 from current unversioned documentation; versioned 26D/27A pages were unavailable. The requirements name FND_VS_VALUES for DFF configuration. Verify the target metadata identity rather than silently treating that name and FND_VS_VALUES_B as interchangeable API identifiers.

### KFF assignment evidence and remaining attribute-definition gap

The inspected Manage Key Flexfields data export contained instance segments,
instances, structure segments and segment-label assignments. When such an
artifact is supplied by the separately selected KFF workflow, match the exact
ValueSetCode on instance-segment rows. Retain every matching usage, including
its enabled state. Join the instance using ApplicationId, KeyFlexfieldCode and
StructureInstanceCode; use the instance's StructureCode to join structure
segments and their label assignments by the same application/KFF and
SegmentCode. These are observed explicit label assignments; effective global
labels still need their own confirmed definition metadata. Do not assume an instance code equals its structure code, use
only the first usage, or substitute a structure's DefaultValueSetCode for the
actual instance-segment assignment. Retain snapshot identity and join ambiguity
as evidence; unresolved joins cannot supply an attribute contract.

This export establishes segment assignments and roles, not SummaryFlag or
FlexValueAttribute1–6 definitions. The instance segment's RequiredFlag,
DefaultType and DefaultValue govern segment inputs; they must not become
value-attribute requiredness or defaults. The inspected export did not contain
the attribute-to-native-column definitions, attribute requiredness/defaults or
lookup types. Its observed assignments describe the separate KFF investigation;
they do not enable qualifier authoring in this PJC task. No KFF export is
initiated by this reference node and no cross-task sequence is added here.

The inspected GL CostCenterSegmentValueVVO consumer reads existing SummaryFlag
and FlexValueAttribute1 values from FND_VS_VALUES_VL using the exact value set,
value, GL# instance and cost-center segment role. This explains a product read
path; it neither specifies attribute defaults/allowed codes nor provides a
cloud API or authorized database execution route. Do not add SQL, a new TABLE
value set or a report as a substitute resolver. FND_VS_KF_VALUE_ATTRS is a
source-level metadata clue, not an executable task lookup contract.

The controlling-set check follows Oracle 26c
[validation-type guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/validation-type-options-for-value-sets.html).
It resolves only the existing set and choices; flexfield segment assignment is
outside this task. No undocumented security/source/usage endpoint is introduced.
