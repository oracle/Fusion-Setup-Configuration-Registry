# CPQ Verification

## cpq-verification

Commerce readiness has two accepted sources, bound to the exact project,
workflow, target and selected Standard Process. `cpq_completed` means verified
commerce readiness; it does not mean that the complete ABO workflow finished.

For an imported workflow, only an explicit user request checks the exact saved
CPQ Data Loader request. Pending stops; failed or unknown loads block the
companion even if settings now look correct. After exact load success, reuse
fresh commerce, function and Standard Process evidence from that invocation's
ordered preflight; do not issue duplicate GETs. Normal enablement imports all
three settings; function-only recovery imports only the fixed Delta function,
but both require all final values. Never infer load success from readbacks.

For an already-configured workflow, construct version 1.0 `preexisting_settings`
proof through `scripts/cpq_settings_readiness.py` from fresh authoritative
preflight. Require Standard ABO No, Fusion ABO Yes, the exact selected process
with numeric processType 0, the fixed Delta function, all four prerequisites
true and exact successful commerce/function/process GET evidence. Preserve the
original explicit/default process choice. There is no CPQ business plan,
preparation proposal, workbook, loader or submission receipt. Never relabel a
submitted or uncertain import as an existing-settings workflow.

Both sources permit only a separate Adaptive preparation proposal. Repeat the
same authoritative readiness reads before Partial or initial Full preparation,
before submission and during expired-preview refresh. Compare semantic scope;
verification time and GET correlations do not change approval. Preserve the
26.10 frozen-ZIP checks, Core Task Hook validation and separate load approval.
No saved preflight JSON alone authorizes a new operation.

Initial Full Publish retains its separate catalog blocker and approvals. Its
success permits fresh Partial preparation, never ESS. Final Partial success
and enabled-entity evidence still gate separate ESS approval. A fresh ABO
request does not skip Partial or ESS because an old job succeeded.

Persist only the sanitized allowlisted proof through existing guarded workflow
checkpoints and run records. Task nodes remain in
[Reference Lookups](ora_reference_lookups.md#task-nodes).
