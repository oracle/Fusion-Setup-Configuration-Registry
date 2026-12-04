# Memo line lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_memo_line_set | User supplies a set code or display name | Selected project, authenticated target, exact user value | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets | $fields=setId,setCode,setName and $filter on setCode or setName | Compare exact value across all returned pages in the setup language | Canonical SetCode, SetName, SetId for comparison | Use the routed target reference-set export for an exact positive mapping, or ask for disambiguation |
| find_memo_line_boss | Primary duplicate read after positive set resolution | Requested name, SetId, source language and qualified deployment | GET /api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesStandardMemoLinesView | $fields=memoLineSequenceId,name,setIdSet.setId with $limit=200 and $offset=0. Use $filter on exact name only if supported and qualified | Compare the exact source-language name and nested setId to the selected set on every page | Existing identity or qualified absence with RODS freshness evidence | Failed GET or inconclusive result selects FSM. If the route is known unavailable before selection, qualify the extract then ADF |
| find_memo_line_adf | BOSS setup read/extract is unavailable or infeasible | Exact base Name and resolved SetName | GET /fscmRestApi/resources/11.13.18.05/memoLinesLOV | finder=memoLineSearch;Name=<name>,SetName=<set name> and fields=MemoLineId,Name,SetName with onlyData=true, limit and offset | Match both exact values, under qualified language, visibility and date coverage | Existing identity or qualified absence, with source and scope | Transport failure, unqualified zero, malformed or incomplete result selects FSM data export |

Use the core REST client with separate raw query arguments. Preserve the literal
dollar prefix on BOSS parameters. Escape string literals according to the
selected API and let the client URL-encode once. Do not interpolate values into
a shell command. For ADF finder values containing ambiguous finder delimiters,
use the fallback. ADF exposes only MemoLineId for q filtering. Using q on Name
or SetName is unsupported. Advance offset by the actual returned page size
using each API's continuation contract (ADF hasMore; BOSS native next/hasMore
when present, otherwise qualify termination with a successful empty final page).
An empty page with hasMore true, repeated page, wrong
response shape or missing identity fields invalidates the read.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| qualify_memo_line_boss | Before choosing the primary read | Target's published BO/BV descriptor or registered extraction contract, access, completion watermark and set mapping | Prefer an available setup GET, then a completed RODS extract, only when it exposes base name and set with full requested coverage | Qualified source and duplicate decision, or infeasible reason | Use ADF if neither BOSS option is feasible |
| find_memo_line_export | Selected REST/extract attempt fails or its result cannot establish identity or absence | Newly completed shared task data export and process evidence for this environment | Inspect all AR_MEMO_LINE.csv headers and rows and match base Name and SetCode across dates | Existing, empty or unknown per requested parent | Existing blocks create, qualified empty permits preparation, unknown blocks the batch |
| resolve_memo_line_references | A reference is requested | Current target setup exports or validated reference-data receipts in the project | Resolve exact code/name, set, language, effective date and relevant BU/ledger from the owning setup | Canonical set, tax code, UOM, tax category, rule name/set or invoicing ID, BU/ledger/valid account combination, language or flexfield mapping as applicable | Ask only for ambiguous business choices. Missing target evidence blocks the affected choice |

### Selecting the primary source

The Receivables Setup v1 module registers receivablesStandardMemoLinesView
against ReceivablesStandardMemoLine / receivablesStandardMemoLinesExtract.
Its RODS projection has a translated name and the setIdSet.setId accessor.
Resolve the selected set once, preserving its ID losslessly, including zero.
Use the core REST client's BOSS adapter with the selected target and BOSS
scope. For names containing quote or filter metacharacters, omit the optional
filter and compare the safely paged projection locally. When the collection
is unavailable before execution, a supported project extraction may read this
same registered BV with its name, source language and set accessor. Require
complete rows and a current replication watermark for absence. The simplified
MemoLine named extraction over memoLineList omits the set, and the translation
collection alone also lacks the parent set. Neither can qualify absence.
If no usable BOSS route exists, select ADF. After a selected REST read fails
or yields unknown, proceed directly to FSM. [Oracle business object](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreReceivablesSetup_ReceivablesStandardMemoLine.html) · [ADF finder and response](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-memolineslov-get.html)

A positive exact match blocks CREATE. Accept REST zero only with evidence
that the principal and view cover the base language, requested set, future
and ended rows, and the finder actually honors the criteria. Qualify with
known target controls or a verified deployed view contract. A transactional
LOV in the session language can hide existing setup. A zero from such a view
selects FSM. Same-name rows in another set do not establish a duplicate.

### FSM fallback and package references

The caller automatically delegates an explicit **data** export to
shared.setup-export.task-level-export with the manifest's task, offering and
functional area and its data-mode option. Use an unrestricted task export
with full set/date coverage unless an exact supported filter has been
qualified with target controls. Require a completed process, task identity,
authorized visibility, known scope, intact ZIP, expected business-object
metadata and parseable CSV with unique headers and nonblank identity cells.
A header-only data result needs positive evidence of scope and completeness.
A template, failed/partial export, stale attachment, or an unverified empty
file cannot prove absence. Record the REST failure, selected source, process
ID, target, scope, time, fingerprint and counts. Use a new project export
path on each run.

The FSM import service resolves SetCode and checks its alternate key with Name
and SetId. It reuses identifiers on a match and generates new identifiers
otherwise. It resolves scheduling rule name and set before import, and resolves
BU, ledger and revenue segments for reference accounts. Compare a supplied
account with the ledger chart and enabled combination; creating an account
combination is outside this task. Exact label-to-ID evidence is required for
Invoice in Advance or Invoice in Arrears. The UI's choice index is not the
InvoicingRuleId. The reviewed service implementation is MemoLineTemplateServiceAMImpl.importData.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.CHECK_BOSS | decision | 30 | reference_lookup | empty->SML.REFERENCES;existing->SML.ERROR;infeasible->SML.CHECK_ADF;failure->SML.CHECK_FSM | SML.INPUT | continue | Resolve the set and qualify BOSS GET then RODS for the requested keys. On a failed selected read go directly to FSM |
| SML.CHECK_ADF | decision | 40 | reference_lookup | empty->SML.REFERENCES;existing->SML.ERROR;failure->SML.CHECK_FSM | SML.CHECK_BOSS | continue | Use find_memo_line_adf only after BOSS infeasibility. An inconclusive result is failure |
| SML.CHECK_FSM | decision | 50 | evaluate_result | empty->SML.REFERENCES;existing->SML.ERROR;unknown->SML.ERROR | none | stop | On a failed primary decision evaluate the caller's fresh fallback data export using find_memo_line_export |
| SML.REFERENCES | step | 60 | evaluate_result | resolved->SML.READINESS;blocked->SML.ERROR | none | stop | Enter only after a qualified empty outcome. Require selected-source absence for every key and positive target reference receipts for all requested choices |
