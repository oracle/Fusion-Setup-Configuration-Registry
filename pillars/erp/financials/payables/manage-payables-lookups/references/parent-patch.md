# Update lookup type text through Core Apps Common Lookups

Use [Core Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and its Generic Lookups contract for approved parent text edits. Only an
existing Oracle-seeded Payables type in view 200 is eligible. This route
supports Meaning and Description at System, Extensible and User levels.
Type creation, deletion, other parent fields and explicit translation
operations are outside this route. Code changes use the FSM workflow.

1. Bind the project, environment, trusted Core origin, authenticated actor,
   and privileges. Read one exact parent through the
   [Generic REST finder](generic-lookups.md#exact-parent-resolution). Use the
   returned same-origin parent item link. Verify Payables ownership and seed
   provenance independently of view 200. Match the current ModuleId to the
   verified Payables taxonomy module and retain `moduleEvidence` with
   ModuleId, ModuleKey, ModuleType and its current target source.
2. Run `check_configuration_context.py` on an `update` / `type` preview
   with the exact `targetKey`, requested `body`, Core profile `origin`
   and verified `authenticatedUsername`. Supply `uiAccess` with
   `operationAllowed` and the fields editable by the selected account.
   For a Meaning change, supply the Fusion language and complete duplicate
   check results in view 200 for that language. This is the only check that
   requires a language input. Core handles PATCH language preferences.
   Use the same Core session context for reads, PATCH and verification.
   Meaning must be nonblank and at most 80 characters. Description is limited
   to 240 characters and can be cleared
   with JSON null. The checker removes already-satisfied changes and omits
   unrequested fields. If no changes remain, report that the requested values
   are already saved.
3. Delegate the validated `core_request` to Core Apps Common Lookups.
   Follow its exact request approval and no-automatic-retry rules. Present
   the target, actor, returned item, and exact changed fields and
   values. Keep request and before-values as protected working evidence.
   There is no separate Payables confirmation for the same PATCH.
4. Use the existing [Payables actor adapter](../../scripts/guarded_rest.py)
   around Core's standard REST client. In the dedicated Core execution
   process, call `run_client(client, gate, approved_lookup_patch=evidence)`
   after approval. Load the Core client with `load_core_client()`. The
   public Core CLI arguments carry the validated relative endpoint,
   `--method PATCH` and the exact approved JSON body. Supply the preflight
   token only in process. The evidence contains
   `preview`, `parentPages` and the exact `approvedRequest` returned as
   `core_request`. The adapter reruns Payables validation, checks that
   the proposed Core call matches the approved request and target origin,
   and verifies the same actor before Core sends the request.
5. Independently read the same parent after PATCH using the same Core context.
   Verify the requested values, exact identity and retained business values
   exposed by the read. If the result is uncertain, reconcile it before
   considering another write. Retain a sanitized result for the approved
   operation.

Parent PATCH does not build an FSM package or resolve export-only fields such
as ChangeSinceLastRefresh and ReferenceGroupName. For mixed requests, retain
both operations in the preview and report each outcome separately.
