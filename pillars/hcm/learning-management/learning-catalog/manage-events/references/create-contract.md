# Events create contract: business rules and loader capability

> Current execution: use [the live session procedure](session-create-and-activate.md).
> Events captured-input validation replaces saved-preflight/archive validation.
> Historical failure/source observations below are provenance, not current acceptance evidence.


Read before proposing an Event create, including Draft. Describe attributes and
loader template columns describe wire shape; they do not override business
validation. Apply the restrictions below even when metadata says writable or
mandatory. Other operations retain their own source-backed rules.

## Source provenance and observed failure

Inspected read-only on 2026-09-25 in the user-specified ADE view
`gparuchu_bronze1`, under `fusionapps/hcm/components/hcmLearn/`.
The Java paths below are relative to
`common/model/src/oracle/apps/hcm/learn/common/model/`.

| Source | Evidence |
|---|---|
| items/digitallearning/learningevents/rules/LECommonCreateUpdatePayloadRule.java:69-88 | Rejects non-null parent eventTimezone, eventStartDateUTC and eventEndDateUTC. Inspected header revision: st_fusionapps_pt-v2mibhcmbronze/3, 2025-08-07. |
| items/simplecourse/rules/interfaces/DigitalLearningPayloadValidators.java:56-62 | Produces the exact message: Attribute eventTimezone not updatable. |
| items/digitallearning/learningevents/rules/LEPreCreatePayloadValidationsRule.java:72-89 | Calls the common validator before create defaults and validates title/type. |
| items/digitallearning/learningevents/rules/LECreateEntityHandleMandatoryObjectsRule.java:83-88 | Rejects an empty activity list during creation, without a Draft exemption. |
| items/digitallearning/learningevents/rules/processors/LearningEventEntityBeforeInsertProcessor.java:69-74 | Runs the mandatory-activity check before schedule synchronization. |
| items/digitallearning/learningevents/util/EventsActivityManager.java:221-238,273-288 | Sorts activities, rejects overlap, derives parent start/end from first/last activities and timezone from the first activity. |
| items/digitallearning/learningevents/view/LearningEventsVO.xml:2685,3827-3839 and LearningEventsVORowImpl.java:6336-6370 | Parent eventTimezone lacks a metadata write restriction; eventStartDate/eventEndDate are nonpersistent display attributes backed by getters for UTC dates and zone. Their setters alone do not persist the event schedule. |
| items/digitallearning/learningevents/rules/AbstractLEActivityCreateUpdatePayloadRule.java:61-68 | Rejects caller-supplied activityId and activityNumber. Metadata non-null flags do not make these create inputs. |
| items/digitallearning/learningevents/rules/LEActivityPreCreatePayloadValidationsRule.java:101-126 | Requires activity startDate, endDate and timezone; validates ISO dates and converts them to UTC. |
| items/simplecourse/rules/interfaces/DigitalLearningPayloadValidators.java:305-328 and util/DateUtil.java:845-857 | Uses ZoneId, validates seconds-format offset timestamps, then ignores the submitted offset and converts local clock time with the named zone; seconds are truncated. |
| items/digitallearning/learningevents/rules/LEActivityPostCreateDefaultsRule.java:59-60 | Defaults an omitted activity status to ORA_ACTIVE; this is distinct from the parent Draft lifecycle and is not parent activation. |

Load request 11931 failed with 0 loaded / 1 failed and the exact timezone
rejection. The inspected source explains this observed error. The activity
requirements and corrected graph are source-confirmed, not live certification
of a replacement submission or proof that this entire source view is deployed.

The inspected target loader registration exposed only the learningEvents root
section. That observation is target-specific: resolve registration and templates
again during a new preapproval validation, not after approval. No corrected
event load has been executed as part of this investigation.

## Event subtype

Retain an explicit `ORA_WEBINAR` or `ORA_IN_PERSON` subtype for final create
preparation and validate it against the current learning-type lookup. The
Course [Event representation evidence](../../manage-courses/references/spl-eligibility.md#event-representation-evidence)
distinguishes these owner subtypes from the `ORA_EVENT` catalog category.
Describe's generic default must not override this business contract. The
2026-10-15 target lookup enabled Webinar and In-person but did not include
`ORA_EVENT`. Request 95288 had zero loaded and one failed object, with no
explanatory diagnostic; this is not proof that subtype was its only failure.

## Event number character rule

FAAS4 read on 2026-10-06 confirmed the existing event titled `Test` has number
`OLC399922`. Load request 49320 rejected `CS_EVT_355D905340B24EEAA087` with
`Learning Item number in payload should not contain special characters`.
Use the conservative ASCII alphanumeric rule `[A-Za-z0-9]+` for create numbers.
The observed `OLC` prefix is not a mandatory prefix; this evidence does not
establish the server's complete Unicode policy or maximum length.

When no number is supplied, run `scripts/validate_create_contract.py --generate-number`
once during intake and persist its result. It produces `CSEVT` plus 20 hexadecimal
characters without separators. Never ask the user for the generated number.
Validate exact live uniqueness before approval; random generation alone does not
prove uniqueness. Preserve valid supplied numbers and reject invalid ones without
silently stripping characters. A correction requires a new immutable artifact and
its normal approval. Never modify or replay an already approved failed archive.

## Create mapping and stopping conditions

| Intent or field | Create contract |
|---|---|
| Parent identity, visibility and Draft status | Preserve the approved business intent and validate current values. |
| Parent eventTimezone, eventStartDateUTC, eventEndDateUTC | Reject as payload inputs. Never substitute another parent timezone field. |
| Parent eventStartDate, eventEndDate | Use for readback only. Move business schedule intent to activities before constructing the immutable archive; never silently drop the schedule. |
| Activities | At least one scheduled activity must reach Fusion with its parent in the same create operation, including Draft. |
| Activity startDate, endDate, timezone | Supply seconds-format offset timestamps and an IANA zone. Require consistent offsets for that date, minute-aligned times, positive intervals and no overlaps. Resolve ambiguous/nonexistent local times before approval. |
| Activity activityId, activityNumber | Omit from create. Retain returned identifiers for subsequent exact lookup/update selection; do not require them as create inputs because Describe marks them non-null. |
| Activity status | Do not infer parent activation from the server's activity status default. Validate an explicitly requested activity status against its operation contract. |
| Draft gaps | Optional activation resources, capacity and enrollment settings may remain gaps. Missing activities or required activity schedule fields are create blockers. |
| Loader capability | Use core Data Loader live mapping validation and its persisted immutable preflight. Require the parent and scheduled activity rows together in the same core-validated artifact with matching parent keys; consume core artifact facts. No separate Java-source or backend-trace prerequisite applies. |
| Root-only template or separate parent/child calls | Block before approval and upload. Do not create the parent first, propose adding the first activity later, or introduce a Direct REST fallback. Existing child-operation exceptions apply only to already-existing parents. |

The mandatory Data Loader route and existing approval ownership remain unchanged.
Supporting the complete create graph in a deficient registration/backend is a
separate implementation task. Do not relax server business validation.

## Offline checker in the assisted Task Hook workflow

Run `scripts/validate_create_contract.py <input.json>` from this skill directory
while evaluating create input and loader readiness. It makes no network calls
and does not modify its input. Python needs an IANA timezone database (system
zoneinfo or the `tzdata` package); missing zone data is a blocker, not permission
to use a fixed offset.

Input is `{ "event": { ...parent fields, "activities": [...] } }`.
The checker validates business identity, required activities and schedule rules.
It does not accept caller capability flags as loader authorization. Core owns
loader validation. Use the [activity eligibility provider](activity-create-eligibility.md)
to verify the core preflight and compare the final archive graph with intent.

Early input checks do not establish loader readiness. After normal Data Loader
preparation, Task Hook evaluates these same
rules against the exact final artifact before approval. Record the helper's
findings under the applicable input/dependency rule results. A blocked result
must follow the registry's failure path; do not manufacture a passed preview.

Exit 1 / BLOCKED means no approval or submission. Exit 0 /
ELIGIBLE_FOR_FURTHER_VALIDATION means only these offline checks passed; continue
remaining task, live-value, privilege and artifact checks. It is never execution
authorization, activation readiness, or proof of persisted success. Do not rerun
it or refresh metadata on later approval of an unchanged artifact.

## Pacific schedule example

For September 30, 2026, 10-11 AM US Pacific local time, retain this activity
schedule (not a complete executable payload):

```json
{
  "activityType": "ORA_ILT_ACTIVITY",
  "startDate": "2026-09-30T10:00:00-07:00",
  "endDate": "2026-09-30T11:00:00-07:00",
  "timezone": "America/Los_Angeles"
}
```

Expected UTC is 17:00-18:00. Preserve the user's parent title, number, Public
visibility and standalone Draft intent separately. Do not present an upload
approval until the loader can carry this parent-plus-activity graph together.

## Core loader handoff

The activity provider consumes core-verified archive facts and preserves the
Events business restrictions. Core handles serialization, submission, status
and errors. A separate pillar `sameCreateOperation` assertion is not required.
