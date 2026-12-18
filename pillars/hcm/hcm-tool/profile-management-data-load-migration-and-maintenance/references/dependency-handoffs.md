# Profile Management dependency handoffs

This skill loads and maintains Profile Management data. It does not configure
the setup prerequisites that give that data meaning. For native Data Loader sources, Core's live schema and applicable captured-row
rules govern loading. Separate dependency lookups apply to an explicit user
condition or an actual unresolved mapping/dependency. This table describes
owning-skill contracts when such a check is needed; it is not a certificate
checklist for every load. Historical missing templates or probes are not
permanent provider blocks. Current schema failures remain blockers.

| Dependency | Owning scope | Required evidence before artifact preparation | When a required check is unresolved |
| --- | --- | --- | --- |
| Model Profile configuration | Profile Types and Content Section Configuration | Exactly one Profile Type code/ID, each requested additional-information flag enabled, each requested active Section ID/Name, and exactly one applicable Value Set or `not-applicable` evidence | Resolve the actual required mapping or user condition; otherwise defer to Core live validation |
| Content Section | Profile Types and Content Section Configuration | Exactly one `profileTypeSectionsLOV` result for the selected type and section, including `SectionId` and `SectionContext` | Use Core live template for native children; resolve only an actual dependency |
| Content Item | Profile Management Content Library Configuration | Exactly one `contentItemsLOV` result for the returned item ID and name, plus the downloaded Content Item template showing Value Set ID and Value Set Name | Use the current registered Content Item template; do not guess a TalentProfile section |
| Rating Model / item values | Profile Rating Model Configuration or Content Library owner | Exact owner-provided configuration evidence for the selected item and rating values | Resolve an actual rating/value ambiguity before submission |
| Translation language | Language setup owner | Exactly one installed `LanguageCode` from `languagesLOV` | Resolve an actual translation-language ambiguity before submission |
| `HRT_PROFILE_ITEMS` DFF context and value | Application Flexfield Foundation | Deployed context and segment/value contract for the target environment, with live `FLEX:HRT_PROFILE_ITEMS` metadata | Use actual live DFF metadata; never invent a context or substitute attribute |
| Attachment data type | Application Attachment Foundation | Downloaded and target-validated Talent Profile attachment template, plus exact supported type and file-processing contract | Use the current target attachment contract; unresolved required file references block |
| Relationship target | Workforce Structures / Profile Management owner | Exactly one supported target identity and relationship contract | Resolve an actual relationship-target ambiguity before submission |
| Data Loader access | Data Load and Migration Foundation | Read access for validation and upload/initiation access only after explicit final-artifact approval | Block live execution but permit local guidance and validation |
| Profile search/index synchronization | Profile Management platform operations | Separately approved `Update Profile Search Keywords` followed by `Synchronize Profile Search Keywords Index`; include optimization only when specifically required, with monitoring and verification contract | Out of scope for data load unless explicitly routed as a separate operation |
| Security roles | Security Console | Owner-confirmed role/privilege assignment | Report authorization blocker; never attempt role changes |

## Evidence and execution contract

Use only exact evidence from an owning skill's confirmed read-only contract
when an actual required dependency needs resolution. Do not assume a missing
local evidence file means the server dependency is missing. Native sources
route through the live Core session via `profile_management_hdl_adapter.py`;
no local archive builder or per-object support list enables or disables them.
Keep explicit user conditions and unresolved required checks in that session's
rule findings. Submission requires its final-preview approval.

Missing saved-value readback leaves verification unverified. It does not change
a confirmed import result or block a schema-valid native submission. Keep
foundation configuration, search/index operations and security changes with
their owners; this load does not configure those dependencies.
