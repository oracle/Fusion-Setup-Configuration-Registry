# Events activity eligibility and final artifact checks

> Current execution: use [the live session procedure](session-create-and-activate.md).
> Events captured-input validation replaces saved-preflight/archive validation.
> Historical failure/source observations below are provenance, not current acceptance evidence.


> **Current import route:** Core Data Loader uses a live `--interactive-session`. Saved preflight envelopes, ZIP handoffs and file-based approval previews are retired. The file-based commands below are historical design context and must not be executed. Select the current task and source in the Learning interactive import workflow.


Parent Event create uses `scripts/event_activity_contract.py` at the Catalog
level through `catalog_foundations.collect` and `catalog_preflight.assess`.
This read-only provider follows the Self-Paced content validation pattern.
It uses existing owner reads and introduces no endpoint, executor or approval.

## Evidence

For every `manage-events` parent create, including an omitted or false
`scope.new_children`, collect the exact live UCM template, registration and
Event Describe through the existing cached readers. Require both Create
operations, the registered `activities -> learningEvents` hierarchy, required
columns, writable payload fields and these exact item-number key mappings:

- Parent: `ORA_SURROGATE_KEY`, `LOCAL`.
- Activity: `ORA_PARENT_SURROGATE_KEY`, `PARENT`.

`RestAction` must occur once in each template section. It is an internal loader
control, so absence from business-attribute metadata is permitted. The activity
parent key is transport linkage; it is not assumed to be an activity REST field.
Evidence is bound to the environment, host, principal, Runbook, operation and
request fingerprint using the existing fifteen-minute freshness envelope.
Generic asserted capability flags cannot replace this provider observation.
Existing-parent activity operations retain their task-owned operation checks.

## Retained graph and final artifact

Keep preliminary user intake unchanged until preparation resolves automatic
numbering and live wire values. Before final preflight, retain the exact planned
business graph under `inputs.event`, with an `activities` array. Include a
nonblank approved activity `title` and resolved `activityType` for each activity.
Do not guess classroom serialization or silently copy a title without the
applicable approved copy rule. Reference/resource and live-value validation
remain separate owners.

Run final preflight with the core-prepared ZIP via `--artifact` and
its `artifact_sha256`. Require exactly one Event row and exactly the requested
activity rows. All data rows must be `MERGE`, `RestAction=POST`, with the same
parent `learningItemNumber`. Extra populated sections, missing activities,
changed fields, invalid parent references and unexpected columns block.
Core controls supported headers and empty sections. Final rows must exactly match retained
intent; this narrow provider accepts explicit scalar strings and does not
silently remove empty or unmapped fields.

Reuse the existing Events business validator for timezone/offset agreement,
chronological intervals, overlap, required fields, forbidden parent schedule
inputs and server-owned activity identifiers. Do not set loader capability
flags merely to run those business checks. The `event_activity_artifact`
finding reports exact-byte validation separately from metadata readiness.

## Core Data Loader is the loader authority

Use normal core Data Loader conversion, live schema/mapping validation and
immutable ZIP preparation. Pass the resulting persisted envelope path as
`preflight_envelope` in the Catalog request. Final preflight invokes core's
`task_artifact_facts.py` read-only adapter, with the expected host, environment,
Runbook and `CUSTOM_EVENTS` task. Core verifies `taskRouted`, `mappingComplete`,
the envelope integrity and exact archive bytes. Events consumes those returned
rows; it does not parse or construct a replacement loader preflight.

The artifact must contain the Event and its scheduled activities together,
linked through the registered parent key. The pillar does not inspect Java
source, require a backend request trace or ask for a `sameCreateOperation`
flag. Core owns serialization and load execution. Registered child linkage and
core-verified rows are the supported preparation contract; actual Fusion
acceptance is verified through core load status and declared readback.

The standalone create checker now checks business fields and schedules only.
Its successful exit means eligibility for further validation, never load
approval. CAP, privileges, resources, DFFs, current state, Task Hook validation
and exact-artifact approval remain required. No direct REST fallback or
parent-first/first-activity-later workaround is introduced.
