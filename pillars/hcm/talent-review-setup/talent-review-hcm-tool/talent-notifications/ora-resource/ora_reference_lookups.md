# Reference Lookups

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_notification_execution_prerequisites | Before any approved export or loader dispatch | scripts/notification_preflight.py local result; selected shared export, setup validation and core Data Loader contracts; configured target, active Run Book/task binding, effective catalogs and core-auth trust validation | Exact task HRT_MANAGE_TALENT_NOTIFICATIONS, configured target, availability and CSV flags Y, mode FSM, blank business object; local ready_for_export result and correct declared service route; core auth establishes identity through that executor; Fusion enforces privileges on the approved operation, not through an advance role attestation | Local dependency readiness and missing requirements; authorization remains not_tested until the approved executor receives a Fusion response; no independently invented authentication or API route | Stop for missing or conflicting evidence; complete the selected workflow, not an exploratory external call |
| resolve_notification_inventory | After routed preflight and immediately approved shared task-level current-data export and shared validation; continuation resumes recorded request instead of importing again | Authoritative same-target completed FSM export for HRT_MANAGE_TALENT_NOTIFICATIONS, HRT_NOTIF_SETUP.csv; trusted SHA-256 and ASM_SETUP_CSV_METADATA.xml; fields NotifId, NotifName, NotifLabel, Description, ProductCode, NotifEnabled | Exact ProductCode HRR; exact supplied label or explicitly typed key; prefer globally unique nonblank NotifId, otherwise unique NotifName with provisional disclosure; semantic candidates require confirmation | Validated HRR inventory, current state, chosen provider keys, target/export provenance; continuation status | Stop missing/ambiguous matches, show reason; never substitute another product or direct REST |
| resolve_notification_readback | Recorded Data Loader import completed successfully, and a separately approved independent shared task-level export has passed shared validation | Authoritative fresh same-target completed FSM export for HRT_MANAGE_TALENT_NOTIFICATIONS, HRT_NOTIF_SETUP.csv and ASM_SETUP_CSV_METADATA.xml; trusted original review/selection digests and fresh export digest | Exact original selected provider keys; unique HRR rows; compare NotifEnabled with original explicit desired state using notification_state.py verify-readback | verified or readback_failed with actual/desired states and export/job evidence | Stop; report missing/ambiguous identities or mismatched state; do not replay import |

These are artifact lookups against routed, validated FSM exports, not user spreadsheet assertions. External export is selected only through the shared task-level-export workflow and explicit approval gate in the execution contract. Helper paths and exact context/CLI contracts are in ../references/selection-review.md.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.INVENTORY | decision | 3 | reference_lookup | inspection->TRN.INSPECTED;implementation->TRN.DEFAULTS;continuation->TRN.READBACK;blocked->TRN.BLOCKED | TRN.DEPENDENCIES | stop | Resolve authoritative HRR identities/states; classify confirmed scope and any continuation result. |
| TRN.READBACK | decision | 7 | reference_lookup | verified->TRN.VERIFIED;pending->TRN.PENDING;failed->TRN.BLOCKED | none | stop | Only successful recorded import reaches approved fresh export verification; a still-running existing request returns pending without export or resubmission. |
