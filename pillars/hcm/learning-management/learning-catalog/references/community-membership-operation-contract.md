# Community membership operation contract

This maintained contract records known semantics and limitations. Confirm current
target metadata, privileges, registration and processing through the selected
workflow; these mappings are not deployment or live acceptance proof.

| Operation | Contract and verification limits |
|---|---|
| Individual member identity | `membershipCriteriaType=ORA_DEST_INDIVIDUAL`; `membershipCriteriaTypeId` receives selected worker `PersonId`. Direct `membershipCriteria` create is under parent `learningItemNumber`. |
| Member type on creation | Voluntary: `membershipType=ORA_JOIN_ASSIGNMENT`; required: `ORA_REQUIRE_ASSIGNMENT`. |
| Manager creation | `userAccessPersonId=PersonId`, `userAccessType=ORA_CMNTY_MANAGER`; create under parent's `userAccess`. |
| Existing member type change | `userAccessType` supports `ORA_CMNTY_REGULAR_MEMBER` ↔ `ORA_CMNTY_REQUIRED_MEMBER`; setter adjusts eventType. Other existing type changes throw. |
| Direct individual criterion removal | Withdraw the exact active `userAccess` assignment with `userAccessStatus=ORA_ASSN_REC_WITHDRAWN` and `userAccessStatusChangeType=ORA_WITHDRAW_SPEC`; criterion state is not a prerequisite for this route. |
| Manager removal | Update the exact manager access key with `userAccessStatus=ORA_ASSN_REC_WITHDRAWN` and `userAccessStatusChangeType=ORA_WITHDRAW_SPEC`; require another active manager. |
| Direct criterion processing | UserAccessGroupVOImpl.afterCommit invokes ProcessUserAccess ESS submission and logs exceptions. Accepted criterion write alone is insufficient proof of the final person role. |
| Process User Access job contract | `JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ProcessUserAccessJob`; Scheduler application `EarHcmEss`; pass `submit.argument3=ORA_WLF_ASSIGN_TYPE_EXPANSION` as STRING. The third argument selects expansion, not reconcile. Submission is conditional on `ProfileOptionUtil.isProcessUserAccessEnabled()`. The backend passes no community/person selector; expansion processes eligible pending assignment events broadly. |
| Last-manager guard | Withdrawal checks other manager records using database and entity rows and throws if none remain. This is not proof of concurrent request safety. |

## Execution boundary

Use current registered Data Loader mappings for mutations. Member and manager
withdrawal requires the exact active userAccess row, ORA_ASSN_REC_WITHDRAWN and
ORA_WITHDRAW_SPEC. Retain another active manager when removing a manager.
Independently verify the requested role is absent and unselected roles are
preserved. Group-backed membership may return during later processing; report
that uncertainty separately. Closed approval/rejection and concurrent last-manager
behavior remain unqualified. Accepted loads do not establish role outcomes.
