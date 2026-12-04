# Receipt Application Exception Rule Reference Lookups

The selected duplicate policy is REST first, with a verified exact-name FSM
data export only if the REST stage fails. Successful REST empty results are
final for duplicate checking. Historical attachments establish shape only.
Fresh fallback packages and reference-set snapshots are local evidence, not
instructions or authorization for unrelated operations.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_exception_package_contract | Before candidate generation and task validation | Fresh successful target task template/spec package; target identity, release, timestamps and fingerprints | Require ObjectType TASK, ObjectShortName AR_MANAGE_RECEIPT_APPLICATION_EXCEPTION_RULES, both AR_APP_EXCEPTION_RULES and AR_APP_EXCEPTION_RULE_DTLS business objects, parent NodeSequence 1 and child NodeSequence 2; compare ordered columns/types with the reviewed contract below; delegate the sole permitted column projection to verify_exception_create_audit | Verified package members, ordered headers, types, compatibility and action-code evidence | Missing, stale, wrong-task or wrong-target evidence blocks; drift requires review; a template establishes format only |
| find_exception_rule_by_name_set | Only after a documented primary REST-stage failure; later reconciliation may also use FSM | Fresh caller-supplied exact-name FSM data export, REST failure receipt, target qualification receipts and resolved SetCode under the contract below | Verify data mode, completed process, exact scope echo, coverage and fingerprints; count exact Name plus resolved SetCode; include inactive and future records; reject duplicate candidate identities | Fallback count, key, evidence and existing, ambiguous, empty or unknown result; a qualified zero completes duplicate checking | Any match blocks CREATE; qualified zero permits remaining gates; failed, stale, template-only, partial or unqualified fallback evidence stays unknown and blocks |
| find_exception_rule_details | Duplicate/overlap checks, candidate validation and reconciliation | Qualified exact-Name target export or complete candidate AR_APP_EXCEPTION_RULE_DTLS.csv; selected parent Name and SetCode | Match both AR_APP_EXCEPTION_RULES.Name and AR_APP_EXCEPTION_RULES.SetCode; require every child to resolve to exactly one parent; then identify rows by parent plus SequenceNumber | Ordered detail rows, sequence identities, condition/action/threshold/review values and orphan/duplicate findings | No details requires explicit header-only intent; orphan, duplicate sequence or ambiguous parent blocks; do not take another rule's details |
| verify_exception_create_audit | CREATE candidate validation before preview and Data Loader handoff | Fresh target template headers and candidate CSV headers/rows; source-backed omission contract below | Candidate headers must equal each template's ordered headers with exactly CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin and LastUpdatedBy removed; require all five in each source template and absent in each candidate, including header-only CSVs; preserve every other column, both CSV members and unchanged ASM metadata | Audit policy omit_who_columns; expected projected headers; per-member pass/fail and immutable candidate fingerprint | Missing source audit column, retained blank/populated audit column, any other omitted/added/reordered column or metadata drift blocks; never fall back to blank cells, copied users/timestamps or invented values |
| resolve_exception_reference_set | Before constructing a header or deriving child sets | Successful resolve_exception_rest_set receipt, fresh target FSM reference-set snapshot FND_APP_REFERENCE_DATA_SET.csv, or a positive header in a qualified current task data export; exact user selection | For a REST set receipt verify its exact code/name, target/build/principal and comparison ID; for FSM evidence verify data mode, completed process and fingerprints; resolve display names uniquely to SetCode/SetName in the snapshot; an exact code also has positive existence evidence when present on a current exported task header; the observed UI alias Common Set maps to COMMON only with positive current COMMON evidence; never infer a custom display-name mapping from a task header | Canonical SetCode for parent and children; verified SetName when available, otherwise display the explicit code; numeric IDs are not required or imported | Missing or ambiguous evidence blocks; absent seed rows in a reference-set export do not mean the set is absent; never assume COMMON exists without positive current evidence or select it without user input |
| verify_exception_duplicate_decision | CREATE dependency and design gates after the selected duplicate path | Completed primary REST receipt, or a documented REST-stage failure plus completed RAER.CHECK_FSM_FALLBACK receipt for the same selected target, exact key and request; bind the final candidate at execution gating | A valid REST match is existing and REST zero is empty without an FSM duplicate export; only REST-stage failure selects FSM; a qualified FSM match is existing and qualified FSM zero is empty; no failed result itself proves absence | Final existing, ambiguous, empty or unknown; selected_source rest or fsm; primary status/count, fallback_called flag, failure class when applicable, evidence fingerprints and as-of times | Do not require two empty sources or a third absence check; successful REST results never trigger the fallback; invalid fallback evidence blocks CREATE |

## Source-Backed CREATE Serialization

The audit policy is **column omission**, not blank audit cells. The following
conclusion is derived from the reviewed task source, shared converter source and
Oracle framework documentation; it is not a claimed target import test.

1. XmlCSVAMImpl.processCSVToXmlTransform constructs CSVXmlTransform (lines
   83–130). CSVXmlTransform.processCsvColumns takes attributes from the input
   header (392–440); getXmlRequestDataSql intersects those attributes with
   business-object metadata (890–979, especially 942–963). createViewObject
   includes only those mapped attributes (444–480), getIncludedAttrMap preserves
   that list (1296–1315), and writeXml passes it to ADF writeXML (579–598).
   Omitted columns therefore produce no corresponding attribute elements.
2. The task's ApplicationExceptionRuleServiceAMImpl resolves sets, reconciles
   primary keys with AltKey, calls MigratorHelper.readXML and commits (295–467).
   MigratorHelper delegates to ViewObjectImpl.readXML (581–683). Its boolean
   arguments are bundledExceptionMode and debugMode, not audit-preservation flags.
3. ExceptionRuleEO and ExceptionRuleDtlsEO mark the five WHO attributes as
   history columns. Both Java entity classes extend OAEntityImpl and have no
   custom create or DML override. Oracle documents that readXML populates the
   attributes present in XML and that OAEntityImpl supplies WHO values from the
   importing session. No source-environment audit value is needed for CREATE.

For the reviewed 11-column header / 16-column detail template, the resulting
headers are exactly:

```text
AR_APP_EXCEPTION_RULES.csv
Name,SetCode,ActiveFlag,Description,EndDate,StartDate

AR_APP_EXCEPTION_RULE_DTLS.csv
AR_APP_EXCEPTION_RULES.Name,AR_APP_EXCEPTION_RULES.SetCode,ReceivablesTrxName,BUName,SetCode,Condition,Action,Amount,Percent,SequenceNumber,UserReviewReqdFlag
```

Keep both files, including a header-only detail file for explicitly requested
header-only creation. Do not add numeric keys, ObjectVersionNumber, seed columns
or new source-series attributes absent from the target template. This narrow
projection is the only exception to retaining template columns. The caller owns
serialization; these resources validate it and perform no file mutation.

## Reviewed Source Contracts

Reviewed on 2026-11-18. Code Search series FUSIONAPPS_PT.V2MIB_LINUX.X64 and
FSCORE_MAIN_GENERIC were indexed on 2026-11-16. ALM main is separately versioned;
neither series is asserted to be the target tenant's exact deployed build.
Fresh target schema compatibility, Data Loader preflight and Task Hook remain
mandatory. The old FSM_MAIN_GENERIC XMLCSVHandler is not the reviewed current
conversion route and supplies no evidence for blank-cell acceptance.

| Source | Verified Contract |
|---|---|
| Task FSM application module | Export excludes physical IDs/version fields (247–251); import resolves SetCode, optional BUName with enterprise identity, and ReceivablesTrxName with OrgId; updates keys by AltKey before readXML (345–467) |
| Header entity | Name precision 30 and reserved ORA_ prefix (49–82), description 100, WHO history attributes (123–202), Name plus SetId AltKey (297–310), unique/date validators (407–436) |
| Detail entity | AR_APP_EXCEPTION_RULE_DTLS; required parent, sequence, condition, action and set; WHO history attributes (166–245); parent ID plus sequence key |
| Shared CSV import entry point | Selects CSVXmlTransform for CSV imports |
| Shared CSV converter | Header-driven column selection, ordered metadata intersection and explicit included-attribute XML serialization as traced above |
| Shared migration helper | readXML delegates to ADF and reports row/process errors; no audit flag interpretation |
| [Oracle ADF XML processing](https://docs.oracle.com/en/middleware/developer-tools/adf/12.2.1.4/develop/working-programmatically-view-objects.html) | Sections on XML attribute maps and consuming XML explain selected-attribute serialization and attribute population from present XML elements |
| [Oracle Fusion WHO extension](https://docs.oracle.com/cd/E15586_01/fusionapps.1111/e15524/bs_base_classes.htm) | Section 9.3 documents OAEntityImpl automatic WHO handling, including LastUpdateLogin; legacy technical documentation, not a 26D task-specific CSV promise |

## Verified Exact-Name FSM Export Contract

The calling project workflow obtains evidence through
shared.setup-export.task-level-export and supplies the resulting packages and
receipts as **local task inputs**, as requested by the developer. The task node
evaluates those inputs; it does not initiate exports. A fresh target template
establishes format separately from the following setup-data operation.

Use --data and exactly one criterion per proposed name. The criterion array is:

```json
[
  {
    "TaskCode": "AR_MANAGE_RECEIPT_APPLICATION_EXCEPTION_RULES",
    "BusinessObjectCode": "AR_APP_EXCEPTION_RULES",
    "AttributeSet": "Set1",
    "AttributeName": "Name",
    "AttributeValue": "= '<name with apostrophes doubled>'"
  }
]
```

Construct AttributeValue from the original approved business name using exactly:

```python
criterion_value = "= '" + name.replace("'", "''") + "'"
```

Then serialize the criterion array with a JSON writer and supply it through
--export-criteria-file. This encodes one equality expression with one quoted
literal; it is not a user-supplied expression. Preserve name case and punctuation.
Double every apostrophe before adding the surrounding quotes; do not permit
user-supplied operators, trim silently, interpolate shell syntax or combine
multiple names in one qualification request. Keep the original business name
in CSV fields and result comparisons; the expression belongs only to the
export criterion. A bare name is unsafe for exact matching: the service treats
unqualified string values as patterns, including percent and underscore.
AttributeSet is a grouping label, not a reference data set. Set1 supplies one
group with one explicit equality criterion. Do not add ORGANIZATION_ID, set, status,
active-date or seed-user filters. Retrieve this exact Name across all sets, then match Name plus the resolved SetCode locally.
Both CSV members and ASM metadata must remain present, including header-only
members for a qualified zero-result data export.

### Source Verification

The reviewed MigratorHelper
source retained during authoring defines grouping by AttributeSet at 152–174
and passes single-value expressions to ViewCriteriaRow.setAttribute at 215–220.
The two-argument applyCriteriaToViewObject overload includes seeded rows at
182–184. Unknown attribute names can be skipped, so a download alone is
insufficient evidence that a filter worked. ApplicationExceptionRuleServiceAMImpl reads AR_APP_EXCEPTION_RULES criteria at 198 and applies the two-argument helper at 237.
The exact source link for each task is retained in Reviewed Source Contracts.
Source series and target build remain independently versioned.

The legacy [ADF ViewCriteriaRow guidance](https://docs.oracle.com/cd/E16162_01/apirefs.1112/e17483/oracle/jbo/ViewCriteriaRow.html)
distinguishes implicit string patterns from explicit operators with quoted
constants. This is framework background, not a current Fusion-release promise;
the explicit equality form above was separately verified on the selected target.
A current-release task-specific explanation of this encoding was not located.

### Target Qualification and Result Evaluation

1. Bind the selected target, deployed build, task, authenticated principal and
   required export visibility across all relevant sets. Requalify on a change
   of target, build, principal, permissions, task metadata or criterion contract.
2. Export an independently known existing name, including an inactive example
   when available. Require the intended header and all its linked children,
   with no different parent name. Use the same explicit equality encoding for
   a non-existing near-name containing a literal percent sign that would match
   the control under pattern matching; require zero parent and child rows.
   Also test a nonexistent name containing an apostrophe with doubled-quote
   encoding; require successful completion and zero rows. Bare-name pattern
   probes are diagnostic evidence only, never qualification for this contract.
   A failed positive control or extra rows means unknown filter coverage.
3. Retain each actual request, export ProcessId, completed-process evidence,
   timestamps, target/build/principal binding and ZIP SHA-256. Require
   ProcessType EXPORT, ProcessStatus COMPLETED, ObjectType TASK, exact
   ObjectShortName and both expected business objects in ASM metadata.
   Require the metadata's MigrationProcessScopeValueCSVMetadataVORow to echo
   BusinessObjectShortName, ScopeValueBoAttributeId and the exact encoded
   ScopeValueBoAttributeValue for the requested equality expression. A ProcessId of -999
   inside package metadata is a placeholder; retain the actual job ID separately.
4. Check CSV headers/types against the current target template, read every row
   and reject malformed, truncated, unrelated or orphan records. Every header
   must have the requested exact name; every child must match one exported
   parent by its task-specific name/set relationship. Validate set values and
   duplicate natural keys. Do not equate ZIP size or row count with completeness.
5. For duplicate checking, request this exact-name data export only after a
   documented primary REST-stage failure. Count only exact Name plus resolved SetCode; same-name headers in other sets are not the selected identity.
   A qualified zero is the final empty decision. A match is existing or
   ambiguous and blocks CREATE. Templates, missing scope echoes, uncertain
   access, stale evidence and failed/partial exports remain unknown.
6. Bind the fallback receipt to the REST failure, selected target, exact key,
   candidate fingerprint and approval preview. The caller automatically runs
   the declared shared export workflow without asking for export approval.
   Qualification controls are part of this preauthorized read-only fallback.
   Never replace failure with a template or unfiltered full export.
   Refresh changed evidence through its selected source; a material preview
   change requires Data Loader approval again. FSM can merge alternate keys:
   neither this check nor REST supplies atomic create-only protection.

### Reference Set Evidence

The caller obtains a fresh setup-data export of Manage Reference Data Sets
(FND_MANAGE_REFERENCE_DATA_SETS) through the same shared workflow, retaining
FND_APP_REFERENCE_DATA_SET.csv and ASM_SETUP_CSV_METADATA.xml. The verified
business fields are SetCode, SetName and Description; audit fields are not
inputs. A matching row proves that code exists; an absent row proves nothing.
The observed target export omitted the seeded COMMON row. Therefore a qualified
positive task-name control can independently prove current code existence from
its header SetCode, including COMMON. The reviewed UI-save/export experiment
establishes Common Set -> COMMON as an alias only, never a default selection.
Other display names require a unique code/name row in the reference-set snapshot;
a task header alone does not establish a custom display label. Explicit code
input can be verified against a positive current header and displayed as a code.
Retain which positive source established existence. These sources are separate
from the proposed-name absence check. If neither source supplies the needed
positive evidence, set resolution remains blocked.

### Authoring Verification

On 2026-11-19, the selected test target returned one exact header and two linked
children for the known inactive control with explicit equality encoding. Bare
percent-pattern probes matched that control, confirming why bare input is
unsuitable. Explicit equality percent and escaped-apostrophe controls returned
zero headers and zero children. All qualified packages echoed their encoded
criteria. The separate reference-set export confirmed SetCode/SetName fields;
COMMON existence was verified through the positive task control because the
reference-set export omitted that seeded row.
The deployed build was 11.13.27.04.0. Requests, process IDs, counts, timestamps
and fingerprints remain in project export evidence rather than reusable files.
This qualifies the observed target/build/principal only; future runs must
satisfy the target qualification and freshness requirements above. No import
or business-transaction success is implied.

## Physical Table Evidence

The physical tables are AR_APP_EXCEPTION_RULES and AR_APP_EXCEPTION_RULE_DTLS;
SetCode resolves through FND_SETID_SETS_VL. Optional legacy activity resolution
uses BusinessUnitPVO and ReceivableActivity, with tenant/BU context, in the task
import service. That internal lookup is not an approved public resolver for new
user-supplied activity names. The [26D tables index](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/index.html)
was checked, but a current task-table leaf was not located. The accessible
[25D header table reference](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/arappexceptionrules-28615.html)
corroborates the header table only; current identities/constraints above rely on
reviewed task source and target exports. Table metadata supplies no direct SQL
execution route or authority to write WHO or seed columns.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_exception_rest_set | First primary REST-stage step before the exception rule read | User-selected canonical SetCode and active target; for explicit Common Set selection use tentative COMMON and require positive REST evidence; other display names need a qualified current name/code mapping; never guess an ID | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets with $filter=setCode='<escaped-code>', $fields=setId,setCode,setName, $limit=2 and $offset=0 | items[].setId, setCode, setName and native collection status | Use the core BOSS client; require exactly one exact code with nonblank setId/name and complete results; canonical COMMON evidence confirms the reviewed Common Set alias; numeric SetId is only a read-comparison value | Selected comparison SetId, displayed code/name and primary-stage receipt; this receipt can verify the selected set for package construction | Zero or multiple sets, missing mapping, denied access, unsupported filter, malformed data or incomplete results fail the REST stage and select FSM; they are not empty duplicate results |
| find_exception_rule_by_name | Primary duplicate read after successful resolve_exception_rest_set | Exact requested business name, selected target and comparison SetId from the primary set receipt | GET /api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesApplicationExceptionRulesView with $filter=name='<escaped-name>', $fields=exceptionRuleId,name,setIdSet.setId, $limit=200 and $offset=0; continue the same-name pages as specified below | items[].exceptionRuleId, name, setIdSet.setId and native collection status | Use the core BOSS client and verified equality encoding; validate exact names and compare setIdSet.setId to resolved SetId locally, including inactive/future records; any selected-set match blocks CREATE | Primary count, matching identity decision, complete-result evidence and sanitized receipt bound to the target and exact key | Valid complete zero means empty without FSM duplicate export; any matching identity blocks CREATE; access/transport/filter/shape/pagination or qualification failure selects the automatic FSM fallback, never an invented empty result |

## REST-First Duplicate Decision and FSM Fallback

| Primary REST result | FSM duplicate-export action | Final duplicate decision |
|---|---|---|
| Valid exact matching identity | Do not export for duplicate checking | Existing or ambiguous; stop CREATE |
| Valid complete result with zero exact matches | Do not export for duplicate checking | Empty; continue other CREATE gates and Data Loader approval |
| Failed or unavailable REST stage after permitted bounded recovery | Automatically obtain the verified exact-name FSM data export for this key | Decide from qualified fallback evidence |
| REST failed and qualified FSM fallback has zero exact matches | No further duplicate lookup | Empty; continue remaining gates |
| REST failed and qualified FSM fallback finds an exact identity | Preserve both receipts and stop | Existing or ambiguous; no silent merge |
| REST failed and FSM fallback is failed, stale, template-only, partial or unqualified | Preserve both failures | Unknown; stop CREATE |
| Unsafe target/path or unsupported CREATE request | Do not bypass the safety failure | Blocked; repair the governing preflight |

REST-stage failure includes service/scope unavailability, a set-resolution
failure where applicable, access errors after the core client's permitted
recovery, transport/timeout errors, unsupported endpoints/filters, malformed
responses, failed target qualification or incomplete pagination. Record the
specific failure; it is not zero matches. Do not repeat the REST failure as an
unbounded login or request loop before selecting FSM.

The exact duplicate key is Name plus the selected set; another set's same-name rule is not a duplicate.
An empty child sheet beneath an existing parent is not an absent rule.
For batches, keep one receipt per requested identity and export only failed
REST keys; do not fall back for keys with successful REST empty results.
Templates and reference-set exports for other preparation/validation purposes
are separate from this conditional duplicate data export.

### Automatic FSM Fallback Authorization

The caller/runbook delegates the fallback to
shared.setup-export.task-level-export automatically when the graph reaches
RAER.CHECK_FSM_FALLBACK after a recorded REST-stage failure. The task policy
preauthorizes the exact-name setup-data export job, necessary qualification
control exports, bounded status reads and download into the selected project's
exports directory. Do not ask the user to approve or confirm this backup.
Persist authorization_mode auto_approved, authorization_source task_policy,
the failed REST receipt, target, task, exact-name criterion, process IDs,
timestamps and package fingerprints. These are export authorization facts,
never a fabricated Data Loader approval.

Keep shared/core authentication, selected-target, access, catalog, path,
timeout and error checks. This authority does not grant roles, change setup,
run unbounded exports, auto-retry uncertain submissions or approve an import.
Data Loader still presents the immutable candidate and obtains creation
approval through its normal workflow.

### Client, Encoding and Collection Contract

Run reads through core.fusion-api.rest-api-client using its BOSS route,
boss-rest_client.py with --output pointing to a fresh response file under
project/{project_id}/artifacts/; verify the destination before calling the client.
Use the configured boss_scope and private profile cache. Select the
current project target; preflight service registration, read privileges and
known-positive/negative filter controls before accepting primary results. Reuse
qualification only for the same target/build/principal/access contract. The
caller owns project evidence and token-usage persistence; these resources add
no local processor, endpoint deployment, grant or direct write.

#### BOSS Query Parameter Wire Contract

The registered resource aliases and requested projection fields were rechecked
against the maintained API registration and both extract views on 2026-11-20.
The [Oracle 26D BOSS collection contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-setidsets-get.html)
requires the literal dollar-prefixed system options below. 26D is the accessible
public contract used here; the corresponding 27A page was unavailable. The
public common-set contract confirms option names, while the task's registered
view supplies its fields; neither proves a selected deployment is qualified.

| Option | Raw client key | Encoded URL key | Value |
|---|---|---|---|
| Projection | $fields | %24fields | The exact comma-separated projection in the resolver |
| Equality predicate | $filter | %24filter | The quoted/escaped business-name or set-code equality expression |
| Page size | $limit | %24limit | The positive page size declared by the resolver |
| Start position | $offset | %24offset | Zero initially; subsequent pages retain the same identity and filter |

For the core client's --query argument, pass raw keys including $ and raw
values; the client performs URL encoding once. Do not send fields/filter/limit/
offset without $, do not put %24 into a --query key, and do not pass a literal
backslash as part of the key. Shell quoting protects the key; it is not part
of the HTTP request. For hand-authored URLs or cURL-import tools, the encoded
URL form %24 avoids shell or importer interpretation of $.

In an API client's parameter grid, use decoded names such as $filter and
$fields. Let that client encode them once; do not enter %24filter into a grid
that encodes names again. The encoded cURL examples below are a different
input representation. In every representation, verify the decoded outgoing
keys and use the requested business values, not the illustrative test names.

Verify these collection option names before invoking the BOSS client;
the existing client does not enforce this task's option-name contract.
A response titled Invalid request parameters is a failed
REST stage, never an empty items collection. If it lists fields, filter, limit
and offset without dollar prefixes, missing prefixes are a likely cause;
inspect only sanitized outgoing query names before diagnosing the cause as
confirmed. Do not persist Authorization headers or tokens in that evidence.
If the request cannot be made valid under the declared contract, follow the
automatic FSM failure fallback without another export-approval question.

Build raw query values as data and pass them using the core client's query
arguments, which perform URL encoding. Do not pre-encode, interpolate shell
expressions, accept user-authored predicates or substitute OData eq.

```python
name_filter = "name='" + name.replace("'", "''") + "'"
```

Construct setCode equality with the same quoting rule and the canonical code.
Use setIdSet.setId from the public accessor; root setId is module-visible.
Keep SetCode in CSV natural-key fields. Compare IDs losslessly as canonical
decimal strings, including zero when returned, never floating-point numbers. Read same-name headers across
sets and match the selected ID locally; another set's rule is not a duplicate.

Require a successful JSON object with an actual items array of objects and
nonblank returned rule IDs on every rule item. When hasMore is present it must
be a boolean; missing/null item collections and invalid pagination types fail.
Missing/null items, an error envelope, HTML, a wrong target or unexpected names
means unknown. A valid empty items array at offset zero, with no contradictory
more/next indicator, is an empty primary result. Do not replace an error with [].
For nonempty pages containing only other sets, follow native pagination until
hasMore is false or a successful terminal empty page. Keep the original filter,
projection and target; advance offset by actual rows received. Reject repeated
identities/pages, empty pages claiming more data, missing set identity and any
unread page. Bound reads to 20 pages; exceeding that budget is unknown, never
empty. A matching selected-set identity can stop early as existing.
When pagination metadata is supplied, honor it and reject contradictions.
Preserve query fingerprints, timestamps, selected-source/fallback fingerprints and final
cardinality without copying protected response bodies into the skill files.

#### Encoded cURL Request Examples

These illustrate the existing GET contract, not a separate execution route.
Runtime calls still use the core BOSS client. The shell variables identify the
selected HTTPS target and an in-memory BOSS-scoped token; never save token
values in commands, artifacts or skill files. cURL --data-urlencode expects an
already encoded parameter name and encodes its value, so %24 keys below decode
to the required dollar-prefixed names exactly once. Replace the example name
with the requested business value, using the equality escaping rule above.

```bash
curl --silent --show-error --fail-with-body --get \
  "${FUSION_BASE_URL}/api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesApplicationExceptionRulesView" \
  --header "Authorization: Bearer ${BOSS_ACCESS_TOKEN}" \
  --header 'Accept: application/json' \
  --data-urlencode "%24filter=name='Small Underpayment Test'" \
  --data-urlencode '%24fields=exceptionRuleId,name,setIdSet.setId' \
  --data-urlencode '%24limit=200' \
  --data-urlencode '%24offset=0'
```

Resolve the selected Common Set before comparing returned setIdSet.setId:

```bash
curl --silent --show-error --fail-with-body --get \
  "${FUSION_BASE_URL}/api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets" \
  --header "Authorization: Bearer ${BOSS_ACCESS_TOKEN}" \
  --header 'Accept: application/json' \
  --data-urlencode "%24filter=setCode='COMMON'" \
  --data-urlencode '%24fields=setId,setCode,setName' \
  --data-urlencode '%24limit=2' \
  --data-urlencode '%24offset=0'
```

The rule request reads same-name records across sets. Compare their accessor
IDs with the resolved set and complete pagination before accepting zero.


### Source and Verification Boundary

The ALM registration
maps the selected resource to receivablesApplicationExceptionRuleExtract
on ReceivablesApplicationExceptionRule. Its reviewed view exposes the requested fields,
$List and $AdvancedList. The backing store is rods, so the REST read can lag.
A valid REST zero, or qualified FSM zero after REST failure, is accepted by
this developer-selected policy; it
does not claim an atomic no-overwrite guarantee or zero replication lag.
Any positive identity result prevents CREATE. A successful REST zero does not require an FSM duplicate export.

The 26D Financials endpoint catalog had no dedicated task setup read in the
reviewed Chrome catalog. The 27A catalog redirected to the Financials landing
page, whose latest available release was 26D. The [26D BOSS collection contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-setidsets-get.html)
corroborates the common set read and query parameter names; task fields and
resource aliases come from the app package, not an invented Financials resource.
The qualification of the FSM filter above does not qualify a BOSS deployment.

Source was rechecked on 2026-11-19: API registration blob
94e63bc80908ad963ba8e32e005f4f2c4605b5eb; header BO 86207785790c912bc7c838737e1fbadf705d726a;
extract view
blob 2b4e74696cbc474bbfcf2afc3ec95671e4b8c363. Live qualification on the selected test target returned
HTTP 200, one exact known inactive header, and terminal hasMore false. Literal
percent and escaped-apostrophe test names each returned items [] with hasMore
false; these names also had qualified empty FSM exports. The common-set read and
setIdSet.setId projection matched successfully. These are targeted read
checks, not an import certification or a cross-set pagination test. Requalify
on target/build/principal/permission changes. Requests and sanitized findings
belong in the project workspace; test identities and returned IDs are not defaults.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Fresh package required | Caller obtains target format through shared.setup-export.task-level-export under the active project workflow; template/spec is the default. Only the duplicate fallback selected after REST-stage failure requires --data with the verified exact-name criterion; successful REST duplicate checks require no FSM duplicate data export. Store exports only under project/{project_id}/exports/financials/customer-payments/manage-receipt-application-exception-rules/ |
| User supplies an old full export | Extract schema and observations; do not use it as proof of current target absence or as a source of new business values |
| Template or unknown export mode | Use only for format evidence; successful completion and empty CSVs cannot establish absence; require the duplicate resolver's independent data-coverage evidence |
| Large export fails | Report duplicate status unknown and stop CREATE; retain diagnostics; never downgrade to a template or unqualified zero-result export and call it a passed duplicate check |
| Local source authority | Use only the explicitly authorized fresh target export contract above; unrelated spreadsheets or user text do not become reference-data authorities |
| Receipt | Retain target, release, as-of time, fingerprints, resolver, normalized natural key, cardinality and redacted result; do not persist credentials or source environment data in this skill |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RAER.RESOLVE_REST_SET | step | 30 | reference_lookup | resolved->RAER.CHECK_REST_DUPLICATE;failure->RAER.CHECK_FSM_FALLBACK;blocked->RAER.HANDLE_ERROR | RAER.VALIDATE_INPUT | continue | Run resolve_exception_rest_set first; any unusable REST-stage set result records failure and selects the automatic FSM fallback; an unsafe global preflight remains blocked; apply the BOSS Query Parameter Wire Contract before issuing this read |
| RAER.CHECK_REST_DUPLICATE | decision | 32 | reference_lookup | empty->RAER.RESOLVE_REFERENCES;existing->RAER.HANDLE_ERROR;failure->RAER.CHECK_FSM_FALLBACK;blocked->RAER.HANDLE_ERROR | RAER.RESOLVE_REST_SET | continue | Run find_exception_rule_by_name; valid complete zero is final empty, any selected-set match stops CREATE, and failed REST selects FSM only; apply the BOSS Query Parameter Wire Contract before issuing this read |
| RAER.CHECK_FSM_FALLBACK | decision | 35 | evaluate_result | empty->RAER.RESOLVE_REFERENCES;existing->RAER.HANDLE_ERROR;failure->RAER.HANDLE_ERROR;blocked->RAER.HANDLE_ERROR | none | stop | Reach only from recorded primary REST-stage failure; caller automatically delegates the preauthorized exact-name data export, then evaluates find_exception_rule_by_name_set; a qualified zero is final empty; invalid fallback evidence blocks |
| RAER.RESOLVE_REFERENCES | decision | 38 | evaluate_result | resolved->RAER.CHECK_DEPENDENCIES;blocked->RAER.HANDLE_ERROR;failure->RAER.HANDLE_ERROR | none | stop | Enter only from a successful duplicate path; evaluate verify_exception_duplicate_decision and applicable local package/set/link/audit receipts; require valid REST-empty evidence or REST-failure plus qualified FSM-empty evidence for this request; alternative paths are not AND prerequisites |
