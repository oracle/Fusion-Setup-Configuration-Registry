# Combined configuration submissions

Use one existing selected Run Book task whose partition contains a changed field
as the submission owner. Preserve its exact task name, task code, sequence and
skill binding; do not invent a combined task or modify Core. When both are
available, retain the already selected applicable task. A task with no changed
owned fields cannot serve as a substitute binding. This attribution represents
one coordinated load, not proof that a separate sibling Run Book task completed.

Reconcile both workbooks to the same environment, configuration identity and
fresh baseline. Run prepare_configuration_patch.py with --task combined (or
prepare_combined in memory). It partitions by the two trusted field catalogs, applies their availability policy,
rejects unknown/ambiguous ownership, invokes each existing validator, and merges
only changed values. taskResults preserves the per-task field results; Configure Evaluation and changed server-owned manager prerequisite evaluation type values are rejected; all remaining cataloged fields stay editable with their value validation. It is
not approval or proof of reference/design validation. Single-task callers keep
the existing strict prepare(task, ...) behavior.

Prepare one native loader record containing the discovered key, update operation
and merged changed fields. Do not pass two files for the same BO or include
unchanged baseline fields. Use Core's supported source preparation and interactive
session. On awaiting_task_rules, use only the captured records. Repartition those
records (excluding verified loader identity/operation columns); confirm their
field values equal the prepared sparse delta. Evaluate the submission owner's
input, reference and design rules on its partition. Its coordinated node must
then evaluate the sibling's input, reference, design and gate rules in order,
on the sibling partition and the same effective configuration. Follow each
source's failure conditions; the sibling coordination node is not re-entered.
Sibling gate readiness is evaluated as readiness for the same upcoming approval,
not a second approval. Evaluate the owner's final gate only after this succeeds.

Record sibling source paths, rule identities, outcomes and evidence in the
coordinated resource result using Core's existing issues/changes structures.
For evidence, use issues with severity info and a nonempty message identifying
the sibling rule, outcome and evidence; use error for failures. Changes require
path, before, after and reason and must describe actual proposed changes, not
fabricated changes for logging.
Return one result for every planned resource in order. Preserve explicit waivers
as overridden and failures as failures; missing evidence blocks the load.
The normal Core preview binds these results and the entire captured record to
one approval. No direct REST mutation, additional task code, second submission,
or relaxed unknown-field validation is introduced. Verify every requested field
with GET after the declared submission/status workflow; report partial outcomes.
