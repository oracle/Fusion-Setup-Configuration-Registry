# Parent workflow

The task entry point is `scripts/community_workflow.py`; the implementation is
shared in `../scripts/community_parent_*.py` relative to the task directory.
The task selects its own subtype, access contract, source fingerprint and
Run Book Task Hook code. Read the task's existing ora-resource rules first.

## Actions

- `plan --input REQUEST --output PROPOSAL`: offline intake only.
- `resolve --input REQUEST --output PROPOSAL --project-root PROJECT`: declared
  reads through existing core clients; requires current identity, privileges,
  Describe, lookups, loader registration and prerequisite evidence.
- `prepare --input PROPOSAL --row-id parent-1 --context TASK_CONTEXT
  --output NEW_DIRECTORY --project-root PROJECT`: revalidates state and sources,
  invokes the unchanged core serializer, preflight and Task Hook, then produces
  an immutable preview awaiting exact Data Loader approval. No upload occurs.
- `verify --input PROPOSAL --row-id parent-1 --parent-id ID --parent-number NUMBER
  --output RESULT --project-root PROJECT`: uses executor identity and separately
  checks business fields and active manager roles.
- `verify-current-state` with the same proposal/row/output/project arguments:
  exact-title readback with unverified load correlation; never replay a create
  merely because the executor omitted its key.

Persist runtime files under the selected project. Bind the active Run Book to
this exact task before preparing its preview. Use fresh output paths; artifacts
are not overwritten. `--owner-evidence` accepts current request-bound owner
facts; it does not grant execution authority.

Request example (replace with user-supplied values):

```json
{"operation":"update","selector":{"number":"EXACT_NUMBER"},"inputs":{"title":"Requested title","summary":"Requested description"}}
```

Only parent title, summary, visibility and featured dates are common fields.
Topics default contributions to disabled; enabling at create requires the
existing create resolver's bound `contributions` owner fact. Explicit Topic contribution updates use the current assessment described in
[Topic contribution assessment](../../references/topic-contribution-assessment.md).
When supplied, a bound `topic_contributions` fact must come from
`learning-catalog.manage-topics`, with a source, `supported: true`,
`field: allowMemberUploads`, `enabled_value: Y`, `disabled_value: N` and the
current binding/checked_at/expires_at envelope. Categories reject explicit
contribution settings and omit the field at create.

Included or required children block the parent handoff. Only explicitly deferred
or excluded optional children permit parent-only preparation. No deletion,
manager/member mutation, hierarchy assignment or contribution content workflow
is added here. Existing task-specific access assessment remains authoritative;
Manager-based parent update scope requires the community-management privilege,
exact signed-in worker identity, current active manager membership, request binding
and this task's exact community subtype. Explicit security denials take precedence.
The shared CommunitiesSecurityUtil.canManageCommunity source contract applies
to all three parent subtypes; child operations do not inherit this permission.

## Update transport assessment

The shared engine requires unique current template columns learningItemNumber,
RestAction and effectiveOf, a registered parent number and no conflicting
DateEffectivity. It emits sparse PATCH fields and separate RangeMode=UPDATE.
Missing owner evidence produces an assessed, explicitly unverified deployed
mapping; supplied invalid evidence blocks. Approval remains attached to the
exact archive. Runtime support for these types must be confirmed by approved
load and exact subtype/identity/field/manager readback; offline tests are not
live acceptance. Explicit null clears remain blocked without a serializer
contract. Fingerprints do not establish atomic concurrency.
