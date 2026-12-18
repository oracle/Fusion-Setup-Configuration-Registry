# Learning Configuration UI labels

The workbook generator uses `ui-labels.json` to map 93 learningConfigurations
attributes to English setup UI labels. It keeps the
REST attribute as the trusted identity and displays the UI label in Setting.
Repeated labels have different contextual sections for learner/manager,
course/specialization, and community defaults.

Each mapping contains a label and an optional contextual section. The catalog is
self-contained. Deployed UI wording and visibility may vary. Release, feature,
privilege and target applicability checks remain authoritative. A UI
label does not establish that an attribute is editable or supported. Existing
field availability filters and evaluation exclusions remain in force.

Corrections include:

| REST attribute or suffix | Verified UI label |
| --- | --- |
| alertInstructorActivityChangeEnabled | Enable alerts to instructors when instructor-led activities change |
| processingDefaultRunAsPersonId | Default Run as User |
| ReconciliationMaximumParallelJobs (four processing groups) | Maximum Number of Parallel Bulk Scheduled Jobs |
| ExpansionMaximumParallelJobs (four processing groups) | Maximum Number of Parallel Ad Hoc UI Jobs |
| processingLearningOrganizationMaximumParallelJobs | Maximum Number of Parallel Jobs, under User Groups Processing |

Including payment/refund and learning-index settings in a particular template
requires target applicability.

Attributes absent from the label catalog retain their existing descriptive or
documented labels. Unresolved areas include hierarchy labels,
questionnaire and cover-art identifiers, completion settings/approval flags,
the browse-enabled control, activity-task concurrency, catalog
change auto-scheduling and ad hoc upload auto-scheduling. Identifier fields may
back a named selector rather than have a visible ID control. Do not copy a
neighboring control's label to an identifier without verifying that distinction.
The browse-enabled API flag is represented by multiple UI choices, including
Disable Browse. Preserve its positive API meaning in the descriptive template
label; copying Disable Browse would reverse the interpretation of its value.
The generator's dry-run reports `verifiedUiLabels` and
`unconfirmedUiLabels` for the actual selected fields. Descriptive fallbacks
are identified in Input guidance; no supporting worksheet or extra column is
added. Continue to verify missing labels before extending this catalog.

## Learner auto-activation choice wording

Within Learner Self-Service Settings, display the learner control
“Activate enrollment requests automatically after approval” as Yes/No.
`ui-labels.json` maps Yes to `ORA_AUTOMATIC` and No to `ORA_MANUAL` for
`catalogLearnerRequestAutoActivationEnabled` only. The REST lookup remains
`ORA_WLF_SS_ASSGN_AUTOACTIVATE`; confirm code eligibility in the selected target.
Do not submit Y/N codes for this field merely because the UI shows Yes/No.
Older workbooks containing Automatic/Manual remain accepted through current
lookup meanings. This display mapping does not apply to the manager control.
