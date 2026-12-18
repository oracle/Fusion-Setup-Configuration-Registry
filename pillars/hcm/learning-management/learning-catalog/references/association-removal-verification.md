# Association removal verification

This read-only acceptance route verifies a previously removed relationship. It
exposes no mutation, retries of writes, arbitrary endpoint input or membership
changes. Execute only when the user requests removal verification or the routed
association workflow selects this declared completion stage.

Use `scripts/community_association_verification.py --project-root PROJECT
--input CASE --output NEW_RESULT` from this Learning Catalog directory, or its
repository-relative script path from the repository root. All runtime files
belong to the active project. CASE must carry observed parent and target IDs,
numbers and types, exact environment/host, task, target_task and the known
unrelated-edge baseline. No caller-supplied URL is accepted.

Order: validate input and active Run Book/environment; assess parent read access
through catalog_foundations/catalog_preflight; use exact community parent read;
follow its returned communityLearningCatalogItems child link with complete
pagination; assess target-owner read access; find the exact target and follow
its returned item link; compare baseline identities and emit sanitized results.
All HTTP operations use the existing SharedReads and core REST client GET route.

Parent owners are the three community tasks. Target owners are Manage Courses
(learningCourses findByLearningItemNumber), Manage Self-Paced Learning
(learningSelfPacedItems findByLearningItemNumber), or Manage Topics/Official Communities (exact
subtype-filtered learningCommunities query). These are the owning tasks' existing
identity read routes. No learner search or browser fallback is authorized.

Declare pass only when parent and target identities survive, the selected edge
is absent and every supplied unrelated edge remains. A failure to read does not
prove absence or deletion. Report failed for an observed mismatch, partial for
verified removal with incomplete preservation checks, or inconclusive when
removal cannot be established. An empty unrelated-edge baseline means no such
edges were available to compare; it is not proof about unknown relationships.
HARs are baseline evidence, not current access grants. Output retains minimal
identities and fingerprints, not raw responses, person records or credentials.

For the observed owner-resource projection, course identity uses ORA_COURSE without a separate subtype. Self-paced identity uses the actual learningSelfPacedItems.learningItemType format (for example ORA_DOCUMENT or ORA_ONLINE_COURSE), corresponding to association type ORA_ELEARNING plus that exact format as subtype. The shared community_learning_target mapping preserves the original owner identity. Category-to-Official relationships also preserve the child Community content baseline. Specialization identity uses learningPaths with learningItemType=ORA_SPECIALIZATION; an absent or matching association subtype is omitted from the owner projection. Exact original ID and number remain mandatory; unimplemented projections block. Upload final_artifact checks do not apply to read-only acceptance; all read-access and applicable foundation checks remain required.
