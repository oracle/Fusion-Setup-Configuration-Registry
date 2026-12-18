# Manage Financial Plan Types: Maintenance 26.10 Handoff

The installed core.data-loader and core.data-loader.task-hook workflows own
configuration execution for PJO_MANAGE_FINANCIAL_PLAN_TYPES. This maintenance branch uses the documented
Task Hook preview/approval/archive-verification lifecycle. It has no source-branch
load_session.py provider. The source adapter and its provider-specific tests are
retained only under noship/source-reference; they are not executable routes.

1. Reuse the active project and exact target, task context and positive sequence.
   Acquire the qualified request, same-task template, unfiltered baseline and
   applicable reference evidence through the declared owners. Preserve receipt
   hashes, freshness, complete observed scope and all source-specific blockers.
2. Prepare with this task's existing offline helpers. Validate the final unchanged
   ZIP and retained intent/reference context with scripts/validate_import.py in
   archive mode, using its documented arguments. Offline captured-session helper
   inputs are legacy data contracts, not events emitted by this maintenance core.
   Never infer native acceptance from a successful local check.
3. Hand the immutable candidate, exact task/target, validated request, evidence,
   hash and findings to core.data-loader. Let that workflow run its source,
   mapping, privilege and Run Book preflight, then select its Task Hook data-load
   route. Evaluate the compiled task nodes in graph order against the final
   immutable archive and qualified evidence supplied by the owner. Return ordered
   ruleResults; no data rewrite, nested load or direct framework function call.
4. Use core.data-loader.task-hook's documented build-data-load-preview
   --input-stdin command only at the owning workflow's preview step. Bind
   taskContextPath, taskName, sequence, finalData.archiveSha256 and the evaluated
   findings. Recheck qualified evidence and expiry before preview/approval. The
   command resolves the actual active project Run Book binding; never construct it.
5. After exact-preview approval, the owner uses approve-data-load-preview and
   verify-approved-data-load-archive --archive on the same immutable ZIP. Persist
   and pass the returned taskValidationEnvelope unchanged through the documented
   Data Loader --task-validation-envelope input. Never fabricate an approval or
   envelope, substitute Task Validator calls, bypass missing prerequisites or
   invoke an upload/initiation helper directly. Changed bytes, target, task,
   binding or expired evidence require fresh validation, preview and approval.
6. Report only actual returned initiation/status results. Reconcile uncertain
   submissions through their owning read/status workflow; do not replay. Native
   warning/log review, independent exact-field readback, preserved-state checks,
   deployment limitations and project evidence remain as declared by this task.
   No live-success claim follows from preparation or an approval envelope alone.

The source business rules, supported settings and evidence limitations remain in
force. Only their technical handoff is mapped to the installed maintenance
provider. No authentication, loader, transport or generic framework is copied
into this pillar. Read core/data-loader/SKILL.md and
core/data-loader/task-hook/SKILL.md at their selected workflow steps.

Keep all skill development changes inside this task folder. Do not change
`core/` or `shared/` to enable a task operation, import their internal Python
modules, or call their functions directly. Use only the framework's defined
workflows or Codex directives. Invoke documented CLI entry points only where
that selected owning workflow declares them. If no supported workflow contract
exists, retain a concrete blocker rather than inventing an adapter or wrapper.
