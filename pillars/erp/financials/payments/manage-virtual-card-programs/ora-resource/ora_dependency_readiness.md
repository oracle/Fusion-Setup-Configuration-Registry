# Virtual Card Program Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing prerequisite configuration | Verify existing bank, payment system, account and instrument identities and eligibility; do not create their master data in this task. |
| 2 | Program and assignment ownership | Use fresh baseline and global instrument-assignment evidence; reject conflicts before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| VC.PREREQUISITES | Existing bank/platform/account/instrument | Yes | Create or affected assignment | Blocked | Existing Fusion setup evidence through supported owning setup/export/UI workflows |  | Import-hook matching alone does not prove eligibility or uniqueness | Stop until exact prerequisites are evidenced; no guessed endpoints or invented IDs | Business reference names; FSM hook derives internal IDs |
| VC.OWNERSHIP | No conflicting funding assignment | Yes | Usage create or update | Blocked | Fresh Fusion program/usage export and prerequisite ownership evidence |  | Usage alternate key excludes parent; instrument uniqueness is broader | Require exact owner and no global conflict; never reparent or move an instrument implicitly | Verified parent program and existing alias |
| VC.READY | Prerequisites and ownership proven | Yes | When both prior conditions are evidenced | Satisfied | Recorded current Fusion evidence |  | All identities and relationships are established | Continue only with evidence bound to the current candidate | Verified business-reference context |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VC.DEPENDENCIES | step | 30 | resolve_dependency | pass->VC.DEFAULTS;fail->VC.ISSUES | VC.LOOKUPS | stop | For this task |

## Evidence

| Source ID | Source | Location |
|---|---|---|
| SRC-FSM-AMIMPL | VirtualCardProgramServiceAMImpl.java | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/virtualCardProgramService/applicationModule/VirtualCardProgramServiceAMImpl.java |
| SRC-USAGE-EO | VirtualCardProgramCardUseEO.xml | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/publicModel/entity/VirtualCardProgramCardUseEO.xml |
| SRC-BO-REF | SetupBOReferenceAttributeSD.xml | fin/fun/db/data/FinFunShared/SetupBOReferenceAttributeSD.xml |
