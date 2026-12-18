# Community capability assessment

Use the selected task and maintained [operation contract](community-operation-contract.md)
to assess requested scope. Current target evidence is required for each operation.

**Overall: feasible in stages, but full end-to-end automation is not yet ready.**
Some product operations have no qualified adapter in this release. A known
product behavior does not establish a supported route on the selected target.

| Group | Requirements | Feasibility and remaining work |
|---|---|---|
| Basic setup — all three | Find/create/edit correct subtype, title, summary, visibility, featured dates | High. Parent preparation exists; Category/Topic UI mapping confirmed. Add declared update adapter and readback. Official create still opens ADF; newer Redwood Summary requiredness remains a release clarification. |
| Managers and security — all three | Authorized operations, creator manager, preserve last manager | High. Current backend enforces permissions and protects last manager. Creator assignment can fail after commit: separate role readback is mandatory. Verify subtype grants and concurrent removal behavior. |
| Catalog structure — all three | Category → Topics; Topic/Official → learning; add/feature/remove links only | High. Association and selector UI mappings exist. FSCR needs child adapters, date/key validation, duplicate checks and independent result verification. |
| Individual membership — all three where applicable | Add distinct manager/member roles, required ↔ voluntary changes, withdrawal, Closed approval | Medium-high. Role transitions and soft withdrawal confirmed. Separate manager creation is required. Closed approval's exact method/payload still needs service confirmation. |
| Bulk membership — all three where applicable | Person/file/criteria selection, role, evaluation rule and withdrawal choice | Medium-high. Direct criteria UI exists and uses membershipType. Validate each method/upload and report person-level asynchronous outcomes; accepted criteria is not completed membership. |
| Member groups — all three where applicable | Once/Continuous, explicit withdrawal for Continuous, edit/remove/reconcile, legacy preservation | Medium. Backend nested groups and automatic ESS submission exist. Explicit process-action contract, job receipt, removed-member exclusions and legacy cases remain blockers for complete automation. |
| Contributions/conversations — Official and Topic scope | Explicit supported settings and member-versus-manager behavior | Conditional. Topic create/edit payload has no contribution field; newer design says supported. Confirm intended release and writable contract. Do not copy Official capability to Topic or Category. |
| Media, materials, DFF, skills | Independent child operations, active references, post-create skills, upload completion | Feasible with more integration. Parent create does not implement these children. Confirm limits, metadata, separate permissions and each result. |
| Community assignments — Official only | Assign community learning to required members; constrained edit/cancel and learner impact | Blocked for automation. Need assignment-owner route, attribution, lifecycle payloads and terminal processing evidence. Design requirements are documented. |
| Ratings/comments — Official and Topic | Read feedback; privileged moderation of exact target | Blocked for moderation automation. The inspected community ratings child disables DELETE. Resolve the intended learner-rating service/method and privilege; Category is out of scope. |
| Counts/export | Actual active roles, paginated members, explicit row caps and per-person outcomes | High for read/export integration. UI pages 500 active member rows. Add complete pagination, cap disclosure and processing/index-delay handling. Do not hard-code manager count to one. |
| Approval/concurrency | Approved exact artifact; detect stale parent, roles and relationships | Partial. Approval/preflight exist. Loader concurrency protection is unproven; target ETag/version or equivalent and race acceptance tests are needed. |

## Clarifications needed to close the remaining gaps

- Product/release owner: which branch/release implements the newer Official
  Redwood flow and Topic contribution control? Is Official Summary mandatory in
  the selected execution route, or only through a configured UI rule?
- Membership service owner: exact explicit group-process action, response/job
  tracking, Closed approval payload, removal-exclusion and legacy behavior?
- Assignment/rating service owners: supported operations, attribution, writable
  fields and privileges for the requested lifecycle/moderation actions?
- Target environment owner: enabled features, grants, metadata and an approved
  synthetic acceptance environment, including concurrent-change cases?

These are concrete contract/deployment gaps. They do not require asking business
users for technical codes. The three task contracts retain all 24 requirements acceptance
cases; no live pass is claimed by this review.
