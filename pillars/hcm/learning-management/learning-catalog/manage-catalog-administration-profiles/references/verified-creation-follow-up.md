# Warning and verified-creation contributor follow-up

Keep this behavior local to the CAP pillar. No new Fusion route, shared renderer
change, automatic status call, or contributor approval is introduced.

## Before creating the profile

Always show the root-only creation warning before exact-load approval, even when
people have already been supplied for a later contributor stage. Use
`cap_visibility.contributor_free_warning` via the proposal response and creation
handoff. Render the entire warning prominently; a table cell saying "None" or
"No roles assigned" is not sufficient.

Explain that the intended team receives no contributor membership from this load.
Everyone means catalog-administrator viewing, subject to privileges, not permission
to manage content. Contributors-only viewing does not establish team access when
the load assigns no contributors. Functional duties and central overrides remain
separate. Do not claim nobody can manage the CAP, only the creator can manage it,
or unknown effective membership is zero. A user may proceed without contributors;
the warning adds no separate acknowledgement or mandatory roster requirement.

The proposal warning applies to new profiles with omitted/explicitly empty intake,
not updates or reuse. A root-only prepared load always carries the warning because
even supplied contributor information is handled in a separate operation.

## After the next authorized verification

Preserve the shared Data Loader initiation report unchanged. The submission
helper returns immediately; Learning orchestration then selects
[automatic monitoring](../../../learning-management-common/references/data-loader-monitoring.md) every
30 seconds in the active turn. Honor submit-only or stopped monitoring.
After terminal load success, or on a later requested completion continuation:

1. Obtain the full current `get_data_load_info` result through the existing shared
   monitoring route, including counts and all prescribed diagnostic reads. Preserve
   its user-facing status report unchanged. Reuse the accepted current-session creation receipt.
2. Read the CAP through the declared exact `cap_workflow` GET branch and compare
   its generated number and approved fields. Reuse current evidence in this run;
   historical matches or processing state alone are not creation verification.
3. Call the offline `cap_completion.response` or CLI with the inputs below. It must
   reject pending/failed/partial or unrelated loads, missing diagnostics, ambiguous
   readback, field/target mismatch, inactive or system-default profiles. It makes
   no network calls and performs no writes.
4. On `creation_verified`, render its message, completion table and verification link, then its `next_step` in
   the pillar completion response, with the processing/access limitation. Creating
   the root does not prove CAP processing or effective membership. If verification
   is incomplete, explain that blocker without announcing successful creation or
   firing the post-creation prompt.

Include a completion table with **Profile, CAP number, Status, Processing**.
Use each verified response's `name` and `learningCatalogProfileNumber`; the
number comes from the fresh exact readback, never a row ID, request ID, proposed
number or inferred sequence. Render one row per verified CAP, preserving the
name/number pairing. For a single CAP, still show its generated CAP number.
Only verified active roots may be labeled Active; keep processing pending or
unverified as reported. A missing number blocks successful creation verification
rather than producing a successful row with a blank number. Keep the contributor
follow-up in the same completion response.

### Verification page link

After the completion table and before the contributor follow-up, render
`verification_link` as a clickable **Verify in Fusion: Manage Catalog Administration
Profiles** link. For multiple verified CAPs on the same target, show the link once;
users can find each CAP using the displayed name or generated number.

`cap_completion` combines the selected shared configuration's `load_target.host`
(already matched to the approved target and fresh readback) with the fixed path
`/fscmUI/redwood/learning-setup/main/manage-catalog-administration-profiles`.
This page route was supplied by the user; never hardcode their example pod domain,
read an unrelated default environment, or append CAP IDs, credentials or tokens.
The link opens the main page under normal Fusion login and permissions, and does
not establish processing completion or contributor access.

If `verification_link` is null, keep the verified success and contributor follow-up;
instead tell the user to open Manage Catalog Administration Profiles in the upload
environment and locate the displayed CAP name/number. Do not guess a URL or perform
a network call to obtain one. Missing evidence needed for target verification still
blocks verified creation under the existing checks; optional link presentation
never relaxes those checks. No link is added to initiation or unverified responses.

Inputs, passed privately in memory/stdin:

- `approved`: `operation: create`, `environment: {name, host}`, the per-profile
  `inputs` and total root `rowCount`, taken from the retained approved preview.
  For a multi-root dataset, use each approved profile's inputs and the same total
  dataset row count, and verify each root separately.
- `receipt`: retained submitted root receipt, including RequestId and ContentId.
- `load_result`: unmodified shared monitoring result for that RequestId. Do not
  construct success flags, replace error arrays, or supply synthetic fixtures.
- `load_target`: `{name, host}` from that shared call's selected configuration;
  confirm it matches the approved target before the external call.
- `read_result`: fresh exact CAP result from the same target.
- `contributor_state`: the latest intake/decision below. Never infer it from a
  successful root load or an empty/unread membership response.

| Saved state | Follow-up |
| --- | --- |
| `missing` | Ask for names, Fusion person numbers, or a CSV with a single `personNumber` column, offering Later. |
| `supplied` | Reuse private contributor input; resolve it and prepare the separate proposal. Do not request it again. |
| `selection_required` | Present only necessary private candidate details and ask which previously discovered people are intended. |
| `deferred` | Acknowledge the explicit deferral; do not ask again until the user resumes it. |

Skip this create follow-up for a reused seeded default profile or when the
requested contributor setup has already been verified complete through its owning
workflow. Do not clear supplied contributor information when recording root success.
An empty proposal reference is not proof the user explicitly chose Later.

For missing intake, the response is:

> The CAP was created successfully. No contributors were assigned by the root
> creation load. Who should be added as contributors? Provide names or Fusion
> person numbers, attach a CSV of Fusion person numbers with a single personNumber
> column, or choose Later.

For CSV input, follow [CSV contributor intake](csv-contributor-intake.md).
This offers person-number CSV intake only; it does not imply email CSV resolution
or native contributor-file attachment support.

Persist only the follow-up state, counts, protected-input references, root identity,
verification references and next action in the existing project checkpoint/run
record, with normal artifact registration and token usage. Keep raw status and
person candidates private. Record a deferral or selection transition so resuming
does not restart generic intake. No new standalone project is needed.

For multiple verified CAPs, show the name/number for each and request only missing
per-profile nominations. Example reply: "Equipment (CAP number): [people or file];
Services (CAP number): Later." Keep actual person/file mappings private. For a
workbook, use [workbook contributor intake](contributor-workbook-intake.md), not
positional association between profiles and sheets. Reuse mappings already supplied;
do not ask again or apply one roster to every CAP without explicit intent.

Contributor creation still uses the existing two-stage/direct-person contracts,
fresh person resolution, exact artifact/payload approval, and independent readback.
This prompt never assigns a role, adds a person, or transfers root-load approval.

## After contributor addition verification

Reuse the same main-page link in the final contributor-addition response.
The loader member readback (`cap_contributor_verification.observe`) supplies
`verification_link` only when expected criteria and active membership are observed
and the baseline is preserved. Direct-person addition readback supplies the link
when its criterion is verified; retain its explicit membership-unverified wording.
Do not turn criterion verification into a claim of effective membership, completed
processing or functional access.

Render the link after the per-CAP contributor verification results and limitations,
once per target environment. Use the verified operation's request host, which has
passed existing configuration/binding checks, not an earlier CAP creation host.
If the link is null, use the navigation fallback above. Do not add a success link
to submission-only, incomplete, failed or removal results. No automatic readback,
additional approval, processing poll or external navigation is introduced.
