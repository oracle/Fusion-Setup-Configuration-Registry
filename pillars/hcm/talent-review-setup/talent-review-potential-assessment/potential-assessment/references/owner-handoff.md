# Potential Assessment owner handoff

This is a Potential Assessment create policy. It does not change the generic
Questionnaires contract. Request 105230 failed with `You must enter the
OwnerPersonNumber attribute.` despite `PrivacyFlag=N`; metadata optionality
and a successful lookup are insufficient grounds to omit the owner.

1. Preserve an explicitly supplied owner only after the downstream exact target
   owner validation. Otherwise use the task's declared authenticated-user
   `userAccounts` lookup and require exactly one nonblank PersonNumber. Never use
   PersonId, username or an OAuth client identity as the person number.
2. Call `scripts/owner_handoff.py::bind_owner` with the create
   `approved_business_specification` and the validated PersonNumber. This places
   the actual value in `approved_business_specification.OwnerPersonNumber`.
   Keep lookup provenance separately. A boolean lookup-passed marker is not the
   owner business value. Explicit conflicting values block rather than overwrite.
3. When Questionnaires normalizes its existing canonical create records, apply
   the same task-local binder before render normalization. The exact mapping is
   `records[0].attributes.OwnerPersonNumber`. For each new direct Question,
   populate `records[0].sections[*].questions[*].attributes.OwnerPersonNumber`
   with the same validated value. Referenced Question Library objects are not
   modified. Do not drop the value for non-private creation or generic optional
   metadata. Missing live-registered owner columns still block; never invent one.
4. Let the unchanged Questionnaire procedure normalize `render_sections` from
   those records and invoke its serializer. Do not mutate a completed row plan,
   DAT, receipt or immutable handoff. A correction requires regeneration and new
   validation; a failed live load requires the owning workflow's new approval.
5. Before handing the returned immutable candidate to Core Data Loader, call
   `verify_candidate_owner` on its bytes and the same validated PersonNumber,
   supplying all approved new direct QuestionCode values. Require one root and
   matching populated owners on the root and those direct Questions. A missing,
   blank, mismatched or dropped value blocks the Data Loader handoff.

The helper is an offline, create-only transformation/check, not an identity
resolver, serializer, transport or import route. It copies input, returns no
owner value in diagnostic receipts, and performs no file or network I/O. Carry
worker identity in the active authorized execution context; do not write it
into tracked files or general project diagnostics. Continue using the declared
Questionnaire/Core handling for protected execution payloads. Existing updates
preserve ownership unless an explicit owner change satisfies their own contract.
