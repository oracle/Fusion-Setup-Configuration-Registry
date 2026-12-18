# Community operation contract

This maintained contract records known semantics and limitations. Confirm current
target metadata, privileges, registration and processing through the selected
workflow; these mappings are not deployment or live acceptance proof.

| Operation semantics | Required runtime checks |
|---|---|
| Child read, create and update enforce community permission checks. Scoped management also checks manager identity. | Verify operation/account grants and subtype applicability on target; do not infer write authorization from GET. |
| Creator-manager creation occurs after parent commit and catches/logs failures. | Read back the creator's active manager role separately. Parent success alone is partial success. |
| Canonical tree is learningCommunities. Finders name learningItemNumber for parent/association, userAccessNumber for userAccess, assignmentProfileNumber for memberGroup and membershipCriteriaId for criteria. Nested group criteria is a distinct child. | Resolve each parent's child key from metadata/readback; retain complete ancestry. Never interchange IDs, numbers or root/nested criteria. |
| DELETE is disabled for criteria, userAccess and groups. UI updates manager userAccessStatus to ORA_ASSN_REC_WITHDRAWN; direct criteria membershipCriteriaStatus to ORA_ASSIGN_INACTIVE. | Implement resource-specific soft state changes. Group status and criteria status are different fields. Verify resulting person roles, not just accepted criteria updates. |
| Existing regular/required member types may transition to each other; other type changes throw. Last active manager withdrawal is guarded, considering database and entity rows. | Add managers separately; do not promote a member by overwriting membership type. Keep independent roles and a minimum active manager. Concurrent last-manager safety remains unqualified. |
| AUTOMATIC processing requires explicit withdrawOnProcessing; omitted/ONE_TIME processing maps to internal N, AUTOMATIC to Y. | Validate external enums strictly. Default omitted Continuous withdrawal to Yes using the shared intake policy; preserve explicit choices; never send internal Y/N as processingRule or silently accept unknown enum values. |
| Group afterCommit invokes ProcessUserAccess ESS submission, with exceptions logged. | Accepted write is not completed membership. Require job/outcome verification and disclose missing client-visible processing receipt. Do not blindly resubmit an ambiguous write. |
| UI uses membershipType and direct learningCommunities/membershipCriteria for person, file, group/hierarchy, analysis and filtered-list methods. | Use membershipType for this route, not assignmentType from inconsistent examples. Do not treat this older direct-criteria UI as proof of the new memberGroup workflow. |
| Official create opens LSCommunityCreateEditFlow, an ADF flow. | Confirm the selected release and required Redwood Summary behavior; UI parity remains unqualified without current evidence. |
| Category/Topic payload contains explicit subtype, title, description, visibility and featured dates; Topic includes materials. Update uses Effective-Of RangeMode=UPDATE. No contribution field appears in this payload. | Keep explicit subtype and description mapping. Topic contributions require their own current writable mapping and feature evidence; do not infer capability from another subtype. |
| Category selector chooses Topics; other selector lists course/event/eLearning/specialization. Batch adds association children. Removal deletes the association with RangeMode=DELETE_CHANGES. | Separate relationship removal from parent deletion; validate subtype, duplicate edges and association dates. Validate actual method/header/key against target metadata before execution. |
| Export pages userAccess in batches of 500, filters active regular/required members, and has an Excel row cap. | Export actual resolved memberships, label exclusions/caps, detect stalled pagination, and distinguish manager counts from member exports. |
| communitySummary is read-only; learningCommunities rating child disables DELETE. | Summary text remains learningItemDescription. Do not invent rating deletion on this child; resolve the separately designed learner rating moderation route. |

## Unresolved operation contracts

Group processing needs an advertised action, response/job identity and retry
semantics. Closed-member decisions, Continuous removal exclusions and legacy
criteria expansion retain their own unresolved mappings. Official assignment
lifecycle/attribution and rating moderation require their owning service contract.
Verify grants, UI behavior, feature controls, optional child mappings, limits and
processing on the current target. Preserve the loader's concurrency limitations;
approval-time observations do not guarantee atomic writes or competing removals.

See [membership intake defaults](community-membership-defaults.md) for the shared
Continuous/Yes policy, source evidence and Manager exception.
