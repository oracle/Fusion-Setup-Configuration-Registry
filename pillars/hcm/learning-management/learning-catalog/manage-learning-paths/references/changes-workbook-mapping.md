# Learning Path Changes workbook mapping

Use `../scripts/learning_path_change_payload.py::prepare_spreadsheet` after the
existing identity, selector, metadata and graph reads. It reads the private
workbook through `learning_path_changes`, requires exact input/evidence binding,
and returns sparse child-only `loader_rows`. It neither calls Fusion nor
approves a submission. Creation tabs continue through their separate creation
mapping; this adapter accepts only Changes requests.

Call `prepare_spreadsheet(path, evidence, schema, target=target,
registration=registration, describe=describe)` with the current Core schema and
full canonical Describe. Keep evidence in private runtime memory/storage.

## Resolution evidence

The envelope contains target (origin/environment), the workbook source_sha256,
source_ref, checked_at, and rows keyed by physical row string. Every row retains
its exact parsed input and resolved parent (learningItemId, learningItemNumber,
learningItemType=ORA_SPECIALIZATION).

Existing section references resolve to section activitySectionId,
activitySectionNumber and learningItemNumber, bound to that same path. Activity
references resolve to item learningItemId, learningItemNumber,
learningItemTitle and learningItemType (ORA_COURSE, ORA_ELEARNING or ORA_EVENT) through the
declared eligibility selector. Do not confuse the existing learning item with
its new activity association.

Before preparing an addition, collect missing order, completion and access
choices through the existing task flow. Supply `options` with their validated
literal target values:

- Section: activitySectionDisplayOrder, activitySectionCompletionRule,
  activitySectionCompletionRequirement, activitySectionCompletionAccessRequirement.
  Optional supported fields are isVisibleInSelfService and the section display
  and completion-access predecessor numbers.
- Activity: activityDisplayOrder, activityCompletionRequirement,
  activityCompletionAccessRequirement, plus any explicitly selected display or
  completion-access predecessor numbers.

No defaults are inferred by this adapter. Verify enabled codes, eligibility,
current/final sibling order, complete graph, last-section and predecessor
constraints, learner impact and cleanup through the existing task checks.
Evidence binding does not establish freshness, permission or runtime acceptance.

## Registration and output

`registration[component][POST or DELETE]` contains the published url and its
source_ref. For new-section correlation, include the verified ObjectUserKeys
(section) or ParentUserKeys (activity), plus excluded_payload. Both must contain
PathSectionImportKey. Resolve these from published Fusion metadata and retained same-target deployed
operation evidence; do not invent a mapping to match the proposed data. Do not
require registration-portal inspection for routine loads. Disclose unexposed URL details rather
than claiming the template verifies them.

| Change | Loader mapping |
|---|---|
| Add Section | activitySections POST; existing learningItemNumber, activitySectionTitle, selected section options and a generated PathSectionImportKey |
| Add Activity to new section | activities POST; same PathSectionImportKey, resolved elearnId and selected activity options; path number/activitySubType only when exposed by the generated template |
| Add Activity to existing section | activities POST; exact path/section numbers, elearnId, activitySubType and selected activity options |
| Remove Section | activitySections DELETE; exact path/section numbers and effectiveOf=RangeMode=DELETE_CHANGES |

The local New Section Key is used only to correlate input rows; it is not a
Fusion number. New section/activity identities stay server-generated. No parent
POST/PATCH, direct REST mutation, or separate activity DELETE is emitted.

The adapter checks full registered component ancestry, operation URLs,
placeholder columns, supported actions, field presence and Describe writability.
It rejects duplicate resolved additions, duplicate proposed sibling orders and
additions into sections selected for removal. Missing required choices or
unsupported fields fail instead of being silently dropped.

Use the Core template writer/converter for the returned sparse rows. The output
retains required checks and execution_approval_ready=false. Compare captured
rows with the prepared output and finish the existing Task Hook, access, graph,
impact and exact-artifact approval gates before submission. Monitor terminal
load status and verify the resulting hierarchy and referenced catalog items.

For a new-section activity, a template without learningItemNumber uses the registered
PathSectionImportKey parent correlation, as in the verified nested load. This
does not authorize omitting ancestry for an existing-section activity. Validate
the selected item type through resolution even when activitySubType is absent
from the writable template; never invent a header for that selection label.
