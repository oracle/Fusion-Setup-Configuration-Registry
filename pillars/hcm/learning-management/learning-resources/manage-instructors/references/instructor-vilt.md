# Optional instructor VILT associations

Accepted chat journeys use the [local coordinator](instructor-vilt-journey.md)
around the standalone commands below. Workbook VILT inputs are retained separately
in the instructor intake packet, then resolved using these same configured-choice
and approval contracts. Set stays outside the workbook. Core remains unchanged.

VILT is optional during instructor creation and maintenance. Use the packaged
`scripts/instructor_vilt.py` for configured choices, existing associations,
child-load preparation and readback. Instructor root creation still uses its
existing Data Loader workflow. This module never creates/configures providers,
provider configuration accounts or external identities. Account-only association writes remain
Core Data Loader operations. The optional `validate-user` command separately
approves one provider-validation action through the shared Core REST client.

All entrypoints in this reference are relative to `manage-instructors`. They use
the instructor-local adapters; parent Learning Resources entrypoints are unchanged.
For an accepted template-aware journey, use `start-vilt-template-save-session`
for a new account plus template or `start-template-save-session` for an existing
account. The Data Loader qualification sections below apply to account-only and
explicit legacy loader workflows; they do not replace the batch route's current
REST metadata, foundation, approval and readback checks.

## Intake and discovery

Retain the selected environment, person and all previous answers. Ask whether to
add VILT unless explicitly answered. No means omit VILT on creation or preserve
existing associations on update. Yes follows these steps:

1. Run `providers --environment <env> --target <origin> --principal <verified-user>`.
   Show provider names and enabled states. Only enabled ORA_VILT providers may be
   selected, including when exactly one is available. Provider types come from
   learningProviders; do not hard-code a menu of product names.
2. Retain `{page, version, label}` for the explicit displayed P-label choice.
   Run `accounts --input <provider-selection.json>` with the same target flags.
   The module refreshes the provider and follows its returned providerAccounts
   child link. It requests account IDs/numbers/names, provider type and status
   only; integration usernames, credentials and provider URLs are not requested.
3. Show account names/numbers/status and require an explicit A-label selection.
   Keep the equivalent account selection proof. Accounts must belong to the
   selected enabled provider and have current status ORA_ACTIVE. Empty, denied,
   incomplete, duplicate or changed results block that selection. Display at most
   10 choices per chat page; offer the next page rather than choosing implicitly.
4. Resolve the instructor's provider user using the list-first guidance below.
   Never infer it from the provider configuration's integration username or from
   HCM email/name. Retain
   an explicit source-verified association status code (maximum 32 characters);
   the current describe advertises a LOV but does not identify its lookup type.
   Do not invent an Active code or use another resource's status LOV as proof.
   Unknown status semantics require provider-specific evidence before preparation.
5. For updates, resolve the existing instructor through its existing directory,
   then run `associations --input <instructor-target.json>`. Select an exact
   returned instructorProviderAccountId for updates; no create-on-miss. Adding a
   second account is explicit `add`. Updating can change the configured account,
   username and status; it cannot silently overwrite a duplicate association.

### Account selection and instructor user selection

When the user asks for Teams accounts, show the configured accounts returned by
`accounts` under the selected provider. Display account name, number and status;
do not replace this list with a username question. Retain an already selected
account and refresh its evidence as needed instead of repeating the selection
when its configuration is unchanged.

The configured provider account identifies the Learning integration connection.
`instructorProviderUserName` identifies the individual instructor at that provider.
Selecting the connection does not populate the instructor username.

For an individual-user list, first check the selected workflow's documented
provider-user lookup capability. If a supported read-only lookup is available,
use its declared adapter and verified permissions, show returned users with their
provider usernames, and retain an explicit selection bound to the current
environment, principal, provider and account. Refresh changed or expired results
before preparation. A selected user supplies the username; do not ask for it again.

The current `instructor_vilt.py` adapter lists configured providers, configured
accounts and existing instructor associations; it does not enumerate Teams users.
Do not invent a user-directory endpoint, present existing associations as a Teams
directory, or invoke `validateProviderUser` to obtain a list. When no supported
user lookup exists, explain this capability gap and the distinction above before
offering manual username entry. If the user requires list selection, retain the
request pending that lookup capability; do not repeatedly request free text or
silently drop VILT. An explicit choice to enter a username permits that input
route. Neither route authorizes a load or external-provider validation.

Choice proofs expire after one hour and bind environment, origin, principal and
provider. A refresh retains user intent but requires another displayed selection
when the chosen configuration has changed. No lookup result authorizes loading.

## Required BO registration

### Selected provider ID with parent context

The adapter also supports `selected_provider_parent_context`, without requiring
foreign-key sets. Resolve the provider and account through the bound, current
choice workflow; serialize that account's `providerAccountId`, username and
status. Serialize `instructorNumber` for parent URL routing, but omit the child's
native `instructorId` and the read-only provider number. Never copy the root
resource ID into the child instructor ID.

The inspected product view link maps root `instructorId1` to child `instructorId`;
the REST binding exposes the child under the numbered instructor. This is the
source basis for parent-context creation. Core's mandatory metadata is not a
blanket requirement to supply every field in every DAT operation. Qualification
still checks the correct root/child registration, parent and association-number
keys, source columns, writable provider ID/username/status, generated association
identity and POST/PATCH actions. Other unresolved required attributes block the
operation. Partial foreign-key declarations do not select this contract.

On 2026-11-07 read-only preflight on the recorded nonproduction target passed this contract. This is schema
qualification, not live acceptance. No load or environment refresh accompanied
that check. The saved import-only surrogate key identifies a new source row;
it does not resolve provider references and is not used to find existing rows.
Updates retain the returned association number. Public provider numbers remain
the user's selection labels; the native account ID is obtained from that exact
selection and cross-checked again before preparation.

This route adds/updates VILT for an existing instructor, including an instructor
just created and verified through the root workflow. The declared creation journey
uses separate approved root and child loads. It does not promise atomic creation
of both resources; that public API capability is a distinct future route.

The recovered Java implementation and its revision limits are recorded in
[loader derivation source evidence](../../references/instructor-vilt-loader-source.md). It confirms
that staged parent keys can bind foreign-key SQL and that read-only foreign-key
helpers are excluded automatically when their generated classification is correct.

The adapter recognizes selected-provider/parent-context inputs, direct public-number inputs and a loader-derived reference
shape. Its checks are not proof that
APEX configuration must change. The public-API contract accepts public
numbers and resolves IDs server-side; see
reviewed API design (internal locator omitted),
SDD (internal locator omitted),
and reviewed API test plan (internal locator omitted).
Confirm the deployed target/resource version before selecting that contract.
Read-only Describe on the recorded nonproduction target on 2026-11-07, including framework version 9, still marked the two number fields
read-only and the internal IDs input-required. Specifications and examples from
other hosts do not prove target deployment. Resolve this service/adapter contract
before prescribing registration edits; do not change APEX without authorization.

Run `check-loader` with the target flags before offering VILT execution. This
requires the registered learningInstructors BO to include learningVirtualClassrooms
as its child, with matching live writable attributes, generated child identity,
POST/PATCH actions and key metadata. The REST describe alone is insufficient.

Run `reference-keys` with the same target flags to read the complete native-ID
attribute records and follow their advertised `getUserKeyDetails` actions. Describe
documents this POST action as retrieval of user keys; it does not refresh mappings
or load business data. The adapter permits only the exact current root/child/attribute
path on the configured origin and sends an empty action body. It reports returned
sets without claiming SQL execution or execution authorization. Empty returned lists
are direct public user-key observations; do not equate them with proof that APEX
publication failed or that private runtime definitions were inspected.

An APEX export can be inspected offline, without authentication or external calls:

```text
python pillars/hcm/learning-management/learning-resources/manage-instructors/scripts/instructor_vilt.py inspect-override --input <generated-apex-export.json>
```

This checks the root/child identities and routing, the two foreign-key definitions,
their user-key sets and exact query bind names. It reports authoring structure only;
it does not execute SQL, prove target publication or authorize a load. The inspected
loader-derived shape requires instructorNumber and providerAccountNumber plus
providerType. The loader-derived branch includes that provider code from the
selected account/provider, while omitting native IDs from source rows. It requires
both native attributes to advertise `FOREIGN_KEY` mappings with exactly one
user-key set and the expected user-key names in current loader metadata. Provider
helpers must carry the source-backed payload classification (`FOREIGN_USER_KEY_EXCLUDE`
when read-only). An export cannot supply those runtime markers.
The direct branch still requires writable public numbers. Neither branch bypasses
the normal Core capture, current foundations or approval. Before enabling execution,
verify deployed loader query resolution and payload exclusion,
including access to the parent number during foreign-key binding. Blank flattened
attribute reference fields alone do not establish publication failure. An export
must not be used to bypass live target, foundation, capture or approval checks.

The registration must expose instructorNumber as the parent routing key,
the selected contract's provider reference, instructorProviderUserName and
instructorProviderAccountStatus as source inputs, and RestAction. In the direct
contract, the business input attributes must be REST-writable. In the derived
contract, instructorId references instructorNumber and providerAccountId references
providerAccountNumber plus providerType; the native IDs and username/status must
be REST-writable and no other required REST input may remain unresolved. In the
selected-provider contract, the provider reference is the resolved providerAccountId;
the child's instructorId comes from its parent context rather than a source column. The
providerType helper must also exist in the current child template. Updates route
by instructorProviderAccountNumber, either declared as a key or as the association
ID's user-key alternative. Preserve
existing instructor/DFF/material registration. Required REST fields must be
represented; read-only display fields must not become business input.

Configure the advertised child route beneath learningInstructors. POST targets
the selected instructor's learningVirtualClassrooms collection; PATCH targets its
selected instructorProviderAccountNumber. Register the child beneath its actual
parent, not as an unrelated top-level BO. Verify generated identities, public-
number routing and child-only loads in the target before claiming live acceptance.
Do not publish registration changes automatically or replace a missing loader
component with a direct REST writer.

Oracle documents the underlying identity and reference tables:
[WLF_PROVIDER_INSTR_ACCOUNTS](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/wlfproviderinstraccounts-31784.html),
[WLF_PROVIDER_ACCOUNTS](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/wlfprovideraccounts-17383.html), and
[WLF_INSTRUCTOR_RESOURCES](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/wlfinstructorresources-19139.html).
These references support registration review, not table writes or automatic
generation of unverified derivation SQL.

## Load and readback

### Distinct resource and instructor identities

The learningInstructors root's instructorId is the resource identity; it must not
be copied into the VILT child's instructorId. Read the advertised child fields
instructorResourceId, instructorPersonId and instructorNumber and require them
to match the selected root resource, person and number. Existing child rows must
agree on one internal instructorId. The adapter uses that key only to verify
existing response linkage, never as a load value. The keys can differ;
Verification of the selected existing instructor on the recorded nonproduction target demonstrated that they do.

An instructor with no existing VILT rows uses instructorNumber and the selected
providerAccountId under the selected-provider contract, or the selected
providerAccountNumber under the qualified direct/derived contract (with providerType
in the latter).
It requires no existing association or client-side internal-ID resolver. Missing
rows are never permission to reuse the root ID or infer an adjacent numeric ID.
The target must satisfy the selected-provider/parent-context contract, advertise
writable public-number inputs without unresolved internal-ID requirements, or
provide both exact loader reference mappings with compatible native inputs.
Data Loader must support the number routing.
Otherwise retain the request pending a verified service/deployment contract.

Oracle's [instructor resource table](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/wlfinstructorresources-19139.html)
defines distinct INSTRUCTOR_ID, RESOURCE_ID and PERSON_ID columns. Use the live
REST relationship evidence for the selected target, never direct table writes.

The private request contract is:

```json
{
  "operation": "add",
  "target": {"number": "<verified-instructor-number>", "id": "<verified-instructor-id>"},
  "providerSelection": {"page": {}, "version": "<returned-version>", "label": "P1"},
  "accountSelection": {"page": {}, "version": "<returned-version>", "label": "A1"},
  "instructorProviderUserName": "<user-supplied-provider-username>",
  "instructorProviderAccountStatus": "<explicit-source-verified-code>"
}
```

An update uses operation `update` and additionally requires `associationId` from
the selected instructor's current associations for selection only. The selected
row's instructorProviderAccountNumber is the actual load routing value; internal
instructor and association IDs are never serialized. The selected-provider contract
serializes the provider account ID obtained from its current bound choice. Omitted VILT means Keep; this
route supports no delete, clear, upsert or automatic retry.

After full current Security/Set/DFF/person foundations for that exact request,
run `start-load-session --input <request.json> --project <project>
--run-dir <new-private-run> --private-runtime-root <private-root>
--context <context.json> --assessment <assessment.json>
--evidence-root <evidence-root>` with the target flags above. The foundation
runId equals the private run directory name and its requestFingerprint equals
foundation_assessment.fingerprint of the normalized request. Reuse the packaged
resource_foundation_discovery providers; provider read success is not access proof.

The module writes a technical XLSX with an empty instructor root sheet and exactly
one VILT child row. It validates Core's captured logical rows against the selected
association, rejects any root/other-child writes and supplies actual domain-check
results to the existing Task Hook. Core retains source/schema and approval in
memory; DAT/ZIP generation, submission and Run Book/task binding remain Core-owned.
The session emits the ordinary Core events. Send `preview`, show its exact current
target and association changes, then send `approve` with that returned previewId
only after the user approves that exact load. EOF/cancel/expiry requires a new
preview and approval. No disk approval or separate submit command exists here.

For a new instructor, preflight VILT choices and loader support first, complete
the separately approved root creation/readback, then prepare this child load using
the real returned instructor identity. Keep root and child outcomes separate if
the second load fails; never recreate the successful instructor. Existing root
approval does not approve the later VILT artifact.

Use `creation-handoff --input <private-input.json>` with the target flags to bind
the retained request to fresh root readback. Its input has exactly `personId`,
`expectedSupplierId` (the resolved supplier ID or explicit null for omission), and
`intent`. Obtain the person/supplier from the accepted root request, never ask the
user for generated identifiers. `intent` contains providerSelection,
accountSelection, instructorProviderUserName and instructorProviderAccountStatus,
with no target or operation override. The command reads all bounded instructor
matches for that exact person and checks unique complete readback, supplier parity
and Active status. It validates the retained provider choices in the same target
and principal context, and returns a normalized add request using the actual root
identity. Missing/ambiguous readback or expired choices block the handoff; they
never authorize retrying creation. The returned request still needs fresh child
foundations, association checks, Core capture, preview and separate approval.

Monitor accepted child loads through Core status to terminal, then run `readback`
with the generated private `vilt-readback-contract.json` as input. It retains
target, expected values and the before-values for preservation checks; it conveys
no submission authority. Expected includes instructorNumber, the selected contract's provider reference,
instructorProviderUserName and instructorProviderAccountStatus, plus the child number
for updates. Exactly one child must match. Preserve existing root, DFF and other
associations; inspect any root/association drift rather than replaying a write.
On an uncertain initiation, reconcile its known request/content IDs; no retry.

Association readback does not validate an external provider user, authenticate
Microsoft/Zoom, choose provider meeting templates or prove scheduling readiness.
Report association and external-provider validation separately. A username may be
provider-valid while belonging to someone other than the selected HCM person.

## Optional verification of the entered provider username

After the instructor root exists and its readback succeeds, offer `validate-user`
when verification of the entered Teams/Zoom username is requested. The same
normalized VILT add/update request is accepted; a saved association is not needed
to verify the entered value. This is not a Teams directory search or mailbox check.
It does not save the association or create a meeting.

The payload and response contract is shared with Learning Events in
`learning-management-common/scripts/instructor_provider_user_validation_contract.py`.
Source provenance: Main-HCM-Learning `instructor-details-page.js`, revision
`46bce36d0d922a9b02266763afcadd27c0489e61`, lines 260â€“267; response handling in
`validateVirtualAccountChain.js`, revision
`e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`, lines 40â€“57. Indexed source does not
prove deployment; every run checks the current child action metadata, exact
instructor/person, authenticated principal, enabled provider and Active account.
The live action must advertise one object-valued `payload` parameter. A changed
or unsupported contract blocks execution without guessing another payload.

Use fresh full Security/Set/DFF/person foundations bound to the exact normalized
request fingerprint, target and operator. The context `runId` must equal the new
private `--run-dir` name. Store prerequisites outside that not-yet-existing run
directory; keep the directory under the explicit private runtime root outside
the repository. Invoke from the repository root:

```text
python pillars/hcm/learning-management/learning-resources/manage-instructors/scripts/instructor_vilt.py validate-user
  --input <retained-vilt-request.json> --environment <env> --target <origin>
  --principal <verified-login-user> --project <existing-project>
  --run-dir <new-private-validation-run> --private-runtime-root <private-root>
  --context <context.json> --assessment <assessment.json> --evidence-root <evidence>
```

Keep stdin/stdout live. The command emits `awaiting_approval`, a current
`previewId` and `markdown` containing the exact environment, endpoint, complete
payload and effects. Show it to the user. The action can perform provider OAuth
and write validation logs, so root/association load approval never authorizes it.
Only after approval of that preview send
`{"command":"approve","previewId":"<current-id>"}` to the same process.
`{"command":"cancel"}`, EOF or a 30-minute expiry prevents submission. References
and metadata are reread before dispatch; any change requires a new preview.

The Core REST client POST is issued once, with no mutation/auth retry. A sanitized
pre-dispatch attempt journal is retained in the private run directory. Errors,
timeouts and malformed or inconclusive responses never become success and must
be reconciled before a new attempt. Do not reuse the run directory or replay an
approval. Raw provider responses, templates, usernames and OAuth URLs are not
written to the journal or returned as validation diagnostics.

The reviewed UI contract requires an object-valued `result`, no non-null `errors`,
and list-valued template collections when present. HTTP success alone is not
enough. A successful result reports `providerUserValidated: true`, fingerprints
of the exact request/plan, target and validation time. Retain that result only
for its matching request; it is a point-in-time provider-acceptance observation,
not proof of HCM-person ownership, mailbox delivery or scheduling readiness.
Without this separately approved action, association readback continues to report
`providerUserValidated: false`. Offline tests establish adapter behavior; live
target acceptance of the validation action must be recorded separately.

## Optional meeting-template association

The canonical template-aware flow is now the [VILT/template batch flow](#native-template-save-route),
verified against the supplied FAAS4 browser HAR. After root readback, validate the
provider username through its separately approved action, retain the returned
catalog, then select the template before saving a new VILT account. Do not split
that new account and its template into independent loader/HTTP writes.

Retain the existing selection policy: auto-select only a sole returned DEFAULT;
otherwise display ten M-label candidates per page and require explicit selection.
Use `template-choices` for local paging. Choices remain bound to the validation
plan, target, principal and selected account/user, with the existing one-hour
freshness check. Never derive a template ID from a display name or replay provider
validation automatically. Empty, invalid or expired catalogs keep setup pending.

### Native template-save route

Use `instructor_vilt.py start-vilt-template-save-session` when the VILT account
has not yet been created. Input is `{vilt, templateSelection}` with normalized
VILT `operation=add`; optional `providerTemplateStatus` defaults to ORA_ACTIVE
and may not specify another status. The account status must also be Active.
One approved batch part creates the account with `providerTemplates.items`
containing exactly the selected meeting template. Reject any already matching
account rather than recreating it.

For an already saved account, use `start-template-save-session` with VILT
`operation=update` and its exact `associationId`. It creates one template through
a nested instructor/account **batch part**, preserving that existing account.
This branch is grounded in the indexed UI's constructVirtualAccountUpdateTemplatePayload;
the supplied HAR demonstrates combined account creation, not this existing-account
branch. Require current target metadata, duplicate checks and independent live
readback for both. Never delete or recreate an account to make the combined path fit.

Both commands require `--input`, selected environment/target/principal,
`--project`, `--run-dir`, `--private-runtime-root`, `--context`, `--assessment`
and `--evidence-root`. Bind fresh full foundations to the entire normalized
request and private run. Require the current ready Instructor rule graph and
principal, exact accessible person/instructor, enabled provider, Active integration
account and current REST account/template creation fields. Account-only workflows
retain the existing Core Data Loader route when templates are outside the scope.

The external operation is POST to the stable HCM service root
`/hcmRestApi/resources/11.13.18.05/`, with Content-Type and Accept
`application/vnd.oracle.adf.batch+json` through Core service-bound authentication.
Use one allowlisted create part. For a new account its path is
`/learningInstructors/<instructorNumber>/child/learningVirtualClassrooms` and its
payload contains selected `providerAccountId`, username, Active account status,
and `providerTemplates: {items: [{templateId, providerTemplateType: ORA_MEETING}]}`.
For an existing account its path appends
`/<instructorProviderAccountNumber>/child/providerTemplates` and the payload is
only `{templateId, providerTemplateType: ORA_MEETING}`. Omit generated template
IDs/numbers, names, and template status from the wire payload; verify server-defaulted
ORA_ACTIVE on readback. No supplier, root-status or DFF writes belong in this batch.

Present the exact environment, origin, service-root POST and complete batch body
in the live approval session. Approval expires after 30 minutes and is rechecked
against current references, selection, metadata, foundations and preservation
baseline. Only a later explicit approval for this preview can dispatch the batch.
Journal dispatch before the single POST; never retry automatically or reuse old
loader/direct-POST approval. Do not replay the HAR's cookies, authorization,
runtime `rv` identifier, UI routing URL or unrelated details/resourcesDFF parts.

Validate the batch response part ID, create operation, target, errors and generated
account/template identities. An HTTP 200 with an error/missing part is a failure.
Then independently read the saved account and selected template, confirm exact
ID/type/Active status, and preserve root/DFF, prior VILT accounts and all their
templates. Complete the combined journey only when both account and template
readbacks pass. Otherwise reconcile the uncertain operation without resubmission.
`native-template-readback --input <private-run/template-save-readback.json>` uses
the same target/project/private-root flags and dispatches only reconciliation reads.

Keep request/choice/readback data in private runtime; never persist approval data.
Project evidence contains sanitized counts, outcomes and source references only.
Failure diagnostics retain bounded, redacted Oracle validation messages/status.
The legacy `start-template-load-session` and direct child POST attempts have not
passed FAAS4 acceptance and must not be selected by this chat journey. Their
prior failed requests remain reconciled; do not replay or erase their journals.

HAR evidence (2026-11-17): entry 264 validated the provider user and returned sole
DEFAULT. Entry 267 sent an ADF batch whose createVirtualAccounts part nested
providerTemplates.items with ID/type only. Its HTTP 200 response returned a generated
VILT account and one generated Active template. The HAR also included unrelated
instructor and DFF parts; those are intentionally outside this flow. The public
service root is the supported API equivalent of the HAR's browser runtime URL;
this corrected adapter still requires its own approved live run and readback.

### Inspected template source contract

Inspected through authenticated CodeSearch on 2026-11-11. UI repository:
Main-HCM-Learning / learning-administration-ui, main; index updated
2026-11-11 03:07:21 UTC. The following are file revisions, not the index head:

- `instructor-details-page.html`, revision
  `e62fd0ba8f307a22ad3f1bdda95af9a3d0727851`, lines 174â€“178:
  meeting choices display `templateName` and select `templateId`.
- `instructor-details-page-chains/saveAddVirtualClassroomChain.js`, same revision,
  lines 38â€“47: special `DEFAULT` ID and explicit selection lookup. FSCR retains
  the sole-DEFAULT automatic selection rule; multiple templates require selection.
- `instructor-details-page.js`, revision
  `46bce36d0d922a9b02266763afcadd27c0489e61`, lines 355â€“379: native account create
  constructs `providerTemplates.items` using `templateId` and
  `providerTemplateType`; template names are omitted. The separate FSCR template
  child load uses these fields and an explicit source-backed Active status.

Backend source series: `FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, index updated
2026-11-10 12:51:58 GMT. File revision/resolved ADE label was not exposed:
`fusionapps/hcm/components/hcmLearn/common/restModel/hcmLearnRestModelTest/src/oracle/apps/hcm/learn/common/model/rest/learningVirtualClassrooms/PostLearningVirtualClassroomsTechTest.xml`,
lines 60â€“67 show a meeting template with status `ORA_ACTIVE`; lines 80â€“97 post to
the `providerTemplates` child without status and assert default `ORA_ACTIVE`.
These source contracts do not establish which revision FAAS4 deploys or prove a
live template load/readback. Current describe and loader checks remain required.

## Recorded target verification

Read-only inspection of the recorded nonproduction target on 2026-11-04 confirmed learningProviders with its
providerAccounts child and instructor learningVirtualClassrooms POST/PATCH
metadata. Microsoft Teams was enabled; Adobe Connect and Zoom were disabled.
This is observation history, never a replacement for current discovery.
An earlier inspection did not include learningVirtualClassrooms in the deployed
loader schema. A later read-only check on 2026-11-04 found the child present,
with instructorProviderAccountId classified as ORA_SURROGATE_KEY/LOCAL, but
instructorId and providerAccountId still missing key-reference classifications.
These missing legacy classifications alone do not establish a need for APEX
changes. The adapter now checks the public-number service contract first and
reports unsupported inputs before offering a load. Confirm the deployed API
version before prescribing registration work; never substitute direct REST writes.
Until target contract, loader routing and live readback acceptance pass, report
VILT as packaged support awaiting target acceptance. Personal lookup results
remain in private ignored runtime.
