# URL publication and recovery

## Ordinary creation on any machine

Supported Web URL and AICC URL creates use current target registration, access,
content compatibility, exact identity checks, captured-input validation and the
normal Core approval. Default to the user's accepted Active/published intent.
No previous successful create, other project inventory, developer machine,
source checkout or receipt-bound publication control is required. Use the same
workflow for developers, testers, PMs and other users; there is no evaluation bypass.

`self_paced_url_lifecycle.require` checks publication intent and staged phase
integrity before preparation, captured-input acceptance and approval. It does
not require `foundations.url_lifecycle`. Historical proof helpers remain for
optional diagnostic comparisons and cannot disable an ordinary create.

Display the publication notice from `self_paced_workflow.business_summary` in
single and batch previews. An approved supported attempt may remain unpublished
or processing. Loader success alone is not publication: independently verify
Active/N/Y, exact usable content and applicable processing/search results.
Report Draft, Pending Processing, failures and unknown verification separately.
Retain receipts, do not automatically repeat creation or repair publication,
and pause dependent audience/Course actions until their prerequisites pass.

Historical failures on other items are diagnostic context. They do not prove
that a new create will fail or disable independent creates. Current denials,
unsupported/disabled target capabilities, invalid payloads and same-item
uncertain submissions remain blockers through their existing owners. Do not
invent an automatic repair route, hide a current failure or turn an earlier
activation error into a global creation restriction.

## Optional staged creation

Staging is an explicit choice, never an automatic substitute for ordinary
Active creation or an explicit final Draft request. Preserve accepted business
intent before using `draft_request`. The retained `qualified` and
`controlled_acceptance` mode labels remain readable for older requests;
neither mode requires historical publication proof for a new create.

1. Disclose final Active intent, initial Draft and the separate later activation
   preview. Resolve normal current target, profile, content, identity and input
   checks; Core owns exact approval of the Draft load.
2. Submit once, retain the receipt, monitor and independently verify Draft/Y/N
   with ready content. Report `AWAITING_ACTIVATION`; this is a completed Draft
   phase, not completed publication. Do not run dependent jobs as a repair.
3. Use the same-item activation handoff below, its fresh baseline and a new
   exact Core approval. Report success only after independent final verification.

A staged creation may share a batch with ordinary file rows. Preserve per-item
outcomes. Do not split a batch or omit rows to conceal a readiness failure.
An existing failed or uncertain activation must be reconciled before another
write to that item. Obtain its diagnostic evidence before preparing a correction;
never replay the accepted load. See [activation diagnostics](activation-diagnostics.md).

## Activation and recovery

`activation_request(create_bundle)` re-evaluates the same completed Draft
receipt and requires Draft/Y/N and ready exact content. It produces sparse
same-number/ID activation intent with provenance hashes. Prepare it through the
existing-item owner, refreshing current access, state, CAP, impact, mapping and
content. Attach the retained raw Draft bundle as `foundations.url_activation`;
the gate recomputes that phase and compares the current Draft baseline. The
origin hashes alone are not proof. The immediate pre-approval baseline guard covers activation as well
as metadata updates. Drift invalidates the preview before any approve command.

The activation is a **new Core preview and approval**; the earlier creation
approval does not cover it. Do not serialize URL/content rows, content status,
autoCommit or publication flags in that PATCH. The bounded completion finding
for a staged URL activation requires exact unchanged content, Active/N/Y,
zero usage, empty where-used/pending changes/messages and current registration.
Its exact index follow-up belongs to this activation's preview, after verified
publication; it is never used as a repair.

For several verified Draft trials, use the [homogeneous activation batch](batch-creation.md#same-item-activation-batches)
to retain one new preview and approval while verifying each original item independently.

`next_step(create_bundle, activation_bundle)` validates the same-item phase
chain. A reservation without a retained submission returns reconciliation
required, with no automatic retry. Accepted phases resume their original
receipt/checkpoint. A fully verified activation ends publication; audience,
search and Course acceptance still require their own declared checks.

For an **existing Pending Processing parent**, retain `AWAITING_PUBLICATION`
and use [receipt recovery](durable-completion.md#pending-publication-and-partial-results).
Neither the staged creation helper nor the ordinary Draft activation contract
repairs that starting state. Never recreate the item, replay its load, patch
derived flags or run media/indexing as an assumed repair.

Maintainer provenance is in the Learning `noship` source register. Project-specific
IDs, URLs, logs, qualification trials and decisions stay in the implementation
workspace. This shipped contract does not require Claw at customer runtime.
