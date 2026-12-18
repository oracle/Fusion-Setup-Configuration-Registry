# WTM attestation reference verification

## Ownership and execution

This task owns read-only selection and eligibility checks for existing attestation
questionnaires and time categories. It has no dependency on a new operation in
HCM Tool. Creating/correcting a questionnaire, template or question is a separate
handoff to the unchanged Questionnaire functional-area skill; this task does not
write those objects or repair that offering's workflow.

Run only when the active implementation route reaches `TAS_VALIDATE_LOVS`, or
selects a required reference check for the saved attestation request. Validate the
project's active Run Book, target name/base URL against configured/trusted core
authentication, selected task code, scope and source/destination paths first.
Delegate privileges, credential handling and read-only renewal to the existing
core services. Missing scope or access is a blocker, not an empty catalog.

Use `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`, standard
service, approved external token cache, GET, and `REST-Framework-Version=9` for
every page. Pass query values separately; never concatenate user input into q.

| Reference | Endpoint | Fixed q | fields |
|---|---|---|---|
| Questionnaire | `/hcmRestApi/resources/11.13.18.05/questionnaires` | `SubscriberId=11 and QuestionnaireTemplateId>0` | `QuestionnaireId,QuestionnaireName,QuestionnaireCode,VersionNumber,SubscriberId,QuestionnaireTemplateId` |
| Time Category | `/hcmRestApi/resources/11.13.18.05/timeCategoriesLOV` | None | `TcatId,TcatName` |

Start each collection with `onlyData=true`, `limit=100`, `offset=0`. Example:

```powershell
python core/fusion-api/rest-api-client/scripts/fusion_rest_client.py /hcmRestApi/resources/11.13.18.05/questionnaires --method GET --header "REST-Framework-Version=9" --query "q=SubscriberId=11 and QuestionnaireTemplateId>0" --query "fields=QuestionnaireId,QuestionnaireName,QuestionnaireCode,VersionNumber,SubscriberId,QuestionnaireTemplateId" --query "onlyData=true" --query "limit=100" --query "offset=0" --token-cache auto
```

Keep collection responses internal and transient. Follow `hasMore` until false,
advancing offset by the returned limit. Validate every page's items array,
Boolean hasMore, integer offset/count/positive limit, expected offset and matching
count. An empty nonfinal page, repeated identity, incomplete continuation, extra
pages after completion, malformed fields or failed request blocks the check.
Do not claim no matches from incomplete evidence or a transport/auth error.

## Deterministic matching

Use `scripts/attestation_reference_resolver.py::resolve` on those captured pages
in memory. The helper makes no network calls, writes no files and grants no
approval. `matched` describes the supplied data only; it cannot authenticate its
source. The host must establish current-target provenance before calling the
lookup `verified`. Do not persist raw collections merely to feed the helper CLI.

For Questionnaires, independently validate each returned SubscriberId equals 11
and QuestionnaireTemplateId is positive. Require positive QuestionnaireId/version
and nonblank name/code. The two eligibility constraints are WTM requirements,
not generic Questionnaire creation rules. Positive numeric identifiers may be
integers or decimal digit strings; reject booleans, floats, negatives and blanks.
Preserve returned representations in mapped CSV fields.

Trim only leading/trailing Unicode whitespace for Questionnaire name comparison;
case, internal whitespace and punctuation remain significant. Time Category
names require exact equality with no normalization. One match maps the returned
QuestionnaireCode/Name/Id and VersionNumber to QstnrVersionNum, or TcatId/Name to
TimeCategoryId/TcatName. No ID may be guessed or copied from another environment.

Multiple Questionnaire matches require the user to select the complete business
name, code and version. Never silently choose the latest/first version. Re-fetch
the eligible collection and resolve that full selection, still requiring one
identity. Multiple categories with the same name remain ambiguous; retain their
internal identities and request sufficient authorized identity context rather
than selecting one by position. A missing selected identity does not fall back
to another row.

After zero exact matches in a complete successful collection, the helper offers
at most three eligible lexical suggestions. Ranking alone trims/case-folds,
collapses whitespace and treats hyphens/underscores as separators; its minimum
SequenceMatcher score is 0.45. These are typographic suggestions, not guaranteed
phonetic matches or verified substitutions. Show exact returned business values
and versions, obtain explicit selection, then rerun the original exact lookup.
No matches or weak similarity may yield no suggestions. A user's suggestion
selection changes only that reference, not the create operation or import approval.

## Evidence, freshness and failure

Bind the check to target name/base URL, task and invoking-request fingerprint,
raw supplied value, approved selected value/code/version, time, complete page
coverage and source projection fingerprint. Store only sanitized business
identity, eligibility results, match cardinality and evidence references in the
existing project blueprint/run/token logs. Keep generated IDs internal; hand
required identities to package assembly without showing them in the business
summary. The import ZIP may contain only the resolved fields required by its
approved FSM contract.

For create-package row scope, call `validate_create_scope` on captured parent/line
rows and names from the complete fresh export. It rejects name collisions, extra
parents, and unrelated/mismatched lines, while permitting an optional empty child
collection. Field validity, keys, grouping patterns, metadata and relationships
still follow the export and Core Data Loader checks. In a load session, use only
captured native sources; never reopen or mutate the retained ZIP to evaluate rules.

Reference results are `verified`, `missing`, `ambiguous` or `failed`; map helper
`matched` to `verified` only after host provenance checks. User selection alone,
an export reference, local file or previous submission is not current-target
verification. Revalidate on resume or after changed target, input, selection,
version, known saved state or source freshness; invalidate affected package
validation and approval when the result changes. Do not ask again for unchanged
business choices. Never retry writes, broaden eligibility or use a browser/direct
transport fallback. Core owns permitted cached-auth read renewal.

Classify malformed input as input_validation, inconsistent fields/catalog as
catalog_or_metadata_mismatch, and live failures as auth/authz,
transport/environment or Fusion API as applicable. Preserve the real error and
next action; stop before package preparation when reference evidence fails.
Only verified references release `TAS_VALIDATE_LOVS`. FSM package validation,
Task Hook evaluation and Core Data Loader's single live-session approval remain.

## Display level and events

Use these WTM-authored mappings for an explicit Display Level selection:

| User choice / business summary | FSM DisplayLevel value |
|---|---|
| Day | `DAY` |
| Detail | `DETAIL` |
| Time Card (also TimeCard) | `TIMECARD` |

Accept all three choices case-insensitively after trimming outer whitespace
and collapsing whitespace between words. Use
`scripts/attestation_reference_resolver.py::display_level_csv_value` to emit
the exact uppercase code. Show Day, Detail, or Time Card in the business
summary. The existing `time_card_csv_value` helper remains available for
Time Card-only callers.

These explicitly approved task rules require no export example, target lookup
or release-specific corroboration; they are not Oracle documentation claims or
inferred defaults. Do not pause because DAY, DETAIL or TIMECARD is absent from
an export. Require exactly one explicit choice per populated row: blank,
unknown or multiple choices are input-validation failures. Do not change saved
rows outside the requested scope or report a mapping as an applied default.
Event encodings still require verified source evidence, and the existing
Submit/Resubmit and processing-sequence defaults remain unchanged.

A fresh same-task export is still required for FSM package shape, headers,
keys, linkage, unrelated-value preservation and other field mappings. A
header-only template is not evidence of those other allowed values. Target-side
rejection remains an actual failure; do not retry with a different code or alter
the user's selected display level. Core Data Loader validation, Task Hook and
the single import approval remain mandatory.

## Source verification

Rechecked 2026-11-04: Oracle's current cumulative
[HCM REST guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/index.html)
is marked Last Updated October 2026. Its
[Questionnaires](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-questionnaires-get.html)
and [Time Categories](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-timecategorieslov-get.html)
GET topics document the fields and pagination used here. Explicit 26D/27A topic
URLs were inaccessible during the release check; the cumulative guide does not
identify a quarterly release. No older release was substituted. The resource
version 11.13.18.05 is not a quarterly release. Target rejection or missing fields
blocks the lookup; this source check does not authorize a live call by itself.
