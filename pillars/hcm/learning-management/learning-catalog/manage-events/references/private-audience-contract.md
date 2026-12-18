# Private Events audiences: implementation and acceptance

Requirements EVT-AT-04: implementation baseline v14; live acceptance compared with v16.
Updated November 4, 2026 (UTC).

## Implemented

Person numbers, exact names/work emails and User Group names/numbers are accepted in dialogue and
an optional Audience sheet linked to Event title. Require nonempty Private
selections. Resolve exact identities through read-only owner lookups; reject
zero/multiple matches, aliases resolving to duplicate members, inactive or
unprocessed groups and denied access. Preserve selections on failure. Public
creation stays unchanged. Learner access is separate from CAP administration.

The prior blanket blockers are replaced by current-contract qualification:
standalone ADF REST learningItemAudiences, MERGE support, registered parent/source
fields, exact LOCAL relation key mapping, reviewed server defaults, current
Describe Create/finder support, independent exact audience-create authority,
and request-bound evidence. See [source evidence](private-audience-source.md).
configured target BO 25046949126599574 is registered. Association type is ORA_ELEARNING.
Metadata absence/drift, failed access, expiry or changed input blocks execution.

## Required execution order

1. Qualify the complete audience route before proposing a new Private Draft.
2. Approve/create the Draft and every activity together through Core Data Loader.
3. Retrieve terminal results and independently verify the exact Draft/activity graph.
4. Use event_audience_session.prepare_request with the creation receipt and fresh
   readback, then collect current identities, access, registration and parent.
   Existing associations block replay and require reconciliation.
5. Prepare a separate source using write_source. event_session_runner selects
   business object learningItemAudiences for phase audience. Its retained session
   validates Core captured rows, exact task rules and POST-only parent linkage.
   Display exact people/groups, obtain a separate Core approval and submit once.
   Immediately before submission, re-read the parent, all activities, selected
   identities, access, registration and existing associations. Stop on changed
   business state or expired captured evidence; never renew approval evidence
   in place. A state change outside this workflow does not establish a passed
   activation test.
6. Correlate terminal processing and verify the complete learner audience set
   through the audience finder. Partial, extra, duplicate, wrong-parent or CAP
   records block activation. Preserve the Draft; never recreate/replay.
7. Fresh separate activation validation requires current exact audience readback
   as well as every existing activity/access/resource prerequisite and approval.
8. After all requested work, offer final optional OSCS indexing. No UI verification.

Core retains conversion, serialization, upload, initiation and approval. No direct
REST audience mutation, saved approval reconstruction or automatic association
retry exists. Existing-event maintenance, visibility conversion and removal are
outside this increment.

## Acceptance accounting

Implementation: intake, qualification, separate capture/session adapter and
activation gates implemented. Offline regressions cover generated mappings,
changed/missing/duplicate/wrong-parent capture, expiry/cancellation/wrong process,
duplicate approval, exact/partial audience readback and CAP exclusion.
Live Describe/registration and source investigation completed. On November 4,
2026, previously observed target request 201804 created Private Draft OLC563145 and activity OLC563147;
terminal processing and exact Draft graph readback passed. Separate approved
audience request 202652 / UCMFA185907 then completed ORA_SUCCESS with one loaded
row and zero errors. The complete audience finder verified exactly Person
Dept_Test_A_003, parent linkage and ORA_ELEARNING type; CAP relations did not
satisfy this check. Parent/activity business data remained unchanged and the
event remained Private Draft. Activation and included/excluded learner-session
outcomes remain **not run**, not a certified live success. Private Group Draft
OLC563214/activity OLC563216 passed request 203527; separate group load 203688
verified exactly OLC293015 / ORA_LEARNING_ORGANIZATION / 300100662356964 with
unchanged parent/activity business fields. That Active/processed group is empty;
positive member access remains blocked. Private Mixed Draft OLC564193/activity
OLC564195 passed creation request 204336. Separate request 204365 loaded two
objects/lines with zero errors; exact Person and User Group persistence and
unchanged business fields passed complete readback. Thus Person, Group and Mixed
association processing/persistence are verified on these fixtures; activation
and learner-session outcomes remain incomplete. Live rejection must identify
the exact stage and be handed to its owner; no fallback or registration publication.

The Self-Paced read-only resolution/metadata/readback helpers are reused.
Its direct REST writer is not reused. The latest merged Learning Paths audience
implementation is preserved; Events uses its own qualified Data Loader route.
This increment does not replace either workflow.


Fresh 2026-10-30 qualification after Core sign-in: the synthetic Person Dept_Test_A_003 resolved and separate audience route/access qualified. No Draft or associations were created; all classroom lookups returned zero accessible matches, so the dependent in-person fixture load remains blocked. Root audience-create access cannot waive directory, person-scope or loader denials.
