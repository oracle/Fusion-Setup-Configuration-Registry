# Automatic runbook testing (opt-in only)

When a user asks to execute a Learning Resources runbook, ask once whether they
want automatic test population or user-populated execution, unless already stated.
This is a runbook execution choice, not a normal resource-intake or upload-path question.
Record the decision against the specific project, target and active runbook.

Automatic mode may generate clearly labeled synthetic supplier/classroom names and
descriptions using the purpose and a timezone-qualified timestamp. Do not invent
people, locations, IDs, Sets or mandatory DFF values. Ask separately whether to use
the first eligible existing references or user-selected references. Explicit
first-eligible authorization is a selection policy, not an upload approval.

## Worker discovery

Only after automatic testing and first-eligible worker selection are explicit, use
`scripts/runbook_test_worker.py` from the repository root with `--project-root`,
`--expected-environment`, `--expected-origin`, `--runbook`,
`--automatic-test-mode --selection first-eligible`.

The helper requires an active project binding and the instructor task in its plan.
It reuses the instructor shared GET client and fixed PublicPerson/primary-assignment
finder on `workersLov`, omitting SearchTerms for this bounded list operation only.
When the user explicitly chooses the unfiltered collection for discovery, pass
`--discovery-source collection`. This uses the same shared GET client and fixed
`workersLov` route without a finder on the discovery page only. It is not a fallback
after a denied or empty read. The current OAuth user's access still applies; a
browser response is not proof of that user's access. Every active candidate must
still pass the unchanged PublicPerson/primary-assignment finder with exact PersonId
and a complete existing-instructor check. A failed eligibility read blocks selection;
never remove its filters to force a match. Inactive or suspended candidates are skipped.
It reads at most 20 candidates in 120 seconds, in the server-returned order; this is
not a globally sorted roster or proof of global uniqueness. No wildcard is fabricated.
It skips SUSPENDED assignments and existing instructors, freshly resolves each
candidate by ID, and requires complete duplicate-check results. Denied, malformed,
incomplete or uncertain reads block selection; they never mean no existing instructor.
If no candidate qualifies within the bound, ask for a narrower test-worker search.
An empty unfiltered finder result establishes only that this invocation returned
no candidates, not that the tenant has no workers or that permissions are missing.
The list operation is unavailable in ordinary instructor intake, whose validator and
explicit-person selection remain unchanged. An unsupported finder response is a
contract blocker, not authorization to broaden permissions or use another endpoint.

Keep returned person data in private runtime storage outside project records and
source control. Retain only sanitized decisions, counts, fingerprints and outcomes
in the project. Display the selected person's name/number and eligibility before
artifact approval. Do not mislabel automatically selected identity as user-entered;
obtain explicit confirmation of that exact person before passing it into the normal
instructor proposal contract, which currently requires a user-supplied identity.

## Location and execution boundaries

Use the existing Location skill and classroom eligibility readback. With explicit
first-eligible authorization, retain the first qualifying returned identity and the
selection evidence; otherwise present choices normally. Never create a new location
or grant access to make automatic testing succeed.

All foundation, reference, duplicate, live-schema and Task Hook checks remain required.
Automatic mode does not imply auto-approval. Preserve the shared Data Loader exact-
artifact approval and submission workflow. Do not mark tasks complete from local
selection or submission; require supported result verification. Do not edit shared
providers, authentication, core or normal child-task rules for this mode.
