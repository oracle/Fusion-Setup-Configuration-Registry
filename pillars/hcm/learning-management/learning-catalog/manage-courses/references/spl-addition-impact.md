# Existing learners and addition-only SPL associations

An existing learner on an Active Course does not by itself prevent adding an
eligible, unused Self-Paced Learning item. The Course requirements, version 169,
section 24.0 explicitly remove activity additions from reconciliation triggers.

At FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261018.0630.S,
LearningCatalogItemsActivityPreCreateDefaultsRule.java revision 6 checks
assignments on the child being added and supports COURSE_SELFPACED.
LearningCatalogItemsActivityPostCreateDefaultsRule.java revision 3 sets the
child's parent. This source-backed contract is limited to adding eligible SPLs;
it does not exempt other Course edits from reconciliation.

The Course collector may follow each added SPL's returned metrics, whereUsed
and changeRequests child links through the existing Core reader when assessing
an Active Course with learners. Retain complete pages, exact IDs and the fresh
request envelope alongside the selector and parent observations.

The automatic field-impact evaluation requires all additions to be eligible Draft/Active SPLs,
the exact fresh Course selector matches, no child parent, zero child usage,
no child dependencies or pending changes, no Course pending changes or where-used
dependencies, and complete unchanged existing membership. It binds the exact
addition list and the course/collections baseline. Preserve explicit owner
findings; invalid supplied findings cannot fall back to this automatic rule.
Other kinds, dependency cases and parent edits retain their own review paths.

The result authorizes preparation only. Existing exact Core approval and
post-load membership/parent preservation verification remain required.
