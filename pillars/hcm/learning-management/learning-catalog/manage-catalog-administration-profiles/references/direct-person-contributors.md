# Direct-person contributors (Python 3.11+)

Before approval or execution, follow the mandatory [security prerequisite report](security-prerequisites.md). Apply this route’s existing readiness and assessment policy; known denials block, and unverified grants remain explicit. This report adds no execution route or approval authority.

For a requested replacement/removal, `cap_contributor_changes.preview` can prepare
an ephemeral, non-executable desired-set diff from a complete criteria baseline.
It preserves non-individual sources, distinguishes criteriaId from person ID,
rejects duplicates/partial baselines, and never grants approval or claims revoked
access. `replacement_steps(..., order=...)` sequences separately approved actions
through cap_direct_person. This is not an atomic replacement or blanket approval.

This delivery supports ORA_PERSON addition and exact criterion removal on an active non-default CAP.
Native person-number/email file sources, email lookup and
reconciliation writes remain unavailable. Do not silently convert native file-source
requests into individuals. Explicit additive [CSV intake](csv-contributor-intake.md)
uses the separate existing-parent contributor loader route.
Names and person numbers are selectors, not extra contributor types.

Use scripts/cap_direct_person.py. It has no HTTP client: shared GET and the
unchanged fusion_rest_client.py own authentication, transport and token refresh.
Keep all sensitive requests, candidates, previews, payloads and submission IDs in
owner-only private storage outside the repository and project. Project attempt
records contain hashes/status only. CLI does not print rosters.

## Request and discovery

For authorized metadata qualification, `cap_direct_person.inspect_lookup_contract`
uses the same person-input/configuration/compiled-route checks, then only shared
GET workersLov/describe. It returns sanitized field/method facts, no person rows.
This read-only specialization does not enable email input or certify finder
semantics, eligibility or grants. Existing discovery behavior is unchanged.

Request JSON: mode exact, stable CAP number, environment, host, confirmed_host,
optional permitted read headers; person with kind person_id, person_number,
full_name or partial_name and value. Use the same target as project binding.
Example synthetic selector: person {kind: person_number, value: "000123"}.
No caller paths, sourceType, email or file fields are accepted.

For removal supply `operation: remove_person`, exact `criteria_id`, and person
`{kind: person_id, value: <sourceId from that criterion>}`. The default operation
remains add_person. Removal does not require the person still to appear in the
eligible-worker finder: the complete criteria baseline is its authority. Refuse
criterion/person mismatch, file sources, duplicate individual sources, partial
reads, default/inactive parents and missing advertised item DELETE.

Removal uses the same private prepare/submit/verify CLI with operation-specific
`remove_person` privilege assessment. It freezes one ADF batch delete part with
empty payload and the exact criteriaId path; no root update or physical CAP delete.
Person-selection assessment remains required for additions, not removals.
Immediate exact-payload approval, baseline refresh, expiry, source fingerprint,
target binding and durable no-replay marker apply equally to removal.

A deletion response needs an explicit successful numeric part status and matching
part identity. Missing/malformed response remains uncertain; never retry it.
Verification reports account-visible criterion absence and preservation of prior
other criteria/root fields. It does NOT certify effective membership loss, actual
access revocation or processing completion. Local source marks criteria inactive
and requests reconciliation; target live acceptance remains pending.

## Replacement sequencing

Specify the desired direct-person set and choose add-before-remove (temporary
overlap) or remove-before-add (temporary access gap) explicitly. Preview the exact
diff and preserved file/other sources. Empty means remove all individual criteria,
not remove every source or revoke all access. Equal sets are no-op.

Execute only the first prepared exact-approved action. Retain its receipt and
verify its criterion and applicable membership/processing result before proceeding.
If processing or membership is unresolved, stop with partial replacement; do not
continue merely because the request was accepted. Re-read/recompute the remaining
diff; unexpected changes require review. Each subsequent exact action has its own
approval. Never preapprove a stale sequence, delete attempt markers, compensate
automatically, or promise atomic replacement. No native file replacement is enabled.

Run inspect --request-file <private-request.json> --private-output
<private-directory/result.json> --execute-read after routed read authorization.
The candidate result is private; show only necessary candidate details to the
authorized requester. Partial-name discovery always requires selection, even for
one row. Exact full-name/number needs one complete equality match. Reissue with
the selected person_id, which is resolved afresh through CAP PublicPerson lookup.
Do not ask for another selection when the user already supplied a canonical ID.
Current UTC effective date and source CAP E/C/N primary ACTIVE/SUSPENDED finder
filters apply; eligibility is also enforced by Fusion at save, not by search alone.

## Preparation and approval

prepare --request-file <private-request.json> --private-output <new-private-dir>
--project-root <project> --privileges <assessment.json> --execute-read.

Assessment uses the existing shared-REST assessment shape: environment {name,host},
operation add_person, enforcement core.fusion-api.rest-api-client, status assessed
or verified, knownDenial false, grantsVerified boolean, attributed source, and
personSelectionAssessed true. Verified requires actual grant evidence. Never
fabricate assessment flags; successful GET does not prove write access. Explain
unverified grants, CAP management and acting-user person selection separately.

Preparation checks compiled route, current configured target/project Run Book,
unique parent/canonical key, child POST metadata and writable sourceType/sourceId,
current people resolution and complete criteria. Duplicate same-person source is
a no-op. File-source overlap is not automatically a duplicate or access revocation.
Additional required writable fields block; generated criteriaId is omitted.

Show exact target, profile, selected person, add-only effect, payload and preview
digest from the private preview. Obtain explicit approval immediately before:
submit --preview <private-preview.json> --project-root <project>
--approved-preview-sha256 <digest> --approve.
No root/loader/read approval transfers. Preview expires after 30 minutes;
implementation/binding changes invalidate it. Submission rechecks baseline and
criteria, then sends one ADF create part to contributorCriteria with only
sourceType ORA_PERSON and sourceId. No companion root update is sent.
This child-only route is source/metadata based; target live acceptance remains a
separate test. A target rejection is not permission to resend UI root fields.
No CAP-level retry; shared auth owns its documented single 401/403 refresh.

## Readback and recovery

verify --preview <private-preview.json> --project-root <project> --execute-read
allows expired approval because it is read-only. It confirms unique criterion,
returned ID when a receipt exists, baseline fields and prior criteria preservation.
It reports membershipVerified false and processingComplete false: criterion
persistence is NOT effective membership, completed processing or persona access.
Use the existing bounded processing observer separately; ORA_NEEDS_PROCESSING is
pending and null is unknown. The separate contributor loader verification route
can observe effective membership using its retained expected-person preview and
opaque row-key contract; this direct-add verifier does not itself do that check.

Before POST, an exclusive target/payload attempt marker prevents duplicate replay,
including a newly prepared identical action. Timeout, malformed result or receipt
failure means uncertain: inspect current state, do not repeat or clear the marker.
No automatic deletion or rollback in Fusion. Local rollback removes this branch
only; retain receipts and preserve working root flows.

For multiple people, prepare/approve/submit each individual separately; no atomic
multi-person guarantee. For a new CAP, complete and verify existing Data Loader
root creation first, then this branch. Report partial setup if the latter fails.

## Product evidence

CAP UI builds ORA_PERSON/sourceId child-create parts; criteria item identity is
criteriaId. Save-time source validation tests acting-user PublicPerson security.
The file HAR validates the child resource shape, not an individual live success.
Use current target metadata and isolated approved tests; no attachments or loader
child mappings are prerequisites for this direct-person branch.

After successful addition readback, show the returned `verification_link` using
[contributor completion presentation](verified-creation-follow-up.md#after-contributor-addition-verification).
Preserve the route's membership, processing and access limitations.

Native-file qualification may select `cap_native_file_workflow.resolve_people`
to project WorkEmailAddress for already selected canonical IDs, after current
metadata validation. It reuses this branch's PublicPerson finder and exact-ID
checks; it does not add an email selector. Its `inspect` specialization reuses
this branch's parent/criteria reads and observes embedded attachment metadata.
See [native-file qualification](native-file-contributors.md#selected-read-only-qualification).
