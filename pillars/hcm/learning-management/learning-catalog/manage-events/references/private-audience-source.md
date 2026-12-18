# Events audience source qualification

Reviewed 2026-10-30 against configured target Describe/registration and CodeSearch series
FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64 (index October 29).

## Event applicability

LearningEventsVO maps its exposed learningItemType to LearningItemSubType.
EventDLELearningLearningItemDEO extends DigitalLearningELearningLearningItemDEO,
which extends ELearningLearningItemDEO. The latter sets generic LearningItemType
to `ORA_ELEARNING` (lines 32-43). The audience association therefore uses
`ORA_ELEARNING`, not the Event delivery subtype. LearningAudienceVO maps
learningItemId/type to SourceObjectId/type and accepts ORA_ELEARNING.

Events VO
Generic entity

## Generated relation fields

LearningAudienceVO maps relation identity/number to LearnRelationEO.
LearnRelationEOImpl.create, lines 635-642, generates an omitted relation number.
Describe exposes default expressions for learnRelationId/createdById and
learnRelationNumber as a string mutable inCreate. Registration maps the LOCAL
surrogate to that exact user key. Send explicit `RestAction=POST` and omit all
three generated/audit fields. Never generate relation numbers locally.
Core data_loader_metadata.mandatory_id_has_user_key_alternative documents that
mandatory sample metadata is not a blanket upload requirement. No registration
or backend change was published. Actual terminal loader acceptance remains
separate live evidence.

Relation implementation

## Direct create grant

hcmLearn jazn-data.xml lines 19152-19157 grants learningItemAudiences
get/describe/create/delete through WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV.
The delivered ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING aggregate includes
ORA_WLF_LEARNING_SPECIALIST_JOB. This is an exact audience-resource grant,
independent of Event/CAP administration. Require fresh exact-user active and
complete SCIM role evidence. Preserve explicit denial, failed reads and owner
audits; a successful GET alone does not establish create authority. Current
source-to-deployment uncertainty is surfaced by live authorization/processing,
never bypassed by rewriting a denied finding.

JAZN

Finder findAudienceByLearningItemId excludes ORA_LEARN_ADMIN_CATALOG.
Require exact Person/User Group set equality, correct parent and generic type;
CAP contributor rows cannot satisfy learner-audience verification.
