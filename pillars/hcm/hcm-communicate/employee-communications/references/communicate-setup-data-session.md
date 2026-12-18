# Communicate setup data session

Use this route for derived Employee Communications FSM candidates.
The Employee Communications session module wraps unchanged Core Data Loader.
The task's catalog flags, business rules, export approval, and Run Book prerequisites remain mandatory.
The approval rules below govern every live Employee Communications Data Loader route.
REST parent, child, and lifecycle loads retain their declared adapters.
The command and transformation API below prepare derived FSM candidates only.

```bash
python3 -B pillars/hcm/hcm-communicate/employee-communications/scripts/communicate_setup_data_session.py \
  "<fresh-export.zip>" --interactive-session --operation <operation> \
  --values '<exact-business-values-as-JSON>' \
  --task-context "<selected-task-context.json>" --task-name "<exact-task-name>" --sequence <sequence>
```

Read the adapter's `--help` and the selected task's ordered rules before preparing values.
Only documented fields and operations are supported; current ASM metadata controls member names.
For `template-filter-new`, supply the original source export and `--target-export "<fresh-target-export.zip>"`.

## Operation-specific inputs

Keep technical fields internal; preserve each task's business-language intake.
`template-create` requires the resolved `TypeCode` alongside `DesignName` and `EmailEditor`.
Resolve `TypeCode` through the existing task lookup rules; do not invent it or ask during business intake.
The editor selector accepts `Basic`, `Advanced Block`, or `HTML`.
The adapter generates `MessageDesignCode` internally from the captured export.

`template-status` accepts one `MessageDesignCode` and `DesignStatusCode` pair.
For multiple transitions, use `--values '{"Transitions":{"CODE1":"ORA_ACTIVE","CODE2":"ORA_INACTIVE"}}'`.
Every selected target must resolve exactly once and retain its linked rows.

`team-create` defaults to a standard Draft team (`ORA_CAMP_COMM_TEAM`).
An explicitly requested Express team uses `ORA_BU_COMM_TEAM` and the documented `EMP_EVENT` subscriber.
Both team types remain Draft; FSM fallback never adds children or performs lifecycle transitions.

## Capture and approval

The offering-local adapter captures original export bytes once.
Task transformations replace existing CSV members in memory and preserve metadata and unrelated members.
The adapter validates derived members before any Task Hook event.
Task Hook sees those derived members, and their content binds the approval digest.
Its `nativeSources` contains the derived candidate; `fsmBaselineSources` contains original export members.
When target comparison is required, `fsmTargetSources` contains the separately captured target export members.
Each entry retains its captured source name, exact archive member name, and decoded text when applicable.
Evaluate candidate deltas against those captured baseline and target fields, without rereading source files.

Display Core's returned approval Markdown unchanged and obtain a later contextual affirmative.
Keep target settings, business deltas, hashes, and the preview ID inside the retained session.
Before approval, do not generate DAT or ZIP.
Never persist generated payloads, snapshots, hashes, previews, or approval files.
Only the same approved session generates its ZIP in memory and submits once.
Do not reread source files, configuration, or live metadata after approval.
A changed or lost session requires fresh validation and approval.
Return accepted initiation immediately; use status helpers only after a later status request.
Post-import verification remains separately requested and subject to its own export gate.

## Source artifacts and offline deliverables

Original authorized exports remain under the selected project's exports directory.
An unchanged, user-supplied native FSM ZIP may use the ordinary Core session.
This distinction does not authorize modifying a native archive outside the candidate session.
Legacy file helpers remain available only for explicitly requested offline deliverables.
Their alias, overwrite, path, and source-preservation checks remain mandatory.
An offline artifact does not authorize a live load or bypass the retained candidate route.

## Employee Communications integration API

The Employee Communications `scripts/communicate_setup_data_session.py` exposes `create_fsm_candidate_session(args, transform)`.
The callback receives immutable captured member bytes and the selected task code.
The optional `comparison_sources` argument accepts captured Core `SourceSnapshot` objects.
Comparison snapshots must have the same task binding and remain separate from the upload sources.
Their identities and bytes bind the same approval and are released when the session ends.
It returns replacements for existing CSV members without creating a ZIP.
The wrapper retains Core's source capture, Run Book checks, approval, expiry, and one-attempt submission.
Pillar transformations own business defaults and permitted field deltas.
This adapter does not change generic Core behavior or authorize another Fusion execution route.

For baseline rule evidence, the adapter uses Core's `Load` record and
`captured_sources` projection, which also supplies the public `LoadSession.event`
contract. A native FSM record preserves Core's business-member selection,
bounded archive capture, source/member identities and binary encoding.
The task adapter projects only its already validated CSV replacements onto that
captured evidence. It does not reproduce Core's archive-member classifier.
