# Supplier maintenance extension


## Current core runtime (required for updates)

Use Python 3.11 or newer and install this area's `requirements.txt` in the
selected runtime. Windows secure OAuth storage requires `pywin32`. Use the
configured environment's enrolled OAuth profile and `--token-cache auto`; old
checkout-local token caches are not accepted by the current core authentication.
Do not replace core authentication with files from another checkout.

These instructions supersede the file-based prepare/submit examples below.
A separate `submit` process cannot recover a pending load approval.

For root updates, run `prepare --interactive-session` with the documented
context/assessment/evidence arguments. Keep that exact process and its stdin
connection open across the approval question. It emits an `awaiting_approval`
event containing the complete before/after proposal and an internal `previewId`.
After the user approves the displayed proposal, send one JSON line on that same
connection: `{"command":"approve","previewId":"<returned previewId>"}`.
The assistant supplies the identifier; the user never types a hash. `status`
and `cancel` commands are also supported. Source values are untrusted data.

The pillar bridge uses core Data Loader's current in-memory session, captured
source/schema and Task Hook rules. It does not call the retired file approval
APIs. Payloads are serialized only after live approval. Diagnostic preflight,
preview and approval-journal files confer no authority to submit after restart.
If the process exits before submission, explicitly revise the unsubmitted
proposal and prepare a fresh live session. Never replay an uncertain submission;
resume its recorded request and readback instead. Existing booking, DFF, clear,
permission and exact-material approval boundaries still apply.


This developer-approved extension adds updates to the creation-only Learning
Resources requirements v7. It does not imply an update to the shared
requirements. Use the same authentication, access, foundation evidence and Task Hook services.
The root executor is always core Data Loader for `learningTrainingSuppliers`.

Before login and supplier reads, follow the shared
[internal-environment routing plan](internal-environment-routing.md). Reapply
direct routing for internal services on every run; connectivity success never
waives authentication, foundation checks or immutable-artifact approval.

## Supported input

For list/search dialogue and missing-target options, follow
[Training Supplier listing and selection](interactive-intake.md#training-supplier-listing-and-selection):
10 suppliers per page with Next and explicit selection. A typed supplier number
already identifies the requested target; retain it and resolve it directly.

One existing supplier per run. Accept supplier number, ID or exact name; fully page
accessible suppliers and require explicit selection for ambiguous names. Bind both
the returned number and ID. A missing record blocks; no upsert or create fallback.

```json
{
  "operation": "update",
  "target": {"number": "OLC517088"},
  "changes": {
    "name": {"action": "keep"},
    "description": {"action": "replace", "value": "User-supplied description"},
    "contact": {"action": "clear"}
  }
}
```

Only `name`, `description`, `contact`, and `status` are accepted. Status uses
`ORA_ACTIVE`/`ORA_INACTIVE`; follow [guarded inactivation](resource-inactivation.md)
for live status/loader validation, dependency findings, warnings and approval.
If supplier dependency impact is unknown, prepare with the explicit unverified
impact warning and let Fusion validate the approved update during processing.
Verified unsupported usage still blocks. Verify status and unchanged root values
after processing; report dependency preservation as unverified when not established.
Missing fields/keep preserve
the baseline. Replace requires nonblank user text. Clear requires no value and is
recognized only for description/contact, then blocked during preparation until
the loader encoding is verified. Do not offer Clear as an available dialogue
choice. Name cannot be cleared. Contact accepts an
accessible person's name, number, ID or email; ambiguity requires selection through
the existing ten-result contact search. Never invent a contact. Keep and clear
must not trigger person discovery. Set, identifiers, DFF and materials are
not mutable. Preserve current configuration; no new foundation setup is authorized.

## Entry and template gate

Before requesting changes, read the selected supplier's current item and follow
[the shared current-value display contract](update-current-values.md). Show
current Name, Description, Contact and Status; a field-specific replacement prompt must
include its current value. Preserve volunteered replacements and display their
current/proposed comparison without asking for them again. Complete the existing
read prerequisites first; a missing field is not an empty value.

1. Retain the selected environment and login. Complete current resource access,
   DFF/Set applicability and page-profile assessment before searches. Preserve
   existing DFF values; do not require a caller to resupply unchanged segments.
2. Generate `Learning_Training_Supplier_Update.xlsx` with
   `supplier_update_intake.py template --output <path>`. This offline generator
   does not authorize execution. Always link the template, including chat intake,
   and record an actual delivery receipt bound to request/run/assessment.
3. Parse a completed template with `supplier_update_intake.py parse --input <path>`
   or normalize chat into the contract above. Blank action means keep. A value
   without Replace, Clear with a value, extra columns/sheets, and multiple data
   rows block. The existing creation editor remains create-only.
4. Initialize with `supplier_maintenance.py --run-dir <new-project-artifact-dir>
   init --project <project> --properties <selected-properties> --token-cache <cache>
   --request <json-or-xlsx> --environment <environment> --target <host>
   --principal <authenticated-principal>`. Principal comes from login evidence.
5. Refresh foundation evidence for the returned normalized request fingerprint,
   run ID and target. Include contact visibility when replacing a contact. Use
   `prepare --context <context> --assessment <assessment> --evidence-root <root>
   --delivery <receipt>`. Missing/stale evidence or a creation-template receipt blocks.

## Proposal and execution

Preparation reads live mutable attributes and existing values, resolves references,
and snapshots the target before and after source validation. A changed baseline
requires explicit `revise --rebase`; request answers are retained. Revisions
invalidate the old proposal and approval. Identical desired values produce
`No changes needed` without preflight/upload.

The generated internal DAT has exactly one `METADATA` line and one `MERGE` row:
existing `trainingSupplierId`, existing `trainingSupplierNumber`, `RestAction=PATCH`,
and only changed business fields. Validate current loader columns and inspect the
converted ZIP for exact semantic equality. Reject additional roots, children, rows,
columns, POST/DELETE actions, and placeholder keys. Do not invoke the generic update
sample generator, which can fall back to POST when enrichment fails.

Show `artifacts/proposal.json` as a before/after proposal, including resolved contact,
clear intent, target, source hash and any probe notice. Use the existing immutable
Data Loader approval gate. After exact approval use `submit --approve-sha256 <hash>`.
No metadata or source refresh occurs after approval. The proposal expires after an
hour. Concurrency protection is a preapproval comparison, not an atomic server lock.

Use `resume --interval 15 --timeout 1800` to monitor, or `resume --once` for one
read-only probe. Submission is checkpointed before the call. Interrupted/uncertain
writes are never replayed; reconcile by known request/UCM ID or report the need
for manual reconciliation. Poll all core status/error endpoints. Cancelled,
failed, warning, zero-loaded, and readback-mismatched outcomes are not success.

After processing, read the same ID/number and check changed values, explicit nulls,
unchanged name/description/contact, status and returned Set fields. Missing fields
are not null. Preserve a successful loader result separately from verification
failure, and permit GET-only reconciliation. Keep recovery artifacts until verified.

## Clearing capability and live acceptance

Empty DAT cells are not a verified supplier clearing encoding. The capability
manifest rejects that candidate, including the fixed-target probe. Normal clearing
remains blocked. Verify replacement fields independently and do not claim Set-value
verification when Set is absent from the item response.

`supplier-clear-capability.json` is deliberately unverified until supplier-specific
tests pass. A different FSCR object documents empty DAT cells clearing a field;
that is candidate evidence only, not supplier support. Do not substitute `#NULL`,
literal `null`, or blank user input. Normal clearing remains blocked.

For an untested candidate, the explicit `prepare --probe-clear-encoding` option allows it only for
an explicitly configured test supplier and exact target. The shipped capability
contains no probe target and the rejected encoding remains blocked. It creates a clearly
marked probe proposal and still requires exact archive approval. No other target
can use the probe. The probe is not a production readiness override.

Live acceptance: capture the baseline, replace each supported field, clear each
optional field, verify omitted-field preservation, and restore the baseline through
approved PATCH loads. Record request IDs, approved archive hashes and readbacks.
Only then record verified encoding/fields/target and evidence references in the
capability manifest. If null mapping or key resolution fails, leave clearing blocked;
report the exact failed stage and never change BO registration or use direct PATCH
as a fallback. Do not report the feature complete without these live checks.
