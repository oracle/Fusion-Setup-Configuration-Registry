# Scoring Data Points input validation

Run Book owns input collection and orchestration. core.data-loader owns package processing, immutable preview, approval and Fusion writes. This task supports updates to existing IEX scoring data points only. Sources below establish authored scope and transport; live import qualification remains open.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | operation=update | Ask for the requested enabled-state change | Reject create, insert, clone, upsert, delete and rename; no insert fallback | Every request |  |
| Existing identity | Exact nonblank ScoreCompName | Stop before candidate | Resolve one existing primary target using fresh exact-task export evidence from the authorized environment | Every update | find_existing_scoring_data_point |
| Requested state | Explicit ActiveFlag Y or N | Clarify; do not default or clear | Enabled maps to Y and disabled to N in reviewed UI binding; import enforcement remains unqualified | Every update |  |
| Environment and source | Authorized target/release, active Run Book task, authoritative same-task template and fresh baseline | Stop before candidate | Use shared.setup-export.task-level-export; verify terminal export results and metadata task identity | Every update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Customer shape | Accept only operation, ScoreCompName and ActiveFlag as mutation input; other envelope/context fields are supplied by the invoking workflow | Every update |  |
| State | Require nonempty explicit Y/N; reject null, blank, unexpected values and conflicting duplicates | Every update |  |
| Immutable identity | ScoreCompName identifies an existing record and cannot be renamed; zero or multiple exact matches stop the whole request | Every update | find_existing_scoring_data_point |
| Preservation | Preserve all other primary transport values and every translation parent/language row; reject caller-authored changes to those fields | Every candidate |  |
| Package width | Preserve authoritative member set, exact ordered headers and explicit trailing blanks; every CSV row must have exactly its header width | Every candidate |  |
| No-op | If the explicit requested flag equals baseline, report no change and stop before submission | Every update |  |
| Bulk | Validate every identity/value and reject conflicts before any package submission; bulk execution capability remains unqualified | More than one requested target |  |

## Complete transport inventory

| Entity | Exact headers in order | Ownership |
|---|---|---|
| ORA_IEX_SCORE_COMP_TYPE | ScoreCompName, ScoreCompValue, ActiveFlag, JtfObjectCode, FunctionFlag, Description, MetricFlag, DisplayOrder, CreatedBy, LastUpdatedBy | ScoreCompName immutable selector; ActiveFlag only mutable business field; preserve remaining values |
| ORA_IEX_SCORE_COMP_TYPE_TRANSLATION | ORA_IEX_SCORE_COMP_TYPE.ScoreCompName, Language, SourceLang, ScoreCompName, Description, SecurityGroupId, CreatedBy, LastUpdatedBy | All eight columns preservation-only; first is the synthesized parent transport link, not an additional metadata attribute |

Ten primary plus eight translation headers cover 18 transported columns; metadata declares 17 attributes plus the synthesized child parent-reference column. Do not reduce the authoritative template to a one-column CSV. SQL/function text is opaque preservation data. Audit values are service-owned and never user inputs. Retain original audit values in the baseline evidence, but leave CreatedBy and LastUpdatedBy blank in generated import rows, as the packager does. Preserve every other business value and distinguish application-generated audit changes during reconciliation.

## Source register

| Source ID | Authority | Supported claim and limit |
|---|---|---|
| SDP-SCOPE | Explicit approved update-only business requirement | Only existing-record ActiveFlag updates; no creation artifacts; no scope expansion through an evidence override |
| SDP-EXPORT-RESOLVER | Shared task-level export contract, native local-lookup table standard and reviewed shipping manifest/normalize implementation | Resolve exact existing ScoreCompName against a successful process-bound current-data export locally; provenance/freshness belongs to invoking workflow; import and consumer qualification remain independent |
| SDP-DESIGN | Reviewed exact-task product-design row; full provenance retained in the developer evidence register | Exact task row states only enabled-flag updates are supported; design evidence, not server-whitelist proof |
| SDP-TRANSPORT | Fresh approved same-task current/template exports and ASM_SETUP_CSV_METADATA.xml | Exact task, two entities, ordered headers, name key and translation links; export visibility is not write permission |
| SDP-HELP | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/data-points-for-collections.html | Review and disable predefined data points |
| SDP-CODE | ScoreComponentServiceAMImpl.importData, IEXScoreCompTypesVO/EO, translation VO/link; 26D source 11.13.26.10.0_261118.1800 and reviewed pinned FPHDEV 261118.1800.S | Exact IEX migration chain; AltKey resolution and generic MigratorHelper.readXML delegation; no explicit ActiveFlag-only whitelist in inspected method |
| SDP-UI | ScoreCompTypeCreate.jsff and ScoreCompTypeCreatePageDef.xml ActiveFlag1 | Predefined-record control locks and exact Y/N checkbox mapping; UI semantics are not import rejection evidence |
| SDP-EDM | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/iexscorecomptypesb-12858.html ; https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/iexscorecomptypestl-12861.html | Base ID and child ID/language keys; preserve translated values and consumer relationships |

Current-data exports came from a 27A pod; this does not establish 26D live qualification. No specific target identity, environment credentials or exported definition rows belong in this portable skill.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_INPUT | step | 1 | validate_input | success->SDP_TARGET;failure->SDP_ISSUES | none | stop | Every request; validate fresh process-bound exact-task baseline provenance and structure before local target evaluation; SDP-SCOPE, SDP-TRANSPORT, SDP-UI, SDP-EXPORT-RESOLVER |
