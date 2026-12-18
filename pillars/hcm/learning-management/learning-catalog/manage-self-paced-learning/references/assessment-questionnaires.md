# Assessment questionnaire content

Use this route to attach one existing active questionnaire to a new Self-Paced
Learning item with format **Assessment**. It supports Open and Private creation
under the normal registration, access, CAP, numbering, audience and Core approval
checks. Observation Checklist uses its [separate questionnaire route](observation-checklist-questionnaires.md).
For an enabled Evaluation alongside new Assessment content, use the separate
[Evaluation feedback contract](evaluation-questionnaires.md) in the same approved
load. Questionnaire authoring and replacing/deleting existing content remain
separate operations.

## Intake and resolution

For an Assessment creation request without an already supplied exact selection,
automatically show available questionnaires before asking the user to choose.
Do not ask for a name/code first. Use the read-only intake step
`self_paced_references.discover(project, context, kinds=('questionnaires',))`.
It uses the existing identity/access preflight and `FoundationReads` Core GET
adapter; it needs no complete creation proposal and performs no writes. The
selected environment, principal and active project/Run Book must be established.

The adapter `self_paced_assessment.collect_options` reads `questionnairesLOV`
with `SubscriberCode='WLF_ASSESSMENTS' and Status='A'`, following offset pages
until `hasMore=false`. The shared reader bounds discovery to 20 pages and 60
seconds. A read failure, inconsistent pagination, duplicate code/version or
exhausted budget returns `complete=false`; never present that result as all
available choices or infer no matches. Request a refreshed list before selection.

Pass the returned `questionnaires` observation to
`self_paced_assessment.render_options` to display **Name, Code, Version, Scored**.
The list covers active assessment questionnaires visible to the signed-in user;
it excludes other subscribers and inactive records. Keep all returned versions,
including equal names, and do not automatically choose the highest version.
An absent scoring flag displays Unknown. A complete empty result means no
eligible questionnaires were returned for this user.

Ask the user to select one code/version. Use
`self_paced_assessment.select_option(observation, code, version, context)` to
populate `inputs.source_selection`. The list must be complete, bound to the same
environment/principal/Run Book, and less than 15 minutes old. This records intent
only: the normal content resolver must freshly resolve the selected exact
active identity and version before load preparation. A list or selection is
never creation or upload approval.

Accept Source kind `Questionnaire`, exact Questionnaire name or Questionnaire
number (the questionnaire code), and optional Questionnaire version. Suggest
Assessment format and review it with the other creation options. A workbook can
use its existing name/number columns; collect version in conversation when needed
and revise the proposal. Keep references in `inputs.source_selection` with keys
`source_kind`, `questionnaire_name`, `questionnaire_number`, `questionnaire_version`.
Do not alter accepted choices while enriching the technical identity.

The task-owned `self_paced_assessment` adapter uses the existing Core GET reader
through `catalog_foundations`; it performs no writes or independent authentication.
Read the target's stable `/hcmRestApi/resources/11.13.18.05/questionnairesLOV` resource.
For name suggestions, use `finder=findByWord;SubscriberCode=WLF_ASSESSMENTS,SearchTerms=<text>,FilterAttributes=Name`.
A suggestion is not a selection. The execution resolver sends an exact `q` with
`SubscriberCode='WLF_ASSESSMENTS' and Name='<escaped name>'`, adding
`QuestionnaireCode` and `QstnrVersionNumber` when supplied. Use the client query
parameter encoder and quote escaping; do not assemble a versioned UI URL.

Read all bounded pages. Require exactly one exact active (`Status=A`) match in
`WLF_ASSESSMENTS`, retaining `Name`, `QuestionnaireId`, `QuestionnaireCode`,
`QstnrVersionNumber` and `ScoredFlag`. Missing, inactive, denied or ambiguous
results block the affected row. Clarify the code/version instead of selecting the
first or highest version. Do not substitute evaluation subscriber `WFL` or
checklist subscriber `WLF_OBSERVATION_CHECKLIST`. ScoredFlag describes the selected
questionnaire; it does not authorize inventing passing scores or attempt rules.

## Data Loader preparation

`self_paced_content_contract` owns fresh request-bound qualification. Require the
current parent/content Create actions and exact UCM template registration. Resolve
Assessment through the content type's advertised enabled lookup; verify parent
format through the normal format owner. Require create-writable `type`,
`questionnaireId`, `questionnaireCode`, `questionnaireVersion` in Describe and
exactly one registered/template column for each. Missing deployment metadata is a
catalog mismatch, not permission to fall back to direct REST.

Generate one parent MERGE/POST row and one content MERGE/POST row in the same Core
source. The content row contains the resolved Assessment type and all three exact
questionnaire identity/version fields. Use the normal generated-number/import-key
linkage; omit parent/content numbers when Fusion owns their generation. Do not
write questionnaireName, contentId, subscriber, sourceLaunchURL, file bytes,
storage/delivery providers, status or autoCommit on the content row. Omit optional
scoring/attempt settings unless their own supported contract has been qualified.

Core capture must equal the retained request and resolved child fields. Present
the questionnaire name, code and version with the exact Core preview, obtain its
one approval, submit through Core Data Loader and automatically poll the receipt.
No direct REST POST/PATCH and no questionnaire authoring call are selected here.
Private audiences retain their existing dependent Data Loader contract.

## Completion

Read back the exact created parent and complete content collection. Require one
Active content record with a contentId, the qualified Assessment type, and exact
questionnaire ID, code and version. URL syntax, URL autoCommit and file/media
processing are not assessment readiness checks. Preserve the requested parent
Draft/published status and existing independent processing, message, search,
identity and duplicate-prevention checks. The synchronous completion contract is
`spl.assessment-create.v1`; pending or mismatched records are not complete. Linking
a questionnaire does not prove learner launch, scoring or questionnaire execution.

No tenant IDs, response bodies or environment URLs belong in this reusable contract.
