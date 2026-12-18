# Optional instructor VILT associations

VILT is optional during instructor creation and maintenance. Use the packaged
`scripts/instructor_vilt.py` for configured choices, existing associations,
child-load preparation and readback. Instructor root creation still uses its
existing Data Loader workflow. This module never creates/configures providers,
provider configuration accounts or external identities, and never writes REST.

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
[loader derivation source evidence](instructor-vilt-loader-source.md). It confirms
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
python pillars/hcm/learning-management/learning-resources/scripts/instructor_vilt.py inspect-override --input <generated-apex-export.json>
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
The describe's validateProviderUser action has an opaque payload/response.
Inspected product source resolves public numbers in the newer action and returns
provider-specific meeting-template lists or errors; deployment on this target is
not proven. Its AccountValidationHelper can authorize provider OAuth and record
validation-status logs. Do not invoke that POST as a read-only check. An explicit
validation workflow must disclose its target, payload and effects and obtain the
required authorization before execution. If templates or external validation are
required, retain the requirement until the exact target contract and choices are
verified. Report association and external-provider validation separately.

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
