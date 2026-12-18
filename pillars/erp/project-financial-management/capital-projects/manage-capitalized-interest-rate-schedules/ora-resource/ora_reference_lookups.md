# Manage Capitalized Interest Rate Schedules reference evidence

## Required Reference Evidence

| Reference | Evidence to supply | Acceptance |
| --- | --- | --- |
| Schedule state | Schedule name, version names and dates, multipliers, hold and build state | Require all affected versions and neighbors. Use exact hierarchy, organization and rate identities. |
| Named hierarchy | Target hierarchy, version, start and multiplier organizations | Require exact active target identities, dates and branch membership. |
| None | Configured target hierarchy type None, target no-hierarchy version and All Organizations start value | Verify target mappings for the schedule and version. Skip tree membership. Resolve the multiplier organization and named rate independently. |
| Multiplier organization and rate | Exact target organization and capitalized interest rate | Require verified eligible matches for the operation. The no-hierarchy start value does not identify a multiplier organization. |

These are evidence requirements for the local dependency step. Select authorized reads only through the active implementation workflow and the owning skill. For task-level export, verify the exact task and target, terminal export state and relevant rows. Treat a failed lookup, complete zero-match result, ambiguous result and verified ineligibility as distinct outcomes.
