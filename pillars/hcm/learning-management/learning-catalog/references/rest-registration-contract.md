# REST and registration reconciliation

Resolve current published registrations through `core.data-loader` during
preflight. The table below identifies the packaged task mappings, not proof
that a customer's registration is installed or supports the requested operation.
Validate the current Describe, generated template and full component ancestry;
header-only samples do not establish successful or atomic nested creation.

| Canonical task | Registered business object | Required discriminator |
|---|---|---|
| Manage Self-Paced Learning | learningSelfPacedItems | Task-specific item type/format |
| Manage Events | learningEvents | Task-specific event type |
| Manage Courses | learningCourses | Task-specific course format |
| Manage Learning Paths | learningPaths | Task-specific path format |
| Manage Official Communities | learningCommunities | learningItemSubType = ORA_OFFICIAL_COMMUNITY |
| Manage Categories | learningCommunities | learningItemSubType = ORA_CATEGORY_COMMUNITY |
| Manage Topics | learningCommunities | learningItemSubType = ORA_TOPIC_COMMUNITY |

Use the packaged Community subtype constants above and validate enabled values
through the selected task’s lookup workflow. `learningCommunitiesV1` and `learningCoursesV1`
are distinct resources; their fields and children must not be borrowed for the
canonical registrations. Describe lookup metadata does not enumerate subtype
codes: validate exact enabled values through the task's existing lookup route.

| Evidence discrepancy or constraint | Required handling |
|---|---|
| Community workbook learningContentItems and learningContentItemBinaryData tabs | Exclude from executable mappings: absent from canonical Describe and resource XML. Do not substitute the V1 endpoint. Block only requested content operations. |
| Community root XmlKeywords, draftExists, keywords, learningItemLongDescription, publishedExists | Not present in supplied canonical Describe. Block requested writes unless current canonical metadata and registered mapping establish support. Summary uses learningItemDescription; communitySummary is read-only. |
| Repeated membershipCriteria/personAttachment leaf names | Resolve full ancestry; the supplied membershipCriteria header matches the root branch, not memberGroup/membershipCriteria. Never choose from a leaf name alone. |
| Events translations at root and activity level | Require explicit parent-component mapping; identical headers do not establish which branch was registered. |
| learningPaths activities | Resolve learningPaths/activitySections/activities; never flatten to a root activities child. Preserve parent section keys, ordering and prerequisite edges. |
| SPL content/obsPersonDetails LiObserverId and relatedMaterials RelationId sample columns | Not in supplied child Describe. Establish an identifier-only loader mapping from current registration or block the affected row; do not send them as invented writable REST attributes. |
| Describe fields absent from the sample template | Resolve the current registered attribute mapping. Block only the requested field/operation if unmapped; never silently drop requested values. |
| Event parent creation | At least one scheduled activity must reach the backend in the same create operation. Require mapping evidence and run the existing Event create checker; registered child names alone are insufficient. |
| Community DELETE/upsert and lifecycle metadata | Task operation restrictions apply: no parent deletion, Draft, deactivate/reactivate or generic upsert for these three tasks. Child methods still require task-specific semantics and identity. |

Run `scripts/catalog_component_contract.py`'s pure `assess` function from the
task's registration resolver for each selected scalar parent or child payload,
with the current canonical Describe and core-resolved schema. It validates full
ancestry, operation and requested field mappings. Child rows are checked at their
own full path. The result never authorizes execution: continue business rules,
access, dependency, Task Hook and immutable-artifact approval checks. Named
Direct REST exceptions retain their existing separate route contracts.

Record every row as verified, blocked, failed or pending readback. A successful
parent with a failed optional child is a partial outcome, with the parent ID and
specific child error retained. Never label that whole request successful or
repeat a successful mutation to repair an unrelated child.

## Loader control column: RestAction

`RestAction` is a loader-internal ADF REST control, not a business payload
attribute. Require exactly one column in the current registered DAT template;
the public attribute collection may omit its row. Reject duplicate rows when
present. Do not add it as a surrogate key or custom business attribute in APEX.
The exact ADF REST registration, root MERGE capability, requested fields and
operation checks remain required.

Validate `RestAction` against the fresh generated template even when the public
attribute collection omits it. A template/registration discrepancy blocks the
affected operation pending correction; do not require an internal source lookup.
Historical metadata snapshots are comparison aids, not current access evidence.

Learning Path DFF readiness resolves `WLF_LI_SPECIALIZATION` to the unique
Describe child whose `FND_ACFF_ModelID` names that context. The supplied
`learningPaths_describe.txt` identifies `specializationDFF`; its hidden integer
`SpecializationId` has an explicit default-value expression. Current REST framework
metadata also represents that key as `type: string, format: BigInt`. Accept either
representation only with the same hidden/default-expression evidence. Treat that confirmed
framework key as inherited, not as a required user segment. Missing, conflicting
or ambiguous metadata remains blocked. Required global/context segments and any
supplied DFF values still require the existing DFF checks.
