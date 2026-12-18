# Engagement coverage and native baseline qualification

Learning Records uses an independent administrator result to check the native record. An operator can use a qualified Redwood export or another already authorized source with the required fields. The bounded engagement reader can verify visible positive matches. Negative results require evidence of the caller’s complete scope. Learning Records owns field comparison, Learning security owns visibility evidence, and the BI administrator owns the installed report.

## LR-NEGATIVE-ENGAGEMENT

A zero visible result is an observation. To conclude no applicable engagement,
qualify every row below for the exact environment, principal, learner/item pair,
business date and observation window. A role name or a positive control alone
does not meet these requirements.

| Requirement | Evidence required | Existing bounded reader limit |
| --- | --- | --- |
| Caller method access | Current grant/method-permission evaluation identifying FULL_ACCESS or the applicable administrator mode, with provenance and observation time | Core role-access-check declares a capability but provides no executable grant-mode resolver |
| Exact data scope | For filtered administrator modes, current learner-data and item/catalog permissions for the exact pair; for FULL_ACCESS, evidence that the qualified deployed query applies that mode | Seeing another learner's record does not establish this pair's visibility |
| Effective joins | Applicable assignment, item, translation and profile rows for the selected date; characterize inner-join exclusions and historical/future coverage | A single-date finder result does not establish intervals or the completeness of excluded rows |
| Engagement semantics | Explicitly define applicable types/statuses; distinguish excluded, unknown and missing states | The administrator description covers voluntary/required assignments and ignores recommendations; it is not an unrestricted native-record export |
| Complete result scope | Exact identity filters, all visible pages, stable totals, no errors/duplicates and bounded-query completion | Pagination completes only the caller-visible projection |
| Indexed result coverage, if used | Applicable successful ingestion/checkpoint with source-to-index reconciliation for the pair/window, normal security and observable error handling | Matching zeros and current index timestamps alone do not establish completeness; caught internal exceptions remain a limit |

An authoritative non-indexed route may establish database absence only within
its qualified scope. That does not independently prove the Recommendations
consumer's indexed state. State those conclusions separately; do not require an
unrelated processing job or manufacture a positive to declare a negative pass.
Keep the exact known-positive control as a dated retrieval qualification.

Minimum security handoff: the environment/principal, exact pair and selected
date; the method-access mode evidence; scope policy evaluation; and the
effective-join coverage explanation. If no supported provider can return these,
record the specific unavailable provider instead of requesting role changes.

## LR-BASELINE

| Requirement | Native baseline acceptance |
| --- | --- |
| Record identity | Distinguish AssignmentNumber from LearningRecordNumber and bind both to the exact learner/item and returned administrator record; qualify source/native key mapping, not similar REST names |
| Four immutable values | Independently return LearningItemNumber, AssignmentType, AssignmentSubType and AssignmentAttributionNumber for an existing update target |
| Required source attributes | Resolve assigned-by, learner number, item type, attribution type/code, record status and relevant lifecycle dates against the exact current native template |
| Renewal | Establish whether the record has renewal configuration and the applicable rules/state; an Active record with renewal cannot be changed to another status |
| Effective dates | Return record and item effective start/end intervals and the selected business date, including relevant versions rather than only the current projection |
| Duplicate/child scope | Complete exact learner/course scope including active or preactive required/voluntary child offerings; qualify inclusion/exclusion rules and pagination |
| Deleted/history | Demonstrate independent administrator visibility of an existing logically Deleted control and its identity/date; learner transcript omission is insufficient; do not create or delete a fixture to prove this |
| Readback | Qualify the same native identity and applicable result-state projection for independent post-operation verification; a successful load receipt is not business readback |

These are per-operation requirements. A narrower reader may close an individual
fact without making the entire baseline ready. Preserve metadata/template
download qualification as a separate prerequisite; a report does not repair it.

## Bulk administrator results

The Learning Assignments administrator page supports exporting filtered search results to Excel. Use the original workbook when its columns, security scope and effective dates cover the check. An already authorized provider with a mapped CSV result can also supply evidence. For other objects, such as activity attempts, select the administrator source for that object. Confirm the fields it actually returns. [Oracle Redwood assignment management](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/lear-26a/26A-learning-wn-f42553.htm) · [Oracle LearningRecord validation and verification](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-loading-assignments-and-recommendations-to-oracle-learning.html)

1. Use `lookups` in the [workflow](record-workflow.md#run-the-planner) to obtain distinct values for each batch. For example, 1,000 history rows for one course share a learning item number. An Active course check can instead select all assignments for the learners to include their child offerings.
2. Obtain the result through the authorized administrator workflow. Capture the original XLSX or CSV and its applied filters, total matching row count, capture time and source identity separately from the customer input. When the source limits export size, split the scope and reconcile each complete result against its own total. A truncated file cannot establish absence.
3. The trusted host supplies `definition` once for the target and principal. Include the `provider`, `revision`, native `object`, `qualifiedFor`, `qualificationReference`, operation-specific `coverage`, and `columns`. Map physical headings to the actual native field and type. For XLSX, name the data `worksheet`. Use `hdl-date` or `iso-date` for date comparisons and a verified `valueMap` for localized status labels. Qualify each source only for the facts it exposes.
4. The capture receipt identifies the same provider, revision, object, target, principal and business date. It includes `exportId`, `observedAt`, `sha256`, `exportStatus` of `Complete`, and the independent source total in `rowCount`. Record the **actual** selected values in `selection`, such as `{"LearningItemNumber":["C100"]}`. The reader accepts the union of those values, with `selectionMode` set to `union` and an empty `additionalFilters`. Hidden default filters that exclude relevant records require a different selection. For a generated renewal, record the verified cycle selection reference and its initiative, item and processing binding under `cycle` as returned by `lookups`. A cycle-limited result applies only to that cycle.
5. Capture the original file with Core's `SourceSnapshot.capture`. In the protected host session call the batch adapter as shown below. A successful lookup yields one in-memory observation per matched stage, including a verified empty selection when appropriate. The adapter returns row-specific issues and removes earlier unsubmitted baselines that failed refresh. Keep original request IDs for loads already in progress. Send only eligible rows through the usual Core preview.

```python
observations, issues = batch_observations(
    plan, group["stageIds"], observations, source,
    definition=definition, receipt=receipt, state=group["state"],
    fresh_since=last_relevant_change, now=current_time, jobs=original_jobs,
)
```

A baseline can use a smaller projection to establish a missing assignment in a complete learner/item scope. Reusing an existing assignment needs the business fields that identify an exact match. A correction needs the existing identity and invariant fields. A saved result needs the requested values and its original successful row outcome. HDL checks native identifiers and conflicting assignments during processing. The adapter also flags conflicts already visible in the captured scope. When a reader lacks Deleted-state visibility or a required child link, identify the affected row and missing fact.

## Documented report/manual alternative

The current [Oracle HDL guideline](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-loading-assignments-and-recommendations-to-oracle-learning.html)
identifies Learning Item Report (item numbers) and Assignment Report (assignment
numbers) as sources of native LearningRecord-formatted data. It directs report
installation/use to Oracle Support article KB13155 (linked content ID 2575333).
The public guideline is not proof that either report is installed in a tenant,
nor a specification of its exact catalog path, fields, security or Deleted scope.

My Oracle Support document 2575333.1 is an installation reference for these optional BI reports. Qualify the installed path, report revision and field definition on the selected target before using a report as evidence.

A qualified integration handoff must include:

1. The installed catalog path/report revision and current authorized principal,
   exact parameters and selected environment/date; identify whether execution is
   immediate read-only or schedules work.
2. The report definition or documented result contract establishing all required
   fields, native mappings, security and effective/Deleted/child inclusion rules.
3. A supported Core adapter and error/completeness contract for automated calls,
   or an explicitly selected documented manual operator export with provenance.
   Report names and an available browser do not select an execution route.
4. A scoped existing positive control, existing Deleted control when required,
   and exact comparison scope, with complete output and independent identities.
   Exports belong under the current project's ignored exports directory; retain
   no credentials, session links or reusable authorization.

Use the [local report reader](../scripts/record_evidence.py) for an explicitly selected operator export. Supply the report definition, original export bytes and extraction receipt independently of the learner input. Keep the report files under the current project's ignored exports directory. The host supplies the earliest acceptable observation time after relevant changes and its current time.

The definition identifies the catalog path, report revision, object, qualified target and principal, mapped columns, permitted parameters and evidence references for its controls. The receipt binds the same identity to the stage, business date, report parameters, export time, byte digest and complete row count. Each native create checks the learner/item scope and both native numbers for collisions. An Active course create also requires a complete count of Active or Preactive children. Legacy and noncatalog item checks cover both number and title. A missing control or conflicting result holds the affected stage.

The reader returns an in-memory observation for the selected stage. Each dependent handoff checks its chain of observations. Customer-provided row flags cannot establish baseline or readback. An automated report call requires a separately qualified owner and route.

### Supply the local report reader

| Input | Required content |
| --- | --- |
| Report definition | `catalogPath`, `reportRevision`, `object`, `qualifiedFor` with target and principal, and a `qualificationReference`. For each supported check, `coverage` maps the check name to its independently reviewed evidence reference. |
| Export columns and parameters | `columns` maps actual CSV column names to a field and type. Include every expected, preserved and returned field for the selected stage. Use `parameterNames` and explicit `fixedParameters` for any additional qualified filter. The definition must explain how those filters preserve coverage. |
| Extraction receipt | Target, principal, business date, stage binding, catalog path, revision, export ID, completed status, observed time, byte digest, parameters and row count from the authorized extraction. A native record create needs the learner, item, requested record and assignment numbers, and a zero `conflictingNativeKeyCount`. An Active course create also needs `activeOrPreactiveChildCount` of zero when the parent is absent. |
| Time and original job | The host supplies `fresh_since` from the last relevant source or target change and `now` from its clock. For a load, also supply the original stage-bound successful receipt, or its verified row outcome in a mixed-result batch. |

An example of a column mapping is `{"Employee number":{"field":"LearnerNumber","type":"text"}}`. The supported types include text, count, boolean, a list of strings, an object, and saved record status. A target-qualified `valueMap` can translate report-specific boolean or status codes. Supply the independently qualified definition and extraction receipt; column mappings alone do not establish coverage.

### Use the installed report's number parameter

Oracle documents reports selected by learning item or assignment number. Verify the installed parameter’s actual meaning and the field it returns. For example, use `"nativeSelection":{"parameter":"P_RECORD","field":"LearningRecordNumber","mappingReference":"<verified definition>"}` only when the installed definition establishes that mapping. A profile/request number maps to `AssignmentNumber`. An item parameter maps to `LearningItemNumber`. Pass one selected number per export and count every returned row before narrowing the result locally. [Oracle Learning guidelines](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-loading-assignments-and-recommendations-to-oracle-learning.html)

A record-number report can verify the identified record. A single number cannot establish the absence of other assignments for the same learner and item. For creation, an item-scoped export also needs the independently verified collision count and a `nativeKeyCheck` receipt with both proposed native numbers and its evidence reference. Apply the separate child check for an Active course.

The reader accepts a mapped CSV. When the qualified output contains a native header and MERGE rows, `"format":"HDL"` reads a single LearningRecord section. Use `sourceColumn` to derive the semantic status and the raw code from the same physical column. The reader verifies the original export bytes and decodes the default HDL escapes for a literal pipe and an embedded newline in a data value. A report using a different escape convention needs a qualified projection. [Oracle HDL reserved characters](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/how-you-manage-reserved-characters.html) A prepared upload or a file edited after export cannot attest saved values.

For the renewal population check, qualify an export that covers every generated assignment for the selected initiative, item and approved next cycle, including already generated records. Record the scope evidence under `completeGeneratedPopulation` and `generatedCycles` and identify that cycle selection in the receipt’s `cycleSelectionReference`. Test that the definition would show someone outside the approved roster. An export filtered to the expected learners cannot establish that coverage. Include the initiative, item, learner number and native learning record number on every row. The skill calculates the learner list and counts from those rows after profile processing. A complete zero-row export identifies the whole expected population as missing. Independent per-learner checks still verify dates and statuses.

Documentation was checked on 2026-11-10 against the current cumulative
[Oracle books portal](https://docs.oracle.com/en/cloud/saas/talent-management/books.html),
HCM Data Loading Business Objects G34705-16, and the current
[26D readiness guide](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/index.html).
The cumulative topic is used without assuming quarterly URL equivalence. The
linked authenticated Support article was unavailable in the public read; its
installation instructions and report implementation were not inspected.
