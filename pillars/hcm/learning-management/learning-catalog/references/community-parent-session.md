# Parent creation and identity continuation

For one new Official Community, Topic or Category with subsequent membership
or child work, use `scripts/community_parent_session_runner.py`. This maintained
host uses the unchanged public Core session and the existing parent resolver and
rule evaluator. A passing `community_update_session.evaluate` result alone does
not qualify identity continuation. Parent-only creation and updates retain their
existing routes; multi-parent and combined parent/child loads are outside this
single-parent host.

Resolve the active project, task, Run Book and environment before this route.
The host checks the configured provider properties and run configuration against
that binding. Its declared external reads are the existing parent resolver and
authorized exact-title/subtype candidate lookup, Core Data Loader status with
complete diagnostics, `dataSetObjects` through the Core paginating client, and
parent/manager business readback. Authentication stays with Core's selected
cache. No direct write, alternate loader, browser or ESS route is introduced.

```text
python3 -B pillars/hcm/learning-management/learning-catalog/scripts/community_parent_session_runner.py \
  --project project/PROJECT --task manage-official-communities \
  --task-context project/PROJECT/artifacts/shared/runbook/current/task-context.json \
  --sequence 1 --properties core/auth/fusionEnv.properties \
  --run-config project/PROJECT/artifacts/shared/runbook/current/load-run.properties \
  --output project/PROJECT/state/community-parent/attempts/ATTEMPT.json
```

Use the exact selected task and its actual sequence for Topics and Categories.
Send `{"command":"start","request":...}` with the normal reviewed parent
intent. `--dry-run` resolves the intent, registration and complete live baseline
without staging or starting Core; it is still an authorized read-only workflow
step, not an offline command or evidence of load acceptance.

Before Core starts, the host qualifies registration and captures the complete
candidate baseline. After Core captures the private input, the adapter checks
every field through the existing rule evaluator and binds the baseline, creator,
target, intended business fields and captured input in memory. Drift during
capture stops preparation. A denied, incomplete or malformed baseline is a
blocker, never an empty baseline.

Display Core's preview Markdown verbatim, the count of existing exact-title
matches and the host's continuation disclosure.
Only a later contextual approval permits
`{"command":"approve","user_authorized":true}` in that same process.
`{"command":"cancel"}` cancels the preview. Immediately before dispatch,
recheck the target, Run Book, registration, creator, source and candidates. A
changed baseline invalidates the preview. Core alone serializes and submits.

The actual successful Core initiation event supplies the receipt. The host
announces it immediately and monitors every 30 seconds, bounded to 30 minutes.
It requires successful counts, complete zero-error diagnostics and the exact
receipt/Run Book/dataset/logical-row result. Registered display names are
accepted only through the frozen matching root/component registration.
`LogicalLineId` and `DataSetId` are never parent identifiers. A nonempty executor
key with unqualified business meaning remains blocked on its identity owner.

For the documented missing-key case, compare complete current candidates with
the baseline captured before approval. Require exactly one new identity and
verify its ID/number, subtype, status, intended fields and creator-manager.
No candidate yet remains pending within the bounded readback budget; multiple
candidates or business-state differences stop continuation. This result is
`current_state_verified_for_continuation`, with `load_correlation=unverified` and
`write_eligible=false`: it verifies a usable current target, not which request
created it. A concurrent creator cannot be excluded by this discovery method.

Pass that exact identity to the next declared operation's fresh preparation.
For mixed membership, use its number with `community_mixed_membership.prepare`,
verify the returned parent ID against the identity, retain current role/settings
checks and present the new membership preview. Parent approval never authorizes
the membership load or its processing follow-up.

## Persistence and recovery

Project checkpoints contain only target/task bindings, receipt, redacted status,
business verification and a reference/hash for the private readback context.
Keep candidate identities and intended fields in a mode-0600 private recovery
file outside the repository, using the existing private-manifest and atomic
checkpoint helpers. Never retain Core input events, generated DAT/ZIP, preview
IDs or load approvals. The temporary DAT is deleted when Core captures it.
The pre-create context is persisted before dispatch; uncertain submissions keep
that context but cannot resume without an actual accepted receipt.

`--resume` uses the same checkpoint and current target checks, reads only the
accepted load and redoes business verification. It cannot start Core, approve,
create or manufacture a baseline. Missing private context, receipt mismatch or
changed environment is a blocker. Stop monitoring with the attached process;
this does not cancel Fusion. Timeouts retain the receipt, last status, elapsed
wait and resume path. Never replay a successful or uncertain create.

An older accepted load without a pre-create baseline cannot be migrated by
inventing one. Recover authoritative executor evidence, or obtain explicit user
selection of an existing Community for a separate existing-target operation.
Keep the old creation attribution unresolved; the next operation still requires
its own checks and exact preview approval.

Local tests cover all three types through the maintained host, current captured
rules, approval, missing-key receipt, business readback and read-only recovery.
Live acceptance must be recorded separately for the selected environment. This
route does not fix the backend's generated-key persistence or claim that it does.
