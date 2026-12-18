# Learning targets for community associations

Use current target metadata and the selected association workflow. The component
contracts below constrain available targets; they do not prove deployed capability.

## Specializations

Under ADE
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/`,
`items/communities/util/CommunitiesUtil.java:309–399` resolves child identity
by number or ID and accepts `LEARNING_ITEM_TYPE_SPECL`. Its
`validateCommunityAdditionRules` method at lines 405–460 rejects Topic/Category
children of Official/Topic parents, but does not reject Specializations.
`items/communities/entity/CommunityLearningHierarchyDEOImpl.java:838–884`
invokes that required-attribute validation during entity validation.

Redwood
`extension1/sources/ui/self/fragments/oj-hcm-learn-add-learningitems/oj-hcm-learn-add-learningitems-fragment.js:10–11`
offers `ORA_SPECIALIZATION` in its non-Category selector; lines 54–66 build
association child creates using the selected learning item ID.

FSCR reuses the existing `manage-learning-paths` owner contract:
`learningPaths`, `ORA_SPECIALIZATION`, and the exact-number finder.
Number selection is required because Learning Path ID finder parameter shapes
differ from the existing generic association adapter. Owner authorization,
Active status, exact returned identity, safe returned links, capability checks,
approval and independent readback remain mandatory. Category parents accept Topics and Official Communities through their exact
Community subtype readers. Offline tests are not live mutation acceptance.

## Self-paced Learning and Community targets

`CommunitiesUtil.validateCommunityCatalogItemMandatoryAttributes` accepts the
catalog family `ORA_ELEARNING` without an Online Course-only restriction.
`items/digitallearning/view/DigitalLearningVO.xml` maps public `learningItemType`
to `LearningItemSubType`, while its discriminator is `ORA_ELEARNING`.
The association adapter therefore reads an existing item's actual owner format
and projects it to catalog type/subtype. It does not impose creation-only format
or upload requirements on an existing item.

`CommunitiesUtil.validateCommunityAdditionRules` permits Topic and Official
Community children under a Category. Official/Topic parents reject Topic and
Category children. The executable Category route uses exact subtype reads on
`learningCommunities`, the existing registered child loader mapping and retained
child-content checks. It does not change the selected parent's task.

The Topic adapter now supports exact Official/Self-service Community target reads,
the existing child-only loader mapping, and retained child-content readback.
Self-service is a target-only subtype of learningCommunities, not a new setup task.
Official-parent Community targets and legacy Video/Tutorial still lack executable
adapters here. The inspected source may differ from a deployed build; current
metadata and live acceptance remain separate checks. Do not infer all visibility
combinations or other operations from an Open-child addition test.

## Events: unresolved server contract

The same Redwood selector offers `ORA_EVENT`. However, the inspected ADE
mandatory-attribute validator's accepted-type conditions at lines 343–354 and
378–391 omit Event. Do not enable Event association based on the selector alone.

Additionally,
`items/communities/view/CommunityAssociatedLearningItemsVORowImpl.java:1705`
calls `isCourseAssociatedToDLOrEvent`, whose implementation at line 1743 onward
rejects existing `ORA_COURSE_EVENT` and `ORA_COURSE_SELFPACED` hierarchies.
This is a separate restriction, not evidence that all standalone Events pass
the type validator. Reconcile current server validation and owner projections
before implementing Events; keep unsupported requests blocked.

## Bounded live acceptance

On 2026-10-20, separately approved current Data Loader sessions completed
number-based Specialization additions to an existing Official Community and an
existing Topic in the qualification environment. Each load reported one object loaded and zero failed.
Independent owner and association reads confirmed the original parent and target
identities, both Active, and exactly one ORA_SPECIALIZATION edge for each parent.
Receipts and sanitized outcomes are retained in the
communities-crud-operations-20261009 and dhqa-topic-community-demo-20261016-01
project run records. This qualifies the two number-based addition scenarios only;
other lifecycle operations, permissions and Events require separate acceptance.
