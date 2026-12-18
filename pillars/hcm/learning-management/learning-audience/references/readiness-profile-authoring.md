# Learning Audience readiness evaluation

The earlier create-only profile is retired. The live loader executes the complete
conditional task rules; no custom profile or blanket readiness override is needed.

Keep schema readiness, operation support and live target validation separate.
An unsupported operation must have an explicit blocking rule and recovery action.
Never replace missing product evidence with an unconditional pass. Evaluate source
applicability from Core-captured records; do not reread an approved artifact.
Person and participant Analysis criteria skip the filtered-list dependency.
Filtered-list rows require unique active scope-correct resolution and independently
verified sourceId mapping. Status and seeded/tenancy writes remain unsupported.
All mutations use the live Core Data Loader session and its approval contract.


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
