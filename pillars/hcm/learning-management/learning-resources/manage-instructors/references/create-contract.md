# Standalone creation and shared handoff

## Evidence and readiness

Functional behavior is defined by this packaged contract.
Examples are illustrative. Current deployed metadata and the supported adapter
must establish execution readiness.

The supplied authoring payload declares learningInstructors, ADF_REST,
ORA_HCM_REST, MERGE_DELETE, MandatoryOnCreate=personId, surrogate instructorNumber,
WLF_RESOURCES_B.RESOURCE_NUMBER, empty user/foreign keys, null PostUrl/PatchUrl and
no EffectiveDated override. It does not prove current deployment, writable fields,
generated identity/defaults or child support. Never write tables from this metadata.
The last project metadata check returned HTTP 502 twice after authentication;
neither registration absence nor readiness was established.

Later metadata-only inspection (2026-09-23) succeeded for the instructor describe
endpoint. Its resourcesDFF custom attributes learnDffResChrac, learnDffResNum,
learnDffResDate and fawqaWlfResourceDff, and __FLEX_Context, reported mandatory=false.
ResourceId reported mandatory=true as parent identity, not custom user input.
This is point-in-time project evidence, not a universal tenant default or proof of
Data Loader child omission. The separate inspection route cannot grant create readiness.
The later validate-configuration route combines live global/context/default metadata
with the source-confirmed parent-entity DFF mapping for narrow root-only preflight;
it does not claim a successful write or verified runtime defaults.

Mandatory checks before a create preview:

1. Ready, current shared task graph, exact CUSTOM_MANAGE_INSTRUCTORS context.
2. Intended target and current account; active project Run Book with the instructor
   task. Do not reuse CAP task identity/approval or create a Run Book implicitly.
3. One uniquely resolved nominated ACTIVE person per row; explicit partial-name
   selection, fresh identity and complete accessible duplicate check. No inferred
   identities, intra-batch duplicates or existing-instructor updates.
4. Functional/data privileges WLF_MANAGE_TRAINING_RESOURCES and
   WLF_MANAGE_TRAINING_RESOURCES_DATA, PublicPerson scope and applicable loader/UCM
   privileges assessed using shared policy. Successful GET alone is not write proof.
5. Assess ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED; conditional
   ORA_WLF_LEARN_FILTER_BY_SET_MAPPING and deployed WLF_RESOURCE_DFF mandatory
   fields/value sets. Execute the root-only checker with `setFiltering: "inspect"`
   to resolve the exact definition HTTP 404 or current-session effective N as
   disabled. Preserve its evidence and notice. Effective Y requires an accessible
   Set and supported mapping; missing/denied/ambiguous values remain unresolved.
   Legacy Set deferral is no longer accepted. Follow prerequisite-inspection.md
   and require its current configuration_validated result.
   Required or supplied DFF inputs still require their owning provider. Set-enabled creation is supported when the live registered root schema includes `setId` and the selected Set is accessible.
   Booking search
   profile/index/ESS prerequisites do not gate basic instructor creation.
6. Exact deployed BO/template, explicit create mapping, personId input, generated
   instructor number/ID, optional trainingSupplierId mapping, status and availability defaults verified.
   MERGE_DELETE is not sufficient proof. Missing target evidence is not approval.

The first increment accepts the minimal root only. Additional required Set/DFF
fields block it until their verified mapping is added; this limitation is not a
waiver of required tenant configuration. Optional supplier association is supported after exact active resolution; child writes remain separate.

## Preparation and live approval

Read current `core/data-loader/SKILL.md`, its task-rule execution guide and
[Learning interactive import](../../../learning-management-common/references/interactive-import.md).
Core owns captured source/schema, task validation, preview, approval and submission
in one live process. Saved preflight/approval envelopes and a second submit command
are not execution routes. Never generate a DAT/ZIP for approval or persist Core
captures, hashes or previews.

1. Retain the validated person/supplier proposal and all creation answers. Prepare
   one private technical XLSX with a learningInstructors root sheet containing
   personId and RestAction=POST, plus trainingSupplierId only when selected and setId when filtering is enabled. Pass the current target-bound configuration result to build_proposal(configuration=...). Select each row Set from accessibleSets, preserve its exact digit-string ID in intake, capture and readback, and refresh configuration before every preview. Keep
   child data out of this source. Generated identities, optional DFF and Set inputs
   remain subject to the current configuration checks above. The customer-facing
   intake workbook remains the separate business-friendly template.
2. Start the declared Learning launcher from the repository root:

   ```text
   python3 -B pillars/hcm/learning-management/learning-management-common/scripts/learning_import.py
     --source <private-instructor-source.xlsx>
     --business-object learningInstructors
     --task-context <current-project-task-context.json>
     --task-name "Manage Instructors" --sequence <current-sequence>
     --properties <selected-properties> --run-config <project-run-config>
     --token-cache auto --no-open-browser
   ```

   Keep that process and its stdin/stdout connection live across chat turns. A
   lost, expired or cancelled session requires fresh preparation and approval.
3. At awaiting_task_rules, use only Core's returned records/nativeSources for
   source content. For this structured XLSX route, pass the current event and
   retained proposal directly in memory to instructor_workflow.inspect_captured,
   or to `instructor_workflow.py check-captured --input-stdin` as
   `{"event": <current-event>, "proposal": <retained-proposal>}`. Do not save the
   event to a file or reread the XLSX. This domain check verifies exact root-only
   POST rows, people, supplier values and order; it supplies no execution authority.
   The old check-archive command is only a diagnostic for an existing archive,
   not a prerequisite or approval route for a live session.
4. Execute every rule resource in Core's returned order, including fresh identity,
   duplicate, privilege, Set/DFF and configuration checks. Send one rules command
   with the actual ordered ruleResults to the same session. Captured-row success
   alone must never mark unrelated checks passed.
5. Send preview and show Core's Markdown unchanged. A blocker receives its
   corrective action, not an approval question. Retain the returned previewId only
   with the live session handle. Candidate selection and root/VILT intent are not
   load approval.
6. After the user's exact load approval, send approve with that previewId to the
   same process. Core generates DAT/ZIP only now, in memory, then uploads and
   initiates once. Do not create or replay disk approval envelopes, refresh the
   source, or start a separate submission command. On changes, cancel and prepare
   a new session. Reconcile uncertain outcomes; never retry a write automatically.

## VILT during instructor creation

Retain the explicit optional VILT decision independently of supplier, materials
and custom-field decisions. For Yes, follow [Instructor VILT](instructor-vilt.md):
select an enabled configured provider and an active dependent account, retain the
provider username and status, and run the current target/loader preflight before
root creation. Missing mappings block the accepted combined journey; proceed with
the root alone only if the user explicitly defers VILT.

After root loading reaches verified success, use the actual returned instructor
number and matching person/resource identity for the separate VILT child request.
Refresh expired provider/account proofs, complete request-bound foundations, and
start the VILT adapter's own live Core session. Root approval does not authorize
the child load. Verify the association and preservation of the root/DFF/other
associations. If the child is blocked or fails, retain the successful root and
pending VILT details; resume the child operation without recreating the instructor.
The packaged route currently uses these two separately approved operations and
does not claim atomic instructor-plus-VILT creation or external scheduling readiness.

## Submission and verification

Return initiation output immediately, preserving shared Markdown. Follow the parent
runbook contract using shared get_data_load_info.py for terminal
status, loaded/failed counts and row-level errors, then declared shared GET readback
by each personId. Do not equate submission, completed job and verified business
state. Require exactly one accessible instructor, linked person, generated number,
instructorStatus and the expected supplier association or omission; missing response fields stay unknown.
Readback names instructorStatus (UI layout.json:83), not CAP's status attribute.
Scheduling availability and child state remain separately unverified.

For a partial batch, correlate every approved row and retain successes; never
replay the whole batch. A concurrent WLF_LEARNTOP_DUP_INSTRUCTOR rejection needs
read-only reconciliation. No cleanup deletion, configuration repair or extra load.
