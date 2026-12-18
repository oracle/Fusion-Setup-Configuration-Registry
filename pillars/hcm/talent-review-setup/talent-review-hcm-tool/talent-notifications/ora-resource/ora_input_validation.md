# Input Validation

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent | Business request and guidance_only, inspect_current_settings, implementation or continuation | Ask which operation is wanted | Classify inspection without assigning a desired state | Always | |
| Target context | Selected project and configured target environment; recorded request for continuation | Block external steps | Use the active routed project and configured target, not uploaded host hints | Live modes | |
| Change request | Exact selected notifications and explicit enabled/disabled values | Request selection or desired state | Review target inventory and record exact choices | Implementation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Inspection has requested_enabled or import intent | Block; request explicit implementation instead | inspect_current_settings | |
| Task catalog availability, CSV flags and FSM mode disagree with the task contract | Stop with catalog mismatch | Live modes | |
| Export ZIP, SHA-256, metadata task/environment/completion, headers or rows are invalid | Block before reviewing or writing an import | Inventory preparation | |
| Zero or ambiguous HRR exact matches | Show reason and candidates; do not select implicitly | Named notification request | |
| Review or normalized selection hash changed | Regenerate and reconfirm; never reuse prior approval | Preparation or readback | |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.INPUT | decision | 1 | validate_input | guidance->TRN.GUIDANCE;valid->TRN.DEPENDENCIES;invalid->TRN.BLOCKED | none | stop | Classify request; validate intent and target context. |
