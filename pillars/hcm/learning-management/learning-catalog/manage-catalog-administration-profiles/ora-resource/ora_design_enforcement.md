# CAP business design and revision isolation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAP-NATIVE-DESIGN | step | 780 | design_enforcement | passed->CAP-NATIVE-READY | CAP-NATIVE-OBSERVE | stop | Exact file bytes and complete baseline; current attributed native/attachment privilege assessment; separate immutable transfer and criterion previews; source and Run Book binding; preserve roots and other criteria |
| CAP-LQ-DESIGN | step | 730 | design_enforcement | passed->CAP-LQ-ARTIFACT | CAP-LQ-OBSERVE | stop | General queued lifecycle remains blocked without server protection. Only explicit user allowReadinessOverride true for this disposable target may override that one finding; record overridden resource and warning, preserve native policy, no-op, provider/default/usage restrictions and one status-only PATCH with verified RangeMode=UPDATE |
| CAP-LIFE-DESIGN | step | 630 | design_enforcement | passed->CAP-LIFE-READY | CAP-LIFE-OBSERVE | stop | Status-only activate/deactivate without owner evidence uses fresh native metadata and baseline, deactivation CAN_DEACTIVATE and no provider contradiction; Fusion enforces authorization; preflight is not atomic protection; confirm response plus independent status and preserved-settings readback. Explicit owner evidence selects legacy strict qualification. Unused native delete requires fresh CAN_DELETE, nondefault, no provider contradiction and zero native metrics, direct status-only item PATCH and correlated 204 plus independent deleted/hidden readback. Used delete and explicit legacy evidence retain qualified replacement/migration and atomic checks. Freeze private one-part update only |
| CAP-SEC-ASSESS | step | 540 | design_enforcement | passed->CAP-SEC-DONE | CAP-SEC-INPUT | stop | cap_security_plan distinguishes existing, qualified missing, unknown and overbroad access; inherited duties and required capabilities; complete attributed evidence only; broader/direct-duty roles refused; no writes |
| CAP-PDL-DESIGN | step | 450 | design_enforcement | passed->CAP-PDL-READY | CAP-PDL-OBSERVE | stop | cap_contributor_session.evaluate_batch validates every captured child-to-CAP mapping, current binding and per-parent privileges in one session; evaluate preserves single-CAP callers; deduplicate within each CAP, retain cross-CAP associations and report existing criteria; all-no-op stops; private transient source, no approval transfer or per-CAP fallback |
| CAP-PERSON-DESIGN | step | 410 | design_enforcement | passed->CAP-PERSON-READY | CAP-PERSON-OBSERVE | stop | One ORA_PERSON add or exact criterion removal, current operation-specific privilege assessment and project binding; no-op stops; freeze private exact payload and baseline; preserve other sources; replacements sequence separately approved actions, never atomic |
| CAP-BATCH-DESIGN | step | 370 | design_enforcement | passed->CAP-BATCH-READY | CAP-BATCH-OBSERVE | stop | Attributed update privilege assessment, no known denial, one sparse part and immutable target/key/date/baseline binding; no-op stops; not Data Loader readiness |
| CAP-P-DESIGN | step | 40 | design_enforcement | passed->CAP-P-DONE | CAP-P-DEFAULT | stop | Review normalized draft and revision diff |
| CAP-UPDATE-DESIGN | step | 320 | design_enforcement | passed->CAP-UPDATE-ARTIFACT | CAP-UPDATE-EVIDENCE | stop | Sparse supplied fields only; protect identity and seeded visibility; disclose last-writer-wins and pending processing; no lifecycle or child edits |

## Design Rules

| Rule ID | Condition | Enforcement | Required Lookup |
|---|---|---|---|
| CAP-REVISION | A proposal changes | cap_proposal.revise preserves prior object, stable unchanged row IDs, explicit before/after and previous digest; clears approval and write eligibility. Row removal is proposal removal, not Fusion deletion. |  |
| CAP-ACCESS | Any business proposal | Keep catalog-manager visibility, contributors, functional privileges, central override and learner access distinct. Proposal is not role assignment; selected missing-access provisioning delegates to Common under its own gates. Everyone is not contributor management access or learner enrollment. |  |
| CAP-DEFAULT | Delivered system default considered | Never delete it. Do not copy its special broad access behavior to empty custom CAPs. Activation/deactivation require the separately selected lifecycle evidence, exact approval and completion contract; no automatic default transition. |  |
| CAP-APPROVAL | User accepts a draft | Proposal agreement is not write approval. Loader create/update requires the current operation session adapter and exact same-process Core preview approval without duplication. Separately selected basic-attribute batch requires cap_batch_update preparation and immediate exact target/payload/preview-hash approval; approvals cannot transfer between routes. |  |
| CAP-PRIVACY | Contributor intake or raw REST data | Keep real rosters and raw person data ephemeral or in approved protected storage; no tracked/project persistence. Record sanitized references/hashes/counts only. |  |
| CAP-EXAMPLES | Example or attachment gap | Generalize visible rules; no hardcoded organizations, profile/person counts or required replay. Missing attachment is an evidence gap, not an invented contract or blanket draft blocker. |  |

## Intake and root-only creation policy

Organization-derived boundary requests select the declared CAP organization read
branch after project, target and read-authorization checks. Confirm candidate
selection before proposing rows; global country references are not operating scope.
Keep supplied business labels without mandatory matching. Offline scope stays local.
Omitted create visibility defaults to Everyone with disclosure; explicit
restrictions take precedence and omitted update visibility remains unchanged.
Visibility does not establish management permission. Contributors remain optional for root-only creation.
Show the visibility-specific contributor-free warning even when nominees are
retained for a later load; no universal management or creator-only access claim.
