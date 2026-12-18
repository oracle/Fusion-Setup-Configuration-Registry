# October 2026 Course evidence reconciliation

This record supersedes the September coverage claims only where explicitly
listed. Raw HARs, personal values, cookies and credentials are not copied into
the repository. Tests use synthetic values.

| Evidence | Observed contract | What it does not prove |
|---|---|---|
| course_detailed.har, 2026-10-09 16:12:47.851Z–16:20:15.736Z; 170 entries; SHA-256 4fcbf8503e38c51dff08221750543a1e6acd0b284d71e40d2ddfd8e813b7ca5b | Entry 92 Course create, 201; 94 independent GET. Entry 97 Draft-to-Active save, 200; 108 independent GET. Entries 142/149/156 activityNumber-only additions to an already Active Course: SPL/Event/SPL, 201 | UI collection upsert is not the selected loader route; no loader certification, atomicity, learner reconciliation or sparse/null-clear contract follows |
| Same HAR create/readback | Definition, effort, pricing, dates, people/resources, validity/renewal, enrollment settings and both DFF children were present. 50 of 60 fields echoed exactly, 8 used equivalent numeric/date representations, 2 DFF objects contained extra metadata | A whole-object save echo does not prove each field can be safely updated independently. Repeated nulls in activation are not explicit clearing evidence |
| Saved learningCourses Describe | Canonical resource, writable attributes, exact number finder, DFF models encoding WLF_LEARNING_ITEM and WLF_LI_COURSE; no activity DELETE | Metadata alone does not prove loader mapping, valid values, permissions or deployed behavior |
| Saved learningCourses DAT/template | Global learningItemDFF segment headers with FLEX context suffixes; no courseDFF section | Do not infer a courseDFF component or generated-parent DFF mapping |
| Bronze source inspected 2026-10-12: LearningItemDEOImpl.java, lines 697–708 | Generated number only when supplied number is null; optional supplied number is preserved | Uniqueness still requires target checks and create-only processing |
| Bronze LearnCourseLearningItemVORowImpl.java, revision 53 (2026-09-03), default-instructor setter around 3838 | Patched instructor field participates in source rule dispatch | Loader null encoding or active-learner impact is not established |
| Bronze LearningCourseInstructorsHandler.java, revision 4 (2025-10-02), lines 55–96 and 233–276 | Comma-separated resource numbers; trim/distinct; resolve instructors; synchronize full list by adding absent and removing omitted instructors. Null/blank can remove all in the source handler | Whether the loader transmits an intended null/blank and triggers that handler is unresolved; remove-all remains blocked |
| Bronze LearnCourseLearningItemVOResources.xml and pre-create rule | Standard parent create/update and activity create; default ORA_ACTIVE if status omitted; explicit Draft mandatory | No direct REST fallback, delete/reorder, learner operations or broad lifecycle permission grant |

Source paths are beneath
fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model
and its sibling restModel module in the HCM Bronze index. The indexed source
label was observed; correspondence to the target pod build is unverified.

Existing October 7 one-SPL and October 8 one-Event combined-create loader
acceptance remains valid only for those recorded cases. The October 9 HAR adds
product evidence for Active mixed membership, broader fields and deployed DFF
contexts; it does not extend that loader certification. Use the
[capability matrix](capability-matrix.md) for current implementation status.
