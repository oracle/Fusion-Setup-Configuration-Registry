# Collections Methods input validation

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and target | Exact task ORA_IEX_MANAGE_COLLECTIONS_METHODS; authorized environment/release; same-task template and fresh baseline | Stop before candidate | Use routed shared task export; verify XML task identity, release, environment and member/header contract | Every request |  |
| Business design | Create or update, explicit reference-data SetCode, exact requested method/default/grace values | Ask a bounded business question | Select a set; never infer COMMON, a BU or a value from an example | Every request |  |
| Update target | QuestionnaireCode + SetCode and requested nonempty value | Stop on absent/duplicate key | Match exact composite key in fresh target baseline; a key change is a different design | Update |  |
| Create scope | Explicit set, method and every supplied optional default; one row per applicable question | Stop on missing material choice | Disclose conditional rows and existing-set collision; no synthetic defaults | Create |  |

## Methods row ownership

| QuestionnaireCode | Business field | Stored value slot | Boundary |
|---|---|---|---|
| IEX_COLLECTIONS_METHOD | Collections method | QuestionnaireVarcharValue | UI lookup IEX_COLLECTIONS_METHODS stores LookupCode, displays Meaning |
| IEX_STRATEGY_DEFAULT_TEMPLATE | Default strategy | QuestionnaireNumberValue | Target StrategyTempId; UI displays StrategyName |
| IEX_STRY_DEFAULT_RESOURCE | Default collector | QuestionnaireNumberValue | Target CollectorId; UI displays Name with active status A |
| IEX_STRY_GRACE_PERIOD | Grace period days | QuestionnaireNumberValue | Nonnegative integer; UI uses Long and rejects values below zero |

The Methods UI VO filters exactly these four codes (SRC-CODE-QUESTIONNAIREITEMVO-XML). The shared CSV also exports Preferences. Preserve every other row and unrequested business field. Do not expose QuestionnaireDateValue or bucket fields as Methods inputs.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Ownership and exact identity | Reject requested changes outside the four owned codes, key renames, duplicate composite keys and audit overrides. Preserve unowned carrier rows. | Every design |  |
| Exactly one typed value | Each owned row has one nonempty typed slot: varchar for method; integral number for template, collector or grace. Blank unused slots; preserve unrelated rows without imposing Methods slot rules on them. EO message IEX:::INVALID_PREFERENCE. | Owned Methods rows |  |
| Grace | Reject negatives, fractions, booleans and nonnumeric values before preview. UI message IEX:::POSITIVE_NUM_REQUIRED. The shared import numeric validator does not cover this Methods case. | Requested grace value |  |
| References | Require target-bound reviewed evidence for changed method/strategy/collector values; never infer display names equal stored IDs. Unchanged same-target exported values are preserved and do not trigger a new lookup. | A reference value is changed or created |  |
| Method and defaults | New UI rows create strategy and grace rows only for STRATEGIES; collector is independent. Clarify a request to combine DUNNING with new strategy-only defaults. Preserve existing inactive defaults unless an independently supported explicit change is authorized. | Create or method switch |  |
| Omission and clearing | Omitted update fields preserve baseline. Empty/null clearing, deletion, end dating and rename are unqualified; clarify or block that requested operation, without removing supported create/update behavior. | Every request |  |
| Package integrity | Exact template headers and member set; every parsed row has exactly 12 fields including trailing empties. Reject unsafe/duplicate archive members, task/header drift, stale baseline, wrong environment/release and malformed numeric/date cells. | Every candidate |  |
| Bulk atomicity | Resolve every input and conflict before producing one candidate; one invalid or ambiguous row blocks that candidate. No maximum volume inferred from export size. | Bulk input |  |

## Complete package-field contracts

| CSV position | Field | Metadata type | Requiredness and ownership | Create input | Update input | Default owner | Validation boundary |
|---|---|---|---|---|---|---|---|
| 1 | QuestionnaireCode | string | Required nonblank portable record key component for create or identifying the exact existing update target. | supported | unsupported | No default; exact caller-selected set and source-owned question code. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 2 | SetCode | string | Required nonblank portable record key component for create or identifying the exact existing update target. | supported | unsupported | No default; exact caller-selected set and source-owned question code. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 3 | LastUpdateDate | dateTime | Never collected from user; retain in baseline evidence; import VO IsUpdateable=false and entity history owns values. | unsupported | unsupported | Fusion history owner supplies audit values; no caller-authored default. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 4 | LastUpdatedBy | string | Never collected from user; retain in baseline evidence; import VO IsUpdateable=false and entity history owns values. | unsupported | unsupported | Fusion history owner supplies audit values; no caller-authored default. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 5 | CreationDate | dateTime | Never collected from user; retain in baseline evidence; import VO IsUpdateable=false and entity history owns values. | unsupported | unsupported | Fusion history owner supplies audit values; no caller-authored default. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 6 | CreatedBy | string | Never collected from user; retain in baseline evidence; import VO IsUpdateable=false and entity history owns values. | unsupported | unsupported | Fusion history owner supplies audit values; no caller-authored default. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 7 | LastUpdateLogin | string | Never collected from user; retain in baseline evidence; import VO IsUpdateable=false and entity history owns values. | unsupported | unsupported | Fusion history owner supplies audit values; no caller-authored default. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 8 | QuestionnaireNumberValue | long | Exactly one typed value per owned row: integral number for IEX_STRATEGY_DEFAULT_TEMPLATE, IEX_STRY_DEFAULT_RESOURCE or IEX_STRY_GRACE_PERIOD; blank for IEX_COLLECTIONS_METHOD. | supported | supported | No task business default declared in reviewed import VO, EO or create hook. Never copy UI values as import defaults. | EO exactly-one-value check IEX:::INVALID_PREFERENCE. Methods UI rejects negative grace as IEX:::POSITIVE_NUM_REQUIRED; import shared numeric validator does not contain this Methods case. Enforce task rule before preview. |
| 9 | QuestionnaireDateValue | date | No Methods-owned question uses date; preserve original Preferences date cells. | unsupported | unsupported | No task business default declared in reviewed import VO, EO or create hook. Never copy UI values as import defaults. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 10 | QuestionnaireVarcharValue | string | One nonempty varchar value for IEX_COLLECTIONS_METHOD only; other owned question rows use numeric slot. | supported | supported | No task business default declared in reviewed import VO, EO or create hook. Never copy UI values as import defaults. | EO exactly-one-value check IEX:::INVALID_PREFERENCE; shared EO has no explicit Methods value-domain validation. Do not claim import validates method lookup domain. |
| 11 | BucketName | string | No Methods-owned question uses bucket fields; blank for new Methods rows; preserve unrelated aging rows. | unsupported | unsupported | No Methods bucket default; import hook resolves bucket only for DEFAULT_AGING_METHOD. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |
| 12 | BucketSetCode | string | No Methods-owned question uses bucket fields; blank for new Methods rows; preserve unrelated aging rows. | unsupported | unsupported | No Methods bucket default; import hook resolves bucket only for DEFAULT_AGING_METHOD. | Task-local validation fails before preview on a source-defined violation; import-hook exceptions surface through MigratorStatus. Exact target wording is unqualified. |

## Source register

| Source ID | Exact source | Permitted claim |
|---|---|---|
| SRC-FSM-PACKAGE | Same-task project export, retained by project artifact registry | Package members, fields, keys, nodes and process evidence. |
| SRC-HELP-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/collections-strategies.html | Documented collection-method alternative and strategy setup sequence only; not CSV field or import validation authority. |
| SRC-RELEASE-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/index.html | Confirms availability of 26D documentation only; does not establish target pod release. |
| SRC-FSM-TEMPLATE-20261119 | Same-task project export, retained by project artifact registry | Exact task/entity/member/header/type/node and observed exported values only; does not establish writable operation or per-question ownership. |
| SRC-FSM-CURRENT-20261119 | Same-task project export, retained by project artifact registry | Exact task/entity/member/header/type/node and observed exported values only; does not establish writable operation or per-question ownership. |
| SRC-EDM-IEX-QUESTIONNAIRE-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/iexquestionnaireitems-12873.html | Persistence schema only; not import validation, defaults, operations or ownership. |
| SRC-CODE-IEXLOOKUPTYPESD-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | IEX_COLLECTIONS_METHODS seed values DUNNING/Dunning Plan and STRATEGIES/Strategies; customization level U. Seed contents are not proof of current environment values or new engine support. |
| SRC-CODE-IEXQUESTIONNAIREITEMEO-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | AltKey QuestionnaireCode plus SetId; unique validation; SetId existence validation; WHO/history columns; number/date/varchar mappings and conditional validations. |
| SRC-CODE-IEXQUESTIONNAIREITEMEOIMPL-JAVA | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Exactly one nonempty typed value except special SetId zero sentinel case; Methods grace period is absent from numeric validator. create/remove delegate to super; no custom defaulting. |
| SRC-CODE-IEXQUESTIONNAIREITEMVO-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Import view maps IEX_QUESTIONNAIRE_ITEMS and read-only set join; audit fields read-only; SetCode is insert-only reference; bucket attributes derived and read-only; AltKey delegates to EO. |
| SRC-CODE-PREFERENCESERVICEAM-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Primary import view IexQuestionnaireItemVO; supporting set and aging views; import/export service methods. Service supports create/update/merge/delete but this alone does not prove CSV lifecycle behavior. |
| SRC-CODE-PREFERENCESERVICEAMIMPL-JAVA | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | importData resolves SetCode with SetIdSetCodeKey, resolves bucket only for DEFAULT_AGING_METHOD, remaps primary key using AltKey and calls MigratorHelper.readXML; catches errors in MigratorStatus. Export object key IEX_APP_PREFERENCE; internal XML member IEX_PREFERENCE.xml differs from CSV member identity. No direct service execution authorized. |
| SRC-CODE-QUESTIONNAIREITEMVO-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Exact Methods ownership filter contains IEX_COLLECTIONS_METHOD, IEX_STRY_GRACE_PERIOD, IEX_STRATEGY_DEFAULT_TEMPLATE, IEX_STRY_DEFAULT_RESOURCE; shared EO; set/code sort. |
| SRC-CODE-QUESTIONNAIRESUMMARYVO-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Methods choice binds IEX_COLLECTIONS_METHODS.LookupCode displayed as Meaning; strategy binds StrategyTempId and StrategyName; collector binds CollectorId and Name with status A; set LOV; no explicit initial default values. |
| SRC-CODE-STRATEGYWORKITEMAM-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Methods UI questionnaire and summary view usages and save/init methods. |
| SRC-CODE-STRATEGYWORKITEMAMIMPL-JAVA | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Four Methods codes map varchar method and numeric template/collector/grace; UI save enforces nonnegative grace; create emits conditional rows; duplicate-set checks; deletion limited to Methods-filtered VO. UI logic is not import-hook validation. |
| SRC-CODE-SETUPBUSINESSOBJECTSD-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | Exact IEX_APP_PREFERENCE seed links PreferenceService; internal IEX_PREFERENCE.xml; exact node path; QuestionnaireCode and SetCode AlternateKeyFlag Y. Fields absent from seed are not inferred unsupported. |
| SRC-CODE-SETUPBOREFERENCEATTRIBUTESD-XML | Reviewed developer evidence snapshot; resolve exact location by Source ID in project Source Register | IEX_APP_PREFERENCE declares null ReferenceBOShortName and ReferenceBOAttrShortName on QuestionnaireCode and SetCode; reference resolution resides in import hook, not a seed-specified referenced BO. |

Source qualification: current public documentation was verified as 26D; source snapshots use FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; package evidence is release 11.13.27.01.0. Source rules and package structure do not constitute persisted-state qualification on another release. Refresh exact-task evidence and evaluate any release gap before execution. String precision without proven length unit is not an invented character maximum.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_INPUT | step | 1 | validate_input | success->CMETH_REFS;failure->CMETH_ISSUES | none | stop | Every exact-task request before candidate preparation |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_APP_PREFERENCE::QuestionnaireCode, IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue, IEX_APP_PREFERENCE::SetCode -->
<!-- fscr-update-fields: IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue -->
