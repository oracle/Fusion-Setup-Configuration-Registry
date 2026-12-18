# Observation Checklist questionnaire content

Link one existing active Learning Observation Checklist questionnaire to a new
Self-Paced Learning item. Keep the subscriber, format and completion contract
distinct from Assessment. Open/Private creation retains normal access, CAP,
audience, numbering, processing and Core Data Loader approval checks.

## Read-only discovery and selection

For an Observation Checklist creation request, show the available checklist
questionnaires by default before asking for a selection. Keep the title and
reviewed options. An already supplied exact selection is retained and freshly
resolved; do not ask the user to choose it again. After selection, continue
preparation automatically up to the normal exact-load approval gate.

After router selection, identity/access verification and an active project/Run
Book, call `self_paced_references.discover(project, context,
kinds=('observation_checklists',))`. It requires no complete creation proposal.
Use the existing FoundationReads Core GET reader and `questionnairesLOV` with
exact `SubscriberCode='WLF_OBSERVATION_CHECKLIST' and Status='A'`.

The shared reader follows complete bounded pagination (20 pages, 60 seconds).
Pass `result['observation_checklists']` to `self_paced_assessment.render_options`
to show Name, Code, Version and Scored. Select an explicit code/version through
`select_option`; this retains `questionnaire_format='Observation Checklist'`
in the source selection. Choices must be complete, unchanged, less than 15
minutes old and bound to the same environment, principal and Run Book. A failed,
duplicate or incomplete list is not absence evidence and cannot be selected.
Keep all returned versions and never choose the first or highest automatically.
Never substitute Assessment or Evaluation questionnaires with the same name.

## Intake and target qualification

For chat or workbook input, use Source kind Questionnaire, Format Observation
Checklist, exact questionnaire name or number/code, and version when needed.
The normalized parent `learningItemTypeIntent` retains the explicit format.
Conflicting source/parent formats are rejected. Older requests with no format
retain their Assessment behavior. Before preparation, freshly resolve one exact
active questionnaire in `WLF_OBSERVATION_CHECKLIST`, with complete ID/code/version.

Qualify the parent format through its existing owner. Resolve the content type
using the enabled/effective Observation Checklist value from the content type's
advertised lookup; never assume that a parent format code is a content type code.
Require current parent/content Create actions, exact content registration
ancestry, and create-writable `type`, `questionnaireId`, `questionnaireCode` and
`questionnaireVersion`, with one matching template/registration column each.
Missing or incompatible target mappings block the affected item.

This initial route links the questionnaire and preserves server defaults for
optional observer behavior. It does not configure named observers, manager or
representative selection, reassignment, attempts or scoring. Optional learner
feedback is configured separately using [Evaluation feedback](evaluation-questionnaires.md).
Do not drop supplied observer settings or invent defaults. If the business
request or current target requires them, report the precise unsupported setting
before preparing a load. Questionnaire authoring, content replacement/removal
and consumer assignment remain separately owned operations.

## Preparation and approval

Prepare one parent and one content MERGE/POST row in the same Core source using
normal generated-number/import-key linkage. Content contains only registered
parent linkage, RestAction, resolved type and exact questionnaire ID/code/version.
Do not emit subscriber, questionnaire display name, content ID, URL, autoCommit,
file/provider fields or observer children. Capture must match retained intent.
Show the chosen questionnaire name/code/version and then the exact Core preview.
Core Data Loader owns the single approval, upload and initiation. Listing,
selection and offline tests do not authorize a Fusion write.

## Completion

Read the exact parent and complete content collection. Require one Active
content record with a content ID, the qualified checklist type and exactly the
approved questionnaire ID/code/version. Preserve requested parent status and
all normal processing, message, search and identity checks. Use
`spl.observation-checklist-create.v1`; Assessment acceptance is not checklist
acceptance. Item creation does not prove observer assignment, attempts, learner
completion or scoring. No tenant inventories belong in this reusable contract.

## Public references

- [Self-Paced Learning definition](https://docs.oracle.com/en/cloud/saas/talent-management/fatul/self-paced-learning-definition-for-oracle-learning.html)
- [Questionnaire-based creation](https://docs.oracle.com/en/cloud/saas/talent-management/falct/create-learning-using-learning-catalog-management-assistant.html)
- [Content creation fields](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-child-content-post.html)

Public product support does not replace current target qualification or live acceptance.
