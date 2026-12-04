# Offline runtime contract

`scripts/fsm_task_adapter.py` exposes the co-shipped machine descriptor's
functional commands. It never authenticates, exports, uploads or imports.
Run Book/Data Loader own live execution and approval. The original workbook
processor and independent verifier remain the business authorities.

The candidate and intake CLIs exclusively create their final output files. An
output or symlink created during computation blocks publication without changing
that file or its target. A failed publication never emits a success summary;
choose a new destination and rerun the offline command after reviewing the conflict.

Untouched seeded-code imports are outside this skill's supported FSM scope.
The existing missing-export-row guard remains in force. Reading a seeded code
through REST establishes existence, not permission to synthesize a native import
row. Customer-modified, export-backed rows are a distinct case and still need
complete retained values, supported fields and ordinary UI permissions. See
`evidence.md` source SRC-FSM-SEEDED-SCOPE. There is no separate direct PATCH
stage. Lookup-type label edits and the Lookup Types worksheet are unsupported.
Reject nonempty normalized parent rows and malformed legacy type-row inputs;
never silently omit them. Parent CSV members remain header-only in every
generated candidate. Read-only lookup/type/set validation remains mandatory.

Resolve command names and required arguments from the descriptor. Every business
command requires explicit `--environment` and `--snapshot`. The snapshot must
be the complete fresh lookup/type/code/set evidence bound to the exact template
and baseline hashes. It is an external input, never shipped environment data.
`normalize` takes `--template`, `--baseline`, the unchanged customer `--request`,
and a `--design` containing the parsed workbook model. It retains literal rows
and parse errors while excluding parser bookkeeping from the portable design.
No local paths, timestamps or approval state enter the business blueprint.
An omitted `source_issues` list normalizes to an empty list, matching the
workbook parser. Nonempty parse issues remain blocking. This keeps workbook
normalization and reverse-update generation identical for the same input.

`build`, `validate` and `determinism` take the normalized blueprint and requirements
as well as exact sources. Each re-runs task preflight and exact normalization.
The package builder preserves selected translations and DFF fields, applies
the source-language group rules in [export-backed text updates](export-backed-text-updates.md),
rejects unresolved translated-text updates, and clears the declared transient context.
The independent verifier runs before candidate publication. A no-op writes no ZIP.

`reconcile` additionally requires `--template`, `--candidate`, `--export` and
`--validation-report` from the independent `validate` command. It verifies the
original receipt and source context at its recorded validation time and compares
every required field, retaining raw values and source-qualified export projection.
The protocol's explicit `passed` booleans preserve NOT_APPLICABLE reasons.
The controller must independently establish process success and fresh acquisition;
an offline report always leaves live import verification false. Unqualified new
translations remain a source-evidence gap, never an automatic success.

`rollback` prepares only reverse updates; it does not remove created codes or
execute changes. Supply `--before`, `--current`, `--forward-blueprint`, current
template/snapshot and new output destinations. Also provide `--forward-validation`,
`--forward-template`, `--forward-snapshot`, `--forward-requirements` and
`--forward-candidate`. These original source files are revalidated against their
receipt before selecting reverse values. Current target fields must still match
the forward request. A blank prior value requiring an unsupported clear blocks.
The handoff carries the original design hash and a narrow scope. Review and
approve a reverse update separately through the governing workflow.

`scripts/fsm_contract_runtime.py` supplies the tested scalar, schema, archive and
manifest primitives. Its lower-level package routines are not the task business
command route. The customer descriptor accepts the supported v1/v2 schema guards;
all files remain hash-bound in the final functional-area packaging inventory.
