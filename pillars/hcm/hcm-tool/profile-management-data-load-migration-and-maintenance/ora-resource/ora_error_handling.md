# Talent Profile Execution and Errors

## Execution boundary

Keep all supplied sections, rows and operation directives together. Do not
drop an unknown section to force validation to pass. Core decides native
mapping and operation support using live metadata, retains the execution plan
in memory, and obtains approval before upload and initiation. No pillar ZIP,
DAT, saved approval or separate submission client is used.

Custom profile configuration, language, item or rating lookups apply only when
an explicit user condition or an actual mapping/dependency requires one. Use
the owning skill's confirmed read-only contract. Unavailable optional probes,
historical metadata failures and missing readback contracts do not block a
load that passes the current server schema and applicable local rules. Report
verification limits separately. Do not waive an actual failed required check.

Stop on an actual failed required check, authentication failure or server rejection.
Never retry an upload or initiation automatically. After accepted initiation,
use status-continuation.md for one 1800-second window at 30-second intervals.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_TALENT_PROFILE | Talent Profile | TP.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->TP.READY;blocked->TP.BLOCKED | TP.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_TALENT_PROFILE | Talent Profile | TP.READY | terminal | 3 | terminal | none | TP.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_TALENT_PROFILE | Talent Profile | TP.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_CONTENT_ITEM | Content Item | CUSTOM_CONTENT_ITEM.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_CONTENT_ITEM.READY;blocked->CUSTOM_CONTENT_ITEM.BLOCKED | CUSTOM_CONTENT_ITEM.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_CONTENT_ITEM | Content Item | CUSTOM_CONTENT_ITEM.READY | terminal | 3 | terminal | none | CUSTOM_CONTENT_ITEM.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_CONTENT_ITEM | Content Item | CUSTOM_CONTENT_ITEM.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_CONTENT_ITEM_TRANSLATION | Content Item Translation | CUSTOM_CONTENT_ITEM_TRANSLATION.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_CONTENT_ITEM_TRANSLATION.READY;blocked->CUSTOM_CONTENT_ITEM_TRANSLATION.BLOCKED | CUSTOM_CONTENT_ITEM_TRANSLATION.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_CONTENT_ITEM_TRANSLATION | Content Item Translation | CUSTOM_CONTENT_ITEM_TRANSLATION.READY | terminal | 3 | terminal | none | CUSTOM_CONTENT_ITEM_TRANSLATION.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_CONTENT_ITEM_TRANSLATION | Content Item Translation | CUSTOM_CONTENT_ITEM_TRANSLATION.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION | Content Item Rating Description Translation | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.READY;blocked->CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.BLOCKED | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION | Content Item Rating Description Translation | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.READY | terminal | 3 | terminal | none | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION | Content Item Rating Description Translation | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_CONTENT_ITEM_RELATIONSHIP | Content Item Relationship | CUSTOM_CONTENT_ITEM_RELATIONSHIP.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_CONTENT_ITEM_RELATIONSHIP.READY;blocked->CUSTOM_CONTENT_ITEM_RELATIONSHIP.BLOCKED | CUSTOM_CONTENT_ITEM_RELATIONSHIP.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_CONTENT_ITEM_RELATIONSHIP | Content Item Relationship | CUSTOM_CONTENT_ITEM_RELATIONSHIP.READY | terminal | 3 | terminal | none | CUSTOM_CONTENT_ITEM_RELATIONSHIP.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_CONTENT_ITEM_RELATIONSHIP | Content Item Relationship | CUSTOM_CONTENT_ITEM_RELATIONSHIP.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_TALENT_PROFILE_TRANSLATION | Talent Profile Translation | CUSTOM_TALENT_PROFILE_TRANSLATION.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_TALENT_PROFILE_TRANSLATION.READY;blocked->CUSTOM_TALENT_PROFILE_TRANSLATION.BLOCKED | CUSTOM_TALENT_PROFILE_TRANSLATION.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_TALENT_PROFILE_TRANSLATION | Talent Profile Translation | CUSTOM_TALENT_PROFILE_TRANSLATION.READY | terminal | 3 | terminal | none | CUSTOM_TALENT_PROFILE_TRANSLATION.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_TALENT_PROFILE_TRANSLATION | Talent Profile Translation | CUSTOM_TALENT_PROFILE_TRANSLATION.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
| CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION | Talent Model Profile Extra Information Translation | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.EXECUTION_BOUNDARY | step | 2 | execution_gate | ready->CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.READY;blocked->CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.BLOCKED | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.VALIDATE_COMPLETE_SET | stop | Retain complete source and Core session approval; resolve explicit user conditions and actual required dependency failures before preview |
| CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION | Talent Model Profile Extra Information Translation | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.READY | terminal | 3 | terminal | none | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.EXECUTION_BOUNDARY | stop | Return passed rule findings to the same Core session; this node does not authorize submission |
| CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION | Talent Model Profile Extra Information Translation | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.BLOCKED | terminal | 4 | terminal | none | none | stop | Report actionable validation findings without submission or automatic retry |
