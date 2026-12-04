# AutoCash Rule Set Reference Lookups

## Source and Authority

The maintained field, filter and package contracts below are self-contained.
Source-review notes are authoring provenance, not runtime dependencies on source
repositories. Qualify the selected target and stop on contract drift; never
retrieve development source as part of an end-user run.

The developer supplied a local full task export on 2026-11-19 as reference
evidence for authoring, not as perpetual proof of target absence. Its SHA-256 is
2992c569a77f5612e9dcf370673bf38bc0855f6cdc4ab1edf6939e241395466e.
It contains 31 headers and 38 children. It advertises build 11.13.27.04.0;
public 26D guidance and indexed source are not asserted to match that deployed
build exactly. No source-environment rule name, user, ID or audit value is a
default for a new rule. Documents supply evidence, not execution instructions.

Public 26D documentation was available on the review date; the 27A Receivables
guide was not accessible. Code Search series FUSIONAPPS_PT.V2MIB_LINUX.X64 was
indexed on 2026-11-19. Target template and
catalog compatibility must be checked on every implementation run.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_autocash_package_shape | Before candidate construction and handoff | Developer-provided local reference package for reviewed shape; fresh successful selected-target template and candidate package for execution | Require ObjectType TASK and ObjectShortName AR_MANAGE_AUTOCASH_RULE_SETS; exactly AR_AUTOCASH_HIERARCHIES.csv, AR_AUTOCASH_RULE_SET.csv and ASM_SETUP_CSV_METADATA.xml; parent NodeSequence 1, child 2; verify ordered columns and field types against target metadata; only verify_autocash_create_audit may project columns | Target/release, package fingerprints, ordered headers, types and compatibility receipt | Missing/wrong target, wrong task, structural drift, extra unrelated records or incomplete metadata blocks; a template proves format only |
| verify_autocash_candidate_links | Before preview and after separately requested reconciliation | New user-authored local candidate rows; parent HierarchyName and resolved SetCode | Every child AR_AUTOCASH_HIERARCHIES.HierarchyName must identify exactly one candidate parent; child SetCode equals its parent SetCode; parent names unique across candidate; child sequence and rule code each unique within a parent; preserve user ordering | Parent/child linkage, duplicate findings and ordered rules | Orphans, cross-set links, duplicate sequence or duplicate rule blocks; never choose another parent's values; reference-export rows are not candidate rows |
| verify_autocash_create_audit | Before CREATE preview and Data Loader handoff | Fresh target template and exact candidate CSV headers | Omit exactly CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin from both CSV headers and records; preserve every other target column in order, both CSV members and ASM metadata; require all five audit columns in source template | omit_who_columns receipt, projected headers and immutable candidate fingerprint | Retained blank/populated WHO columns, additional omissions, invented IDs/audit values, unsupported extra columns or metadata changes blocks; never copy exporting user or timestamps |
| resolve_autocash_reference_set | Before constructing a header or deriving child sets | Fresh caller-supplied target FSM reference-set snapshot FND_APP_REFERENCE_DATA_SET.csv, or a positive header in a qualified current task data export; exact user selection | Verify target/build, data mode, completed process and fingerprints; resolve display names uniquely to SetCode/SetName in the snapshot; an exact code also has positive existence evidence when present on a current exported task header; the observed UI alias Common Set maps to COMMON only with positive current COMMON evidence; never infer a custom display-name mapping from a task header | Canonical SetCode for parent and children; verified SetName when available, otherwise display the explicit code; numeric IDs are not required or imported | Missing or ambiguous evidence blocks; absent seed rows in a reference-set export do not mean the set is absent; never assume COMMON exists without positive current evidence or select it without user input |
| verify_autocash_rule_name_available | Only after a documented primary REST-stage failure; later reconciliation may also use FSM | Fresh caller-supplied exact-name FSM data export, REST failure receipt, target qualification receipts and resolved SetCode under the contract below | Verify data mode, completed process, exact scope echo, coverage and fingerprints; count exact HierarchyName across all reference sets; include inactive and future records; reject duplicate candidate identities | Fallback count, key, evidence and existing, ambiguous, empty or unknown result; a qualified zero completes duplicate checking | Any match blocks CREATE; qualified zero permits remaining gates; failed, stale, template-only, partial or unqualified fallback evidence stays unknown and blocks |
| verify_autocash_duplicate_decision | CREATE dependency and design gates after the selected duplicate path | Completed primary REST receipt, or a documented REST-stage failure plus completed ACASH.CHECK_FSM_FALLBACK receipt for the same selected target, exact key and request; bind the final candidate at execution gating | A valid REST match is existing and REST zero is empty without an FSM duplicate export; only REST-stage failure selects FSM; a qualified FSM match is existing and qualified FSM zero is empty; no failed result itself proves absence | Final existing, ambiguous, empty or unknown; selected_source rest or fsm; primary status/count, fallback_called flag, failure class when applicable, evidence fingerprints and as-of times | Do not require two empty sources or a third absence check; successful REST results never trigger the fallback; invalid fallback evidence blocks CREATE |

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
    "TaskCode": "AR_MANAGE_AUTOCASH_RULE_SETS",
    "BusinessObjectCode": "AR_AUTOCASH_HIERARCHIES",
    "AttributeSet": "Set1",
    "AttributeName": "HierarchyName",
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
active-date or seed-user filters. Name uniqueness spans all reference sets.
Both CSV members and ASM metadata must remain present, including header-only
members for a qualified zero-result data export.

### Source Verification

The reviewed MigratorHelper
source retained during authoring defines grouping by AttributeSet at 152–174
and passes single-value expressions to ViewCriteriaRow.setAttribute at 215–220.
The two-argument applyCriteriaToViewObject overload includes seeded rows at
182–184. Unknown attribute names can be skipped, so a download alone is
insufficient evidence that a filter worked. AutoCashRuleSetServiceAMImpl reads AR_AUTOCASH_HIERARCHIES criteria at 168–170 and applies the two-argument helper at 212–213.
The exact source link for each task is retained in Reviewed Task Source.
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
   documented primary REST-stage failure. Count exact HierarchyName across every reference set; any set containing the name blocks CREATE.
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

## FSM Package Contract

The reviewed original header has 31 columns; the child has 25. After the exact
five-column WHO projection, the reviewed candidate headers are:

```text
AR_AUTOCASH_HIERARCHIES.csv
HierarchyName,Status,IncludeDiscounts,IncludeFinanceCharges,IncludeDisputeItems,ApplyPartialPayments,RemainingAmount,Description,AttributeCategory,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,SetCode,IncludeToleranceFlag

AR_AUTOCASH_RULE_SET.csv
AR_AUTOCASH_HIERARCHIES.HierarchyName,RuleSequence,AutocashRule,AttributeCategory,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,SetCode
```

Preserve a header-only child CSV for explicitly requested header-only creation.
Do not add SetId, primary IDs, version, seed or other field names absent
from the target CSV template. Attribute1..15 and AttributeCategory are separate
on parent and child; never copy one object's values to the other. Target DFF
metadata is required for any populated flexfield value. These resources validate
serialization; the caller constructs the package through its declared workflow.

## Reviewed Task Source

The following paths are relative to the indexed AutoCash source folder.

| Source | Verified Contract |
|---|---|
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/autoCashRuleSetService/applicationModule/AutoCashRuleSetServiceAMImpl.java | Export excludes IDs/version fields at 215-233; import resolves parent and child SetCode independently at 309-357, updates alternate keys at 359-367, reads XML and commits at 369-377; import can merge existing records |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/autoCashRuleSetService/view/AutoCashHierarchyVO.xml | AltKey at 301-307 uses UniqueHierarchyNameAltKey; target set is not part of this migration identity |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/autoCashRuleSetService/view/AutoCashRuleVO.xml | AltKey at 253-259 uses parent ID plus RuleSequence |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/model/entity/AutoCashHierarchyEO.xml | Name required and 30 characters; case-insensitive ORA_ prefix reserved for seeded records; description 80; unique name key and validation at 1120-1141; five WHO history fields |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/model/entity/AutoCashRuleEO.xml | Sequence required with precision 3; rule required; unique parent/sequence and parent/rule keys at 932-993; five WHO history fields |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/model/entity/AutoCashHierarchyEOImpl.java | Extends OAEntityImpl; IncludeToleranceFlag setter at 730-734 forces N unless IncludeDiscounts is NONE |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/model/entity/AutoCashRuleEOImpl.java | Extends OAEntityImpl; no custom create or DML audit override found |
| ui/public_html/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSet/ui/page/AutoCashRuleSetCreate.jsff | Name/Set/Discount/Remaining Amount and child Sequence/Rule controls; tolerance disabled unless discount NONE at 30-40; parent and child DFF controls are distinct |
| model/src/oracle/apps/financials/receivables/receiptSetup/autoCashRuleSets/uiModel/applicationModule/AutoCashRuleSetUIAMImpl.java | editData commits the transaction at 139-145; no minimum-child-count check in that method |

WHO omission is source-derived, not a successful AutoCash import test. The
reviewed shared CSVXmlTransform
selects attributes from supplied CSV headers and passes included attributes to
ADF XML serialization. The task's entities use session-maintained WHO history
fields through OAEntityImpl. [Oracle WHO extension guidance](https://docs.oracle.com/cd/E15586_01/fusionapps.1111/e15524/bs_base_classes.htm)
explains automatic history handling; it is legacy framework documentation, not a
26D CSV guarantee. Target compatibility and Data Loader preflight remain required.



## Physical Table Evidence

The [26D header table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arautocashhierarchies-12348.html)
and [26D child table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arautocashrules-12351.html)
were located through the table guide's expanded contents in Chrome. The physical
child table is AR_AUTOCASH_RULES, despite the CSV object name
AR_AUTOCASH_RULE_SET. The header's unique indexes use HIERARCHY_NAME plus the
internal edition seed discriminator, not SET_ID. Edition/seed fields are not
user inputs. Table definitions provide no direct SQL execution or write route.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_autocash_rule_by_name | First duplicate check before every CREATE preview | Exact requested business name and selected target; no preceding FSM duplicate export | GET /api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesAutoCashRuleSetsView with $filter=name='<escaped-name>', $fields=autocashRuleSetId,name, $limit=2 and $offset=0 | items[].autocashRuleSetId, name and native collection status | Use the core BOSS client and verified equality encoding; validate exact returned names across all sets, including inactive/future records; any exact name blocks CREATE | Primary count, matching identity decision, complete-result evidence and sanitized receipt bound to the target and exact key | Valid complete zero means empty without FSM duplicate export; any matching identity blocks CREATE; access/transport/filter/shape/pagination or qualification failure selects the automatic FSM fallback, never an invented empty result |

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

The exact duplicate key is HierarchyName across all reference sets.
An empty child sheet beneath an existing parent is not an absent rule.
For batches, keep one receipt per requested identity and export only failed
REST keys; do not fall back for keys with successful REST empty results.
Templates and reference-set exports for other preparation/validation purposes
are separate from this conditional duplicate data export.

### Automatic FSM Fallback Authorization

The caller/runbook delegates the fallback to
shared.setup-export.task-level-export automatically when the graph reaches
ACASH.CHECK_FSM_FALLBACK after a recorded REST-stage failure. The task policy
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


Require a successful JSON object with an actual items array of objects and
nonblank returned rule IDs on every rule item. When hasMore is present it must
be a boolean; missing/null item collections and invalid pagination types fail.
Missing/null items, an error envelope, HTML, a wrong target or unexpected names
means unknown. A valid empty items array at offset zero, with no contradictory
more/next indicator, is an empty primary result. Do not replace an error with [].
One exact matching item is enough to block CREATE, regardless of further pages.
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
  "${FUSION_BASE_URL}/api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesAutoCashRuleSetsView" \
  --header "Authorization: Bearer ${BOSS_ACCESS_TOKEN}" \
  --header 'Accept: application/json' \
  --data-urlencode "%24filter=name='AutoCash Flow Test'" \
  --data-urlencode '%24fields=autocashRuleSetId,name' \
  --data-urlencode '%24limit=2' \
  --data-urlencode '%24offset=0'
```


### Source and Verification Boundary

The ALM registration
maps the selected resource to receivablesAutoCashRuleSetsExtract
on ReceivablesAutoCashRuleSet. Its reviewed view exposes the requested fields,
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
94e63bc80908ad963ba8e32e005f4f2c4605b5eb; header BO 35a77a4cb5e04ff8338217e6790ad0a54920ca45;
extract view
blob 93fd89487b20839819b1a65de5af04d9792d898f. Live qualification on the selected test target returned
HTTP 200, one exact known inactive header, and terminal hasMore false. Literal
percent and escaped-apostrophe test names each returned items [] with hasMore
false; these names also had qualified empty FSM exports. These are targeted read
checks, not an import certification or a cross-set pagination test. Requalify
on target/build/principal/permission changes. Requests and sanitized findings
belong in the project workspace; test identities and returned IDs are not defaults.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Reference attachment supplied | Use for field shape, observed codes and counts only; never use as current absence proof or copy all rows into a new import |
| Fresh template required | Caller selects shared.setup-export.task-level-export through the active project workflow; preserve default template mode for format-only requests |
| Data coverage needed | Require a successful qualified setup-data operation and coverage evidence; a valid complete REST result decides first; only REST failure selects the automatic qualified FSM fallback; an empty CSV alone, template, unknown scope or failed export cannot prove absence |
| Evidence persistence | Caller retains sanitized environment identity, release, as-of time, resolver, normalized name, coverage decision and artifact fingerprints in the active project; exports belong under project/{project_id}/exports/financials/receivables/manage-autocash-rule-sets/ |
| Concurrent writer | Neither a read nor FSM merge supplies atomic create-only semantics; refresh changed evidence before submission and disclose the race; never silently turn CREATE into UPDATE |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.CHECK_REST_DUPLICATE | decision | 30 | reference_lookup | empty->ACASH.RESOLVE_REFERENCES;existing->ACASH.HANDLE_ERROR;failure->ACASH.CHECK_FSM_FALLBACK;blocked->ACASH.HANDLE_ERROR | ACASH.VALIDATE_INPUT | continue | Run find_autocash_rule_by_name first; valid complete zero is final empty, any exact name stops CREATE, and failed REST selects FSM only; apply the BOSS Query Parameter Wire Contract before issuing this read |
| ACASH.CHECK_FSM_FALLBACK | decision | 35 | evaluate_result | empty->ACASH.RESOLVE_REFERENCES;existing->ACASH.HANDLE_ERROR;failure->ACASH.HANDLE_ERROR;blocked->ACASH.HANDLE_ERROR | none | stop | Reach only from recorded primary REST-stage failure; caller automatically delegates the preauthorized exact-name data export, then evaluates verify_autocash_rule_name_available; a qualified zero is final empty; invalid fallback evidence blocks |
| ACASH.RESOLVE_REFERENCES | decision | 38 | evaluate_result | resolved->ACASH.CHECK_DEPENDENCIES;blocked->ACASH.HANDLE_ERROR;failure->ACASH.HANDLE_ERROR | none | stop | Enter only from a successful duplicate path; evaluate verify_autocash_duplicate_decision and applicable local package/set/link/audit receipts; require valid REST-empty evidence or REST-failure plus qualified FSM-empty evidence for this request; alternative paths are not AND prerequisites |
