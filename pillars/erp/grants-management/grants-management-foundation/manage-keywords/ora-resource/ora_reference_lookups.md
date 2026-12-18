# Keyword Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_create_languages | Create when verifying generated translations or when the qualified native field mapping requires a source code | Selected target and optional source language | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client. Use REST-Framework-Version 9, onlyData=true, and paginate until hasMore=false | LanguageCode, Description, InstalledFlag, ActivationStatus | Require unique nonblank Fusion codes. Use the exact rules under Native Translation Handling | Verified target catalog and source code when needed | Hold dependent preparation or verification on denied, incomplete, conflicting or unresolved evidence |
| verify_keyword_identity | Authorized operation-specific identity verification when KeywordId is required | Routed target/session language, exact full Name and retained identity baseline; core.fusion-api.rest-api-client standard Fusion GET workflow | GET /fscmRestApi/resources/11.13.18.05/grantsKeywords?limit=100&offset=0; continue offset/limit until hasMore=false; item GET uses the returned KeywordId | KeywordId, KeywordName, Description, FromDate, ToDate, hasMore, count, offset and limit | Match the exact full Name without trimming or case conversion over the complete required scope. Another-case sibling is a distinct Name, not an exact match or ambiguity; another-spacing sibling is distinct too. Verify new or retained identity and unchanged sibling identities only from actual GET observations; deduplicate repeated KeywordId only when values agree. No mutation is derived from GET metadata | Actual identity/readback evidence, target/language/completeness provenance or a precise unavailable/incomplete/ambiguous result. This does not replace the native baseline or value-verification export | Failed access/transport is KWD.LOOKUP_UNAVAILABLE; missing pages/fields/scope is KWD.LOOKUP_INCOMPLETE; multiple distinct exact identities is KWD.REFERENCE_AMBIGUOUS. Never infer an internal ID from native Name/CSV data |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_keyword_by_exact_name | Inspection, configuration baseline and post-processing value verification | Completed authorized populated shared.setup-export.task-level-export result for ORA_GMS_MANAGE_KEYWORDS, selected target/language, native metadata and both CSV members with acquisition evidence | Evaluate supplied native artifacts locally, using the native package member/header contract below. Confirm data acquisition mode/completion, actual returned authorized scope and freshness; template-only is not a baseline. Retain current, future and expired definitions plus relevant translation rows. Match full KeywordName literally without trimming or case conversion; another-case sibling is a distinct Name, not an exact match or ambiguity, and another-spacing sibling is distinct. Separately retain case/space-related sibling facts for operation-specific qualification. Conflicting/repeated exact-key rows are ambiguous; never silently collapse them | Exact match classification, complete saved business values, native alternate key, relevant language/sibling rows and target/task/language/completeness provenance. KeywordId is not present in native CSV; use verify_keyword_identity only when identity proof is required | Complete zero in an actual completed data acquisition is verified absence. Missing/failed acquisition is KWD.LOOKUP_UNAVAILABLE; template-only, missing fields/completion/scope or unreadable partial package is KWD.LOOKUP_INCOMPLETE; wrong task/BO/member contract is KWD.FSM_UNQUALIFIED; conflicting exact matches are KWD.REFERENCE_AMBIGUOUS. No first-match selection or relaxation of explicit restrictions |
| verify_keyword_fsm_contract | Before automatic Create/Update source preparation | Completed current-target native task CSV ZIP and complete authorized data baseline supplied by shared.setup-export.task-level-export, exact spacing confirmation and before-state identity evidence when applicable, and any remaining required operation-specific proof | Evaluate the artifact supplied by the owning export workflow locally; do not initiate acquisition within this resolver. Require exact task ORA_GMS_MANAGE_KEYWORDS, BO ORA_GMS_GRANTS_KEYWORD and the native package contract below. Apply Native Preparation Scope to every requested row and the complete saved and requested Name sets. Preserve exact Name bytes and apply the Native Translation Handling contract | Verified member/header/field/key/date/presence contract with target/task evidence and required post-import verification | Return KWD.SPACING_CONFIRMATION_REQUIRED when spacing confirmation is the only missing Name decision. Return KWD.FSM_UNQUALIFIED for a package mismatch or missing operation-specific proof still required under Native Preparation Scope. Identify the affected scope and missing facts |

## Native Preparation Scope

| Operation | Evidence Required Before Data Loader Preview |
|---|---|
| Ordinary Create | Verify the current-target native contract and complete baseline. Every Create must have zero exact saved matches. For an unpadded Name with no related saved or requested Name and no unresolved native-key equivalence, the baseline and package checks suffice. No prior test import or independent readback is required |
| Ordinary exact-name Update | Verify the current-target native contract and complete baseline. Require one exact saved match, an unpadded Name with no related saved or requested Name and no unresolved native-key equivalence. Carry all saved fields forward and overlay only supported requested Description/active-date changes. No prior test import or independent readback is required |
| New-name batch with distinct-case or ASCII-space variants, or a padded Create | Compatible retained import and independent readback evidence on the selected target/schema satisfies the documented new-name Create branch when all requested exact Names and saved case/space-related siblings are absent. For intentional spacing without that evidence, apply the confirmed spacing rule below. Preserve the exact quoted Name bytes |
| Separate single lowercase ASCII Create beside one saved uppercase ASCII spelling | Require zero exact matches, one unpadded case-only saved sibling, no saved spacing-related sibling, and compatible retained separate-import and independent readback evidence of a distinct new KeywordId and unchanged saved sibling identity and values. This matched branch needs no qualification waiver |
| Confirmed intentional leading or trailing ASCII spaces (U+0020) | Explicit confirmation for the affected exact Names allows Create or exact-name Update to proceed to Data Loader preview without prior spacing-specific import proof. Applies to padded Names and Names with saved or requested siblings differing only in surrounding ASCII spaces. Use zero exact matches for Create or one exact saved match for Update. Record the exact spellings and retain before-state values and KeywordIds of saved related rows and the exact Update target through verify_keyword_identity. Keep independent checks for unresolved case, Unicode, or collation behavior. Approval of the exact archive and independent spacing verification after processing remain required |
| Other uncertain native-key matches | Unverified case relationships (including ones combined with spacing), Unicode equivalence or other collation differences that affect matching still require matching operation-specific native-key proof. For an Update requiring proof, establish that only the exact selected KeywordId changes and sibling identities and values are preserved |

Check case and spacing relationships separately from literal Name matching.
Exclude the one exact saved Update target from its sibling check. For branches
that require operation-specific proof, bind the controlled import and
independent readback to the selected target, native schema and exact operation
shape. Missing proof returns KWD.FSM_UNQUALIFIED at KWD.NATIVE. Preserve valid
Name input and report which native behavior remains unverified.

Accept explicit confirmation from the original request or a later reply that
clearly identifies the affected rows. If compatible evidence already covers the
spacing behavior, proceed using that evidence. Otherwise, when the spacing is
the only unresolved Name decision, ask once whether to keep the exact spelling.
Show the exact Name with visible delimiters and leading/trailing space counts.
Keep the confirmation in the change plan and Task Hook context. A Name or
operation change requires confirmation for the changed intent.

## Spacing Verification After Import

For spacing-dependent changes, obtain a fresh completed native data export and
independent read-only KeywordId evidence after terminal processing. Compare the
exact full Name, including the leading and trailing space counts, with the
approved archive. For Create, verify a new distinct KeywordId and the expected
values. For Update, verify the same KeywordId and only the intended changes.
Compare all affected saved sibling identities and values with the before-state,
allowing only changes explicitly included in the approved archive. If a Name
was trimmed, a sibling was changed unexpectedly, or the readback is inconclusive,
report the observed outcome and keep the affected operation unverified.

## Workflow-Owned Acquisition

| Situation | What Happens |
|---|---|
| Native schema or complete baseline is needed | The invoking workflow requests shared.setup-export.task-level-export for the selected task/target, explicitly selecting data for a populated baseline. Task nodes evaluate the completed result, never initiate acquisition or choose a direct REST/browser export fallback |
| Native source or verification artifact is missing, failed or incomplete | Return KWD.LOOKUP_UNAVAILABLE or KWD.LOOKUP_INCOMPLETE as appropriate; stop dependent findings and return an implementation-owned next step through the owning acquisition workflow. Do not fabricate data, silently reuse stale evidence or invoke private framework functions |
| Completed package is supplied | Establish authorized provenance, exact target/task/schema binding, integrity and baseline completeness. Check the applicability and freshness of retained proof only for operation shapes that require it. A template supplies schema only; completed data supplies baseline values. Actual returned scope matters, not an assumed server-side filter |
| Export or persistence owner refuses an operation | Propagate its actual stage/failure and safe diagnostics; do not override approval, path, overwrite or persistence guards. Shared implementation issues are tracked separately and are not certified resolved by this task's routing |

## Observed Native Package Contract

Native template/data exports define the representation below. Historical
controlled imports and independent readback document the observed behavior for
the tested scope. Apply the preparation evidence rules above to the current request:

- Retain `ASM_SETUP_CSV_METADATA.xml`, `ORA_GMS_GRANTS_KEYWORD.csv` and
  `ORA_GMS_GRANTS_KEYWORD_TRANSLATION.csv` in the package. Preserve native
  metadata and all member headers; do not construct an archive from a lone CSV.
- The base CSV header order is `KeywordName`, `Description`, `EndDateActive`,
  `StartDateActive`. Map business Name to `KeywordName`, Description to
  `Description`, To Date to `EndDateActive`, and From Date to `StartDateActive`.
- KeywordId is separately obtained identity evidence only; do not add it as a native CSV column. A native export does not establish KeywordId; use verify_keyword_identity when that claim is required.
- Omitted Update business fields keep their saved values in the complete native CSV row. Do not omit their columns or encode omission as a blank; explicit optional clears remain outside qualified automatic scope.
- Native metadata declares Name/Description as string attributes and both
  active-date fields as date attributes under `/KeywordVO/KeywordVORow`.
  Exported nonblank dates use `YYYY/MM/DD`; serialize logical calendar dates
  into that format, with no assumed timestamp, locale conversion or FBDI format.
- Observed CSV bytes are UTF-8 without a BOM, LF terminated and quote every
  field. Exported absent Description and EndDateActive values are `""` CSV
  fields. Controlled native Create tests accepted this representation and
  independent readback returned null for the omitted optional fields. Preserve
  every omitted Update field by overlaying the explicit change onto the saved
  full baseline. No blank Update clear, omitted-column PATCH, or importer
  default is established by these tests.
- The translation CSV header order is `ORA_GMS_GRANTS_KEYWORD.KeywordName`,
  `Description`, `KeywordName`, `Language`, `SourceLang`. The first column is the
  parent keyword reference. Keep the member and its exact header. Controlled header-only definition tests and round-trip exports retained existing rows in the tested scope. Apply Native Translation Handling to the actual target, package and requested operation.
- Qualified same-batch new-name Create preserves distinct lowercase/uppercase
  Names and leading/trailing U+0020 spaces in quoted UTF-8 CSV fields as distinct
  new identities. All requested exact Names and already-saved case/space-related
  siblings must be absent in the complete baseline for this qualified branch.
  Preserve surrounding spaces as significant Name characters; reject only
  empty/whitespace-only Names, not nonblank padded Names.
- Separate single Create of an unpadded lowercase ASCII Name beside one saved
  unpadded uppercase spelling is qualified by separate-import and complete
  saved-state evidence on the matched target/schema. Require zero exact matches,
  one case-only sibling and no saved spacing-related sibling. Create a distinct
  new KeywordId and verify the sibling's original identity and values unchanged.
  Retained compatible evidence satisfies this branch without a qualification
  waiver; a catalog flag or caller boolean does not. Preserve normal source
  validation, immutable approval and independent saved readback.
- Exact-name Updates carry forward the full saved row and retain its identity.
  Apply Native Preparation Scope and Spacing Verification After Import to
  padded Names and spacing siblings. Broader Unicode, collation and unquoted-field
  parsing behavior are not inferred.

Oracle's CSV package guidance requires preserving all member files, using a
header-only member where its data is excluded, and retaining the exported value
formats. The export artifact remains authoritative for the selected target.
Requalify a changed native schema rather than silently rewriting columns.

## Native Translation Handling

**Create.** In authorized preparation, call `resolve_create_languages` only when qualifying translation generation or when the native mapping needs a source code. Record the target, lookup time, returned activation status, and the source selection. `InstalledFlag=B` identifies the base language and `I` identifies an additional installed language. Resolve an explicit source language to a unique base or installed row by exact Fusion code or exact catalog description. When a code is needed and none was supplied, use the sole base language. If that default is unavailable, request an explicit installed language. Reuse a complete lookup only within the same validation run, target, identity, operation scope and language context. Separate runs reacquire the catalog when needed. Task Hook validates the retained evidence locally.

Keep every required native translation member and its exact header. Prefer a header-only member when the task, target release and template evidence establishes that Fusion generates the required rows. When task-specific evidence requires an explicit source row, add exactly one linked row per affected new parent under the exact verified parent key. Set both `Language` and `SourceLang` to the resolved source code. Use the task's native source-row field mapping. Hold an unqualified package shape or source selection. In a separately authorized qualification, pass a candidate archive through the owning Data Loader validation, preview and approval. Reconcile any prior submission before preparing and approving changed bytes.

**Update.** Use a completed, populated FSM baseline with verified target, task, release, export time and digest. Match the full saved parent key and select the exact existing row by its saved `Language`. Keep the parent key, translated names, `Language` and `SourceLang` fixed. Reject key changes and renames before package preparation. Map an explicitly requested supported text change using the verified native member headers and parent links. For a requested change to the parent and its saved source row, include both exact rows and apply the same text to the requested field in each. Carry all other saved values forward except for separately requested supported changes. Include only the rows in the plan and the parent or ancestor rows required by the native structure. Retain required headers, reject duplicate keys, unplanned rows and unexpected field changes, and leave members header-only when the plan has no data rows for them. Hold missing or ambiguous saved rows, invalid mappings and known effects that conflict with the request. Use fresh readback to verify preservation after the import. Prior import results are not required to approve a payload that passes these checks. Use the saved language identifiers on Update. Resolve create languages only for verified new parents, including within a mixed archive.

**Readback.** After terminal processing, obtain a fresh populated task export through the owning workflow. On create, verify the actual saved languages, source links and text against the qualified expected behavior and applicable target catalog. Catalog data establishes installed languages, while the populated export shows saved rows and text. On update, verify the requested text on the same saved parent and Language key, and compare all unrequested parent and translation values and linkage with the complete baseline. Missing rows or unavailable comparison leave verification pending. Report the exact difference and reconcile saved state through the owning workflow before any retry.

## Native Source-Row Mapping

Link an explicit source row to its approved parent using the KeywordName. Mirror the exact KeywordName bytes and Description from the approved parent row.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Bound project and export destinations | Use authoritative FSCR project_id, initialized selected project root and matching task/environment. Before acquisition/writing and at preparation/handoff, require the owning workflow to validate canonical containment. Export ZIPs and export logs, including resumed downloads and failed-process logs, stay beneath project/{project_id}/exports/ for that selected project. Reject outside-project/export-root destinations, traversal escapes, escaping symbolic links and unapproved overwrite/version conflicts with KWD.UNSAFE_PATH; a string-prefix assertion is insufficient. Never forward an output override that widens scope or fall back to /tmp, source folders or another project. Missing/conflicting/uninitialized project context is KWD.MISSING_CONTEXT and implementation-owned; do not ask again for already-bound context, guess a project or create one |
| Evidence destinations | Use only the same bound project's locations declared by the owning artifact/state workflows; apply their canonical path, version and overwrite checks. Retain Data Loader's in-memory/session-material restrictions; do not persist extra captured payload, preview or approval copies. Missing or failed owner checks stop affected work; this task introduces no writer or filesystem-enforcement claim |
| Target and scope | Use the invoking workflow's exact task, target and authorized scope; confirm acquisition mode/completion, processing language, required native members/fields and evidence freshness. A complete empty data acquisition is valid; template-only or failed acquisition is not empty |
| Identity versus values | The complete native export supplies business values and the exact Name alternate key. KeywordId is separate GET evidence only; never invent it or claim an internal ID is verified by CSV alone |
| Filters and language | A Name filter may not be server-enforced. Record the actual returned scope and evaluate only authorized data. Preserve relevant translation rows as baseline/verification evidence without treating their presence as an instruction to maintain them |
| Reference freshness | Use a complete baseline current for the preparation window and a fresh completed native data export for verification. Before approval, refresh known drift through its owner. After exact-artifact approval, follow Data Loader integrity-only continuation rather than rebuilding from mutable sources |
| Runtime facts and evidence | Hand durable runtime facts to the invoking project workflow's artifact/state services. Inherit their destination, version/overwrite approval, persistence, redaction and registration controls. Never embed tenant rows, URLs or credentials in reusable sources or manufacture evidence receipts |
| Actual persistence failure | Classify as artifact_persistence; retain the owner's safe stage/diagnostic and known processing outcome, mark required missing evidence Not assessed and stop dependent completion/handoff. Never report unsaved evidence as persisted or replay an import to repair evidence |
| Execution ownership | Do not call internal framework Python functions, add task-local exporter/writer code, bypass a failed owner guard or substitute a direct REST/UI configuration route. This contract delegates workflow ownership; it does not certify an unreviewed framework writer |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.CATALOG | decision | 20 | evaluate_result | complete->KWD.NAMES;unavailable->KWD.RETURN_ISSUES;incomplete->KWD.RETURN_ISSUES;ambiguous->KWD.RETURN_ISSUES;contract_mismatch->KWD.RETURN_ISSUES;artifact_failure->KWD.RETURN_ISSUES | KWD.INPUT | stop | Evaluate supplied native acquisition locally through find_keyword_by_exact_name. Require completed authorized data, scope and native member/header contract; template-only is incomplete. Propagate actual owner acquisition/persistence failure; no API request or automatic substitute lookup occurs in this node. Distinguish complete zero from unavailable/incomplete state |
| KWD.INTENT | decision | 30 | evaluate_result | read->KWD.READ_DONE;create_absent->KWD.DEPENDENCIES;create_existing->KWD.CREATE_EXISTS;update_found->KWD.DEPENDENCIES;update_absent->KWD.RETURN_ISSUES;ambiguous->KWD.RETURN_ISSUES | KWD.NAMES | stop | Use authoritative FSCR inspection/configuration binding, never a mandatory user selector. Inspection returns read including zero when only another-case sibling exists. Configuration returns create_absent for zero exact matches and update_found for changed or identical exact matches; identical handling is inherited from FSM. Only explicit create-only plus an exact match returns create_existing with KWD.CONSTRAINT_CONFLICT. Only explicit update-only plus zero exact matches returns update_absent with KWD.REFERENCE_NOT_FOUND; it never selects another-case sibling or a differently spaced Name. Missing/conflicting binding is KWD.MISSING_CONTEXT, not an intent question. Conflicting/repeated exact-key native definitions or separately observed multiple exact identities are ambiguous; another-case or another-spacing sibling is not |
| KWD.NATIVE | decision | 50 | evaluate_result | qualified->KWD.DEFAULTS;spacing_confirmation_required->KWD.RETURN_ISSUES;unqualified->KWD.RETURN_ISSUES | KWD.DEPENDENCIES | stop | Evaluate owner-supplied evidence locally through verify_keyword_fsm_contract. Apply Native Preparation Scope and Native Translation Handling to each requested row using the complete current-target baseline and native package. Ordinary Create and ordinary exact-name Update reach KWD.DEFAULTS without prior test import or readback. Explicit confirmation of intentional ASCII spacing also reaches KWD.DEFAULTS without prior spacing-specific import proof when the other checks and required before-state evidence pass. If only confirmation is missing, return KWD.SPACING_CONFIRMATION_REQUIRED for the affected exact Names. Accept the qualified same-batch new-name Create branch and the matched separate single lowercase ASCII Create beside one saved uppercase ASCII sibling without a qualification waiver when compatible proof covers the shape. Other unresolved case or equivalence issues still require operation-specific native-key evidence. Missing required proof returns KWD.FSM_UNQUALIFIED, never a Name collision. Data Loader owns exact-artifact approval and spacing-dependent completion requires independent readback |

## Oracle References

- [Grants Keywords GET](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-grantskeywords-get.html).
- [FSM setup-data update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html).
- [Export and import CSV file packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html). This is the latest accessible public guidance verified for this topic; a newer native export release does not prove identical import semantics.
