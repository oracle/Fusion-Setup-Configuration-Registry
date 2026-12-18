# Evaluate As

For supported Continuous administrator creates, Evaluate As selects the person
whose context is requested for ongoing audience evaluation. It maps to
`runAsPersonId`, separately from Assign As attribution and the authenticated Core
principal. Selecting an evaluator never switches OAuth identity, grants access
or proves recipient-population security parity. Once and Events have no Evaluate
As control; retain explicit incompatible input for correction.

## Resolve before audience preparation

After route, ready-task, same-session target/principal, operation scope and
reference-read access checks, select `resolve_assignment_evaluate_as`. Call
`profile_evaluate_as.resolve` through the existing Core REST JSON POST adapter.
The source-qualified endpoint is
`/hcmRestApi/redwood/11.13.18.05/workerSearchesV2`. This is a read-only search.
Framework 9, configured-origin pinning, no redirects and bounded timeouts apply.
Core owns authentication and its normal one-refresh policy; the helper performs
no retries or credential handling. A failure never selects another service or
broader principal. Do not substitute the legacy `/hcmRestApi/indexSearch/workerSearches`:
the inspected legacy implementation does not apply the required securityFilters.

The request always includes `securityFilters={type:PersonSearch,value:EvaluateAsSearch}`,
E/C/N assignment types, PrimaryAssignmentOnly=True, ACTIVE/SUSPENDED status, and
only PersonId/DisplayName/PersonNumber display fields. V2 maps that selection scope
to `FNDDS__WLF_CHOOSE_RUN_AS_DATA__PER_ALL_PEOPLE_F`. This establishes selectable
evaluators; it does not establish an eligible recipient list under their rights.

The reference has `kind` and optional `value`:

- `current_user` with no value is the omitted-input default. Supply `current_user`
  callback using the existing Learning Audience `person_lookup.current_user`
  declared selfDetails/person identity workflow, under the same Core session.
  Require its current target, authenticated username, checked time and verified
  person. Never infer PersonId from a UI `$user.userId`, OAuth subject or username.
- `name` uses a DisplayName search. Fully page current candidates. One exact name
  may resolve; ambiguity or a partial name returns `selection_required`. Show the
  private names/numbers and obtain explicit selection. Repeat the same reference
  with `selected_person_id`; only a current candidate may be selected.
- `person_id` always receives secured validation. `person_number` and `email`
  first use the existing exact Learning Audience identity reader via the
  `identity_lookup` callback. That read discovers identity only; ambiguity retains
  the owner's selection step and never chooses the first person.

Every resolved identity, including self and caller-supplied IDs, requires two
positive independent V2 reads with the PersonId filter and identical identity.
Offset starts at zero, limit is 25, advance by actual item count. Validate
items/count/hasMore/offset/limit and unique identities; at most 40 pages and a
shared 60-second budget, individual POSTs at most 15 seconds. Empty, malformed,
denied, duplicated, changed or incomplete responses remain unresolved/blocking.
V2 Describe is a placeholder in the inspected service, so it is not a schema or
authorization gate. Source-qualified search and strict runtime response checks
are used; ordinary Profiles Describe/loader schema remain mandatory for writes.

The observation returns the canonical PersonId in `body.context.evaluate_as`.
Use this effective context to obtain new audience/reference evidence and build
the AudienceDraft, population and native root. Do not relabel old audience data
with another evaluator. The authenticated principal remains the caller. Preserve
input, candidate results and observation privately in memory; no person data,
search bodies, email addresses or replayable consent in project/repository files.

## Proposal, Core capture and readback

Pass the observation as `evaluate_as_observation` to
`profile_preparation.review_for_proposal`. Continuous requires it even when the
user omitted Evaluate As. The reviewer validates current Profiles Describe and
writable loader field, same target/principal/item/evaluator, integrity and age
at most five minutes. The selected ID and the audience context must agree.
Explicit invalid/conflicting native values remain findings. Origin is
User-provided or Inherited/defaulted: current user; effective supplied field
origins remain preserved. Collect acceptance of the proposed evaluator in that
profile's intake; sharing it across profiles requires
[explicit scoped confirmation](friendly-intake.md#per-profile-answers-and-explicitly-shared-values).
This can be grouped with other proposed defaults for the named profile and is
not a second execution approval.

Retain `evaluate_as_preparation` alongside frequency and renewal preparations.
Use `bind_evaluate_as_population` with the exact root import key and
`validate_evaluate_as_capture` against the complete selected batch's actual Core
session records at awaiting_task_rules. It checks runAsPersonId/processingRule,
current context, freshness, capture keys and exact scope. Apply the ordinary
catalog, audience and task checks as well. Digests detect accidental/stale edits,
never authenticate observations or authorize writes. Core retains its immutable
preview and single approval. Changes to evaluator reopen audience resolution and
require a revised proposal and new capture.

After terminal successful loading, the independently resolved same-origin
profile GET includes runAsPersonId, processingRule, assignmentProfileId,
assignmentProfileNumber, learningItemId and assignmentType. Require current
readable attributes, complete response and the original successful load receipt.
`reconcile_evaluate_as` compares the captured expectation; for generated numbers,
pass `resolved_profile_number` from the
[exact-number readback](profile-contract.md#generated-numbers-after-a-successful-create).
The import receipt need not return a profile ID. A conflicting supplied ID,
missing saved ID, changed mode, failed load or incomplete read returns
UNVERIFIED/nonzero. VERIFIED_EVALUATE_AS proves
saved evaluator/mode only. Keep recipient/processing verification separate and
never replay creation to repair a mismatch. A long job does not renew approval
or invalidate the retained readback expectation.

## Source provenance and limits

Claw read-only source inspection on 12 November 2026:

- VBS Main-HCM-Learning/learning-administration-ui main,
  `dynamicLayouts/self/learningAssignmentProfiles/layout.js` revision
  `884bca13cc05c97fee5946b2ab5622bc8d65067e`, lines 154–195, scoped request builder;
  `chains/fetchWorkersChain.js` revision `a565aedea1650f905a2b711f758be674b5ede5ce`,
  lines 25–31, UI service alias. Existing metadata defaults to `$user.userId` and
  the Continuous layout supplies the control; Once cleanup removes it.
- ADE Code Search series FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64, index displayed
  2026-11-10 12:51:58 UTC. Under
  `fusionapps/hcm/components/hcmCore/people/indexSearch/publicModel/src/oracle/apps/hcm/people/indexSearch/publicModel/`:
  service/WorkerSearchesV2Service.java (maintainer source evidence retained outside distribution), header revision `/st_fusionapps_pt-v2mibhcmbronze/12`, lines 73–125 and 178–197 (POST shape/display fields; placeholder Describe);
  `schema/WorkerSearchesV2Input.java` lines 48–62 and 192–224 (query/searchFields,
  securityFilters, filters and input validation);
  `util/PeopleIndexSearchPublicModelUtil.java` lines 72–90 (versioned Redwood URI);
  `handler/WorkerSearchesV2Handler.java` lines 144–228 and 640 onward (filters and
  security dispatch);
  metadata/WorkerSearchesV2SecurityMetadata.xml (maintainer source evidence retained outside distribution), lines 137–151 (Choose Run As FNDDS).

Named dated ADE label and other file revisions were not established. These
sources qualify this V2 consumer independently of the UI alias's runtime
registration. They are not deployed-target parity or a public API guarantee.
Current source/schema/access checks still apply. Offline tests cover selection,
default identity, security request, paging, denied/stale/changed evidence, context
invalidation, proposal/capture and saved IDs. No live evaluator-specific create or
future processing under another evaluator was performed for this change.
