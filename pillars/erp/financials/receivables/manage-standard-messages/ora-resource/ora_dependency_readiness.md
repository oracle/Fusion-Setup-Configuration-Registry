# FSM package and dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Selected project and task | Verify current target, task code, privileges, CSV support and Run Book scope. |
| 2 | Duplicate and reference decisions | Clear every Name and resolve active Type and applicable installed languages. |
| 3 | Template and payload | Get the current target task template and build a new candidate using reviewed inputs only. |
| 4 | Candidate verification | Validate the exact rows, linked keys, member schema, project path and SHA-256 for Data Loader. |
| 5 | Target comparison | Compare the exact candidate against the selected target and verify concurrent writes to the proposed names are controlled through import completion. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sm_type | Active Receivables standard message type | Yes | Every message | Verify | Qualified selected-target lookup values | resolve_standard_message_type | The displayed Type is a lookup label | Resolve the exact active type code before composing CSV | TextUseType |
| sm_language | Language and import-session qualification | Conditional | Additional language text requested | Verify | Target installed-language and session evidence | resolve_standard_message_languages | The child is keyed by parent Name and Language | Use the target's Oracle language codes | Language and SourceLang |
| sm_package | Current target template and matching create candidate | Yes | Every candidate | Verify | Current target template, normalized design, duplicate evidence and completed FSM comparison | | The FSM service identifies a parent by Name and can update matches | Validate file and row contents, target comparison and concurrency control before preview | Target, task, archive digest, comparison receipt and findings |

## FSM package contract

Use a header-only target task template. Verify metadata ObjectType TASK
and ObjectShortName AR_MANAGE_STANDARD_MESSAGES and preserve
ASM_SETUP_CSV_METADATA.xml byte for byte. The batch is StandardText and the
service is
`oracle.apps.financials.receivables.collectionSetup.standardMessages.standardMessageService.StandardMessageService`.
The package contains exactly the control XML and the two CSV members below.
The translation file joins by the prefix column, with one additional row per
explicit language. Preserve that file even when it has only the header.

| CSV member | XML node path | Construction |
| --- | --- | --- |
| AR_STANDARD_MESSAGE.csv | /StandardTextVO/StandardTextVORow | Name → Name, Type → TextUseType, From Date → StartDate, To Date → EndDate, Message → Text. TextType and DFF columns stay blank for the standard UI inputs. |
| AR_STANDARD_MESSAGE_TRANSLATION.csv | /StandardTextVO/StandardTextVORow/StandardTextTranslation/StandardTextTranslationVORow | AR_STANDARD_MESSAGE.Name → exact parent key, plus Text, Language and SourceLang. Supply only explicitly requested additional language versions. |

Preserve each target CSV's complete header and column order. Populate only
the listed business fields and parent link. Keep CreatedBy, CreationDate,
LastUpdatedBy, LastUpdateDate and LastUpdateLogin columns blank so the candidate
carries no audit values. Use the YYYY/MM/DD FSM date format and a UTF-8 CSV
writer that quotes fields. Limit each CSV to 10 MB before packaging. Use the
reviewed design as the source of every candidate row. [Oracle CSV package format](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

The [offline builder](../scripts/build_standard_message_package.py) takes the
initialized project root, current header-only template under `exports/`,
normalized JSON under `artifacts/` or `blueprints/`, and a new ZIP destination
under `artifacts/`. Run it with `--help` for the CLI. Pass a nonempty JSON array
of objects with `name`, `type_code`, `from_date`, `message` and optional
`to_date`. Use `import_language` and `translations` only when requesting
additional language versions. Each translation has `language` and `message`.
The caller supplies the evidence for codes, languages and duplicate decisions.
The builder creates the local candidate on platforms with no-follow directory
descriptors and exclusive publication through the
[Receivables candidate ZIP helper](../../manage-receivables-lookups/scripts/receivables_candidate_zip.py).
Treat an unsupported filesystem operation
as a preparation blocker and use a supported workspace for the same contract.

Storage lineage is AR_STANDARD_TEXT_B for the parent, AR_STANDARD_TEXT_TL
for language rows and the AR_STANDARD_TEXT session-language view used by the
task. The 26D public table catalog was checked for the task. The directly
available translation table entry was 26A and the session-language view entry
was 25D. The 26D BOSS documentation, ALM source and migration view establish the
current mapping. [Oracle translation table](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/arstandardtexttl-30013.html) · [Oracle session-language view](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/arstandardtext-4618.html) · [Oracle 26D business view](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreReceivablesSetup_ReceivablesCustomerStatementStandardMessage.html)

## Target comparison before preview

1. Verify with the target owner that the Run Book or the target's existing setup change controls cover competing writes to all proposed Names. Start that control before the comparison and keep it in effect through Data Loader's terminal import status. FSM import can update matching names. Block the create batch if the control cannot be established. [Oracle setup data import behavior](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html)
2. In the selected target's Setup and Maintenance, open Manage Standard Messages and choose **Actions > Compare Setup Data > Create New**. Have a qualified operator upload the exact candidate ZIP as **Configuration 1** and choose **Data in this environment** for **Configuration 2**. Use the full task scope. Submit the comparison and capture the completed process and its detailed reports. [Oracle task comparison procedure](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/compare-task-setup-data.html)
3. Set the result filter to **All**. Require successful processing with zero failed objects, and zero rows **In Both with Mismatch** or **Identical in Both** for candidate objects. In **Only in Configuration 1**, verify one row with the reviewed values per exact parent Name and per explicitly requested `(Name, Language)` pair, including the link and text for each translation. Compare the reported source-only counts to the candidate row counts. With a header-only child file, expect zero source translation rows. Rows **Only in Configuration 2** are outside the candidate. Treat missing requested rows, unavailable required detail or unexpected source rows as inconclusive and block the preview. [Oracle comparison results](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/setup-data-comparison-results.html)
4. Register the selected target, task, uploaded archive SHA-256, uniquely named comparison process, process timestamp, result reports, per-key decisions and active concurrency control. Include the process ID when available. Bind the evidence to the exact Data Loader preview. Invalidate it if the control lapses or the target or ZIP changes. The comparison qualifies the archive for preview. After the approved Data Loader import, verify persistence from a fresh FSM data export and reconcile each requested Name and `(Name, Language)` pair.

Use **Actions > Download > Comparison Report** to verify exact rows and counts,
including identical rows when the grid hides that column. In
`ComparisonResultsSummary.xml`, identify each object by `NodePathBoShortName`
and check `Source1Count`, `MismatchCount` and `MatchCount` separately. Use the
source-only detail for parent and translation values. In the parent discrepancy
detail, `FsmRowIdentifier` carries the exact Name when the Name column is blank.

The comparison and concurrent-write control establish that the requested
operation is within this skill's create scope. Keep this route blocked when
either is missing, including when a generic Data Loader validation waiver exists.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.PACKAGE | decision | 80 | resolve_dependency | ready->SM.GATE;blocked->SM.ERROR | SM.DESIGN | stop | Require the target template, qualified references, successful source-only comparison of the exact candidate ZIP and active control of concurrent writes to proposed Names |
