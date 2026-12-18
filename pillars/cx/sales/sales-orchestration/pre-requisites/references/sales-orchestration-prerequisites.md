# Sales Orchestration Prerequisite Readiness

## Purpose

Use this reference only for functional prerequisite readiness for Sales
Orchestration. Do not duplicate task-specific guidance owned by the Sales
Motions, Sales Plays and Content, or Data Capture Rules skills.

## Baseline Readiness

The Oracle playbook assumes that the main Oracle Sales features are already
configured. Beyond that baseline, confirm these functional prerequisites:

- Configure the Dispatcher Service to route users to the Sales Orchestration
  pages.
- Configure Oracle Knowledge Management content management so sales enablement
  content is available in the customer environment.
- Configure supported web-conferencing applications, such as Microsoft Teams
  and Zoom, when meetings and conference interactions must be captured and
  summarized for sellers.
- Configure Microsoft Exchange integration when email and calendar
  synchronization is required.

Without the Microsoft email integration, users must log email engagements
manually with **Log an Interaction**, and appointment and calendaring
functionality is unavailable.

## First-Time Environment Validation

Complete these checks before treating a target environment as ready for the
first Sales Orchestration rollout. They are validation requirements, not an
authorization to create, enable, or change any environment resource.

### Smoke-Test Result Contract

For a Sales Orchestration smoke test, run every prerequisite validation that is
readable with the current OAuth client and acting user. Report each check with
one of these statuses:

| Status | Meaning | Required response |
|---|---|---|
| `PASS` | The target environment returned live evidence matching the readiness condition. | Include the endpoint or UI area checked and the non-secret observed value. |
| `FAIL` | The target environment returned live evidence confirming that the check's readiness condition failed. | Include the failed condition and route remediation to the owning setup process. |
| `UNKNOWN` | The prerequisite cannot be proven from available REST/BOSS/Knowledge/Data Loader access or authorized administrator evidence. | Give the exact manual check, expected value, and owning administrator or setup area. |

Use read-only calls for signal definitions, `zpsApps`, Dispatcher rules, BOSS
reads, Knowledge/Content Intelligence reads, and Data Loader metadata where the
owning nested skill exposes them. Do not mutate setup during a smoke test.
Profile-option values, scheduled-process availability, Microsoft 365 UI fields,
Outlook client-secret presence, Security Console role membership, licensing,
feature opt-in, and Data Loader execution privileges must be marked `UNKNOWN`
unless a supported read or administrator evidence proves them.

### Standard Fusion REST Read Route

For signal definitions, `zpsApps`, and Dispatcher rules, use
`core.fusion-api.rest-api-client` and its `scripts/fusion_rest_client.py` entry
point. Before authentication, confirm that the configured HTTPS `restBaseUrl`
in `core/auth/fusionEnv.properties` matches the selected Fusion environment and
that the acting user has read access to the requested resource. Use the
`standard` service, its configured `scope`, and `--token-cache auto`. If that
profile cannot be used for the confirmed target and acting user, report the
check as `UNKNOWN` with its manual verification step. If the cached token's
acting user cannot be confirmed, use `--force-login` to sign in as the intended
user with the same profile.

Run the commands below from the repository root using the listed relative GET
paths and query parameters. The shared client checks the selected HTTPS origin
before login and validates every redirect against the same scheme, host, and
port. It binds the token and the single refresh after HTTP 401 or 403 to the
same OAuth profile. Leave explicit tokens, credential headers, alternate
properties files, and redirect overrides unset.

If a result needs more pages, repeat the same relative GET through the same
client and profile, preserving the original filters and varying only supported
pagination parameters. Ignore response-supplied URLs. Report `UNKNOWN` when
the available pages cannot establish the readiness condition. Keep only
sanitized observations and status information from responses and errors.

### Signals

Confirm that every signal definition owned by `ENGMT_INSIGHTS` has
`ActiveFlag` set to `true`.

When the active workflow authorizes a read, validate the full
`ENGMT_INSIGHTS` signal set with the target-environment `crmRestApi`
signal-definitions query. Verify every page through `hasMore: false`.

- `UNKNOWN` if access is denied, any page fails, or the results are incomplete.
  Include the read status or evidence gap and ask an authorized administrator to
  verify the full signal set and its `ActiveFlag` values.
- `FAIL` only after a complete, successful read confirms the signal set is empty,
  a required definition is missing, or a required signal has `ActiveFlag: false`.
- `PASS` after a complete, successful read confirms the required definitions are
  present and all have `ActiveFlag: true`.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /crmRestApi/resources/latest/signalDefinitions \
  --method GET --service standard --token-cache auto \
  --query "q=OwnerGroup='ENGMT_INSIGHTS'" \
  --query fields=SignalDefinitionId,ActiveFlag,SignalName --query onlyData=true
```

Report each inactive row by `SignalName` and `SignalDefinitionId` when those
fields are returned. All returned `ENGMT_INSIGHTS` signal definitions must be
enabled for Sales Orchestration readiness.

#### Signal Remediation Boundary

For a signal-check `FAIL`, hand off to an authorized environment administrator.
The administrator must use the target environment's OwnerGroup query above to
resolve signal IDs, review the returned signal set for the target release,
obtain explicit approval
immediately before the change, set the applicable signal definitions to
`ActiveFlag: true`, and rerun this validation. Do not reuse signal IDs from
another environment and do not activate only a subset of returned inactive
signals. This skill documents
the remediation sequence and a supplied request shape, but does not execute
the mutation.

#### Approved Activation Request Shape

After an authorized administrator has resolved the **target environment's**
signal-definition ID and obtained explicit approval immediately before the
change, the activation request is:

```http
PATCH https://{{HostName}}/crmRestApi/resources/latest/signalDefinitions/{{SignalDefinitionId}}
Content-Type: application/json

{
  "ActiveFlag": true
}
```

`{{SignalDefinitionId}}` must come from the preceding OwnerGroup query in the
same environment. Do not copy an ID between environments. The screenshot source
shows `{ "ActiveFlag": false }`, which is a deactivation example; use `true`
only to activate an inactive target signal. Rerun the OwnerGroup query after
the PATCH and confirm every returned `ENGMT_INSIGHTS` row has
`ActiveFlag: true`. Do not retry a failed PATCH without checking the response
and obtaining fresh approval when needed.

### Microsoft Outlook and Email Integration

Validate these layers without exposing or persisting application IDs, keys, or
client-secret values:

| Layer | Readiness condition |
|---|---|
| Email Integration service record | An active record has `EmailIntegrationActiveFlag: true` and `IsActive: "Y"`. |
| Outlook Integration service record | An active record has a non-null `MsDomainName` and `IsActive: "Y"`. |
| Microsoft 365 setup UI | The Email Integration application ID, application key, integration address, and keyword are populated; the Outlook add-in registration has an application ID, client-secret value, and primary Microsoft domain. Validate presence only. |
| Profile options | `ORA_ZCA_DS_EMAIL_OPTIONS` is `MS Exchange Office365 UI`; `ORA_ZCA_ENABLE_EMAILAI_OUTLOOK` is `Yes`. |
| Scheduled processing | **Microsoft Exchange Email Sync Job** appears in Scheduled Processes. |

The Email and Outlook service values can occur in separate `zpsApps` response
items. Do not require all conditions to occur in one item. A live service-read,
when selected by the active workflow, uses the target environment's
`crmRestApi/resources/latest/zpsApps` collection:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /crmRestApi/resources/latest/zpsApps \
  --method GET --service standard --token-cache auto
```

If any condition fails,
record the failed check and route the remediation to the owning Microsoft 365
or Outlook integration setup process; do not change the integration from this
skill. If any Microsoft 365 UI-only value cannot be verified by a supported
read, mark it `UNKNOWN` and present the UI checklist below.

#### Microsoft 365 and Outlook UI Checklist

Validate presence only; never include an application key or client secret in
an artifact or response.

1. In **Setup and Maintenance**, open **Manage Microsoft 365**, then the
   **Email Integration** tab. Confirm values for **Application ID**,
   **Application Key**, **Email Integration Address**, and **Email Integration
   Keyword**.
2. In **App Composer**, open **Productivity Applications Configuration**, then
   **Oracle Sales for Outlook**. Select **Accept** when that option is enabled;
   on **Add-In Registration**, confirm **Application (client) ID**, **Client
   Secret value**, and **Primary Microsoft Domain** are present.
3. In **Setup and Maintenance**, open **Manage Administrator Profile Values**
   and validate `ORA_ZCA_DS_EMAIL_OPTIONS = MS Exchange Office365 UI` and
   `ORA_ZCA_ENABLE_EMAILAI_OUTLOOK = Yes`.
4. In **Tools > Scheduled Processes**, confirm **Microsoft Exchange Email Sync
   Job** appears.

The Email Integration and Outlook Integration Azure applications must exist
before performing this checklist.

### Dispatcher Routing

Validate that the target environment has a Dispatcher rule whose name or
content contains `opportunities-insights`. When the active workflow authorizes
a read, inspect the target environment's
`crmRestApi/cxfRestApi/latest/dispatcherrules` collection:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /crmRestApi/cxfRestApi/latest/dispatcherrules \
  --method GET --service standard --token-cache auto
```

If no such rule is
found, treat Dispatcher routing as incomplete and route configuration to the
documented Dispatcher setup process; do not create or change a rule from this
skill. If the Dispatcher collection cannot be read, mark the check `UNKNOWN`
and ask the user or administrator to confirm a rule whose name or content
contains `opportunities-insights`.

## Access Boundary

The public playbook states that salespeople do not need new permissions merely
to start using Sales Orchestration because their existing access covers the
relevant seller capabilities. Administrator and product-expert access for
task-specific setup is owned by the corresponding nested task skill; do not
restate those roles, privileges, permission groups, or data-security policies
here.

## Task-Specific Routing

Route the request without adding task-specific setup details:

| Request subject | Owning skill |
|---|---|
| Sales Motion setup, security, or access | `cx.sales.sales-orchestration.sales-motions` |
| Sales Play, content, Knowledge access, or Content Intelligence | `cx.sales.sales-orchestration.sales-plays-and-content` |
| Data Capture Rule setup, attributes, security, or access | `cx.sales.sales-orchestration.data-capture-rules` |

For a question spanning more than one task, route to
`cx.sales.sales-orchestration` for cross-task synthesis.

## Source and Scope Boundary

- Oracle Fusion Cloud Sales, *Prerequisite Setup for Sales Orchestration*:
  https://docs.oracle.com/en/cloud/saas/sales/gsaso/prerequisite-setup-for-sales-orchestration.html
- Source accessed: 2026-08-10.
- The Oracle page is published under the `latest` documentation path. Recheck
  the page when answering release-sensitive questions.
- Environment setup and validation guidance supplied 2026-08-25 covers
  first-time signals, validation URL templates, Outlook/email UI and service
  checks, and Dispatcher validation.
- Screenshot source supplied 2026-08-25: `PATCH` target-record shape for
  `/crmRestApi/resources/latest/signalDefinitions/{{SignalDefinitionId}}` and
  the `ActiveFlag` body field. The supplied `false` body is documented above as
  a deactivation example; the activation example uses `true`.
- Signal-activation guidance supplied 2026-08-25 is normalized above as a
  manual, approval-gated remediation sequence.
- This local reference is self-contained for the supported prerequisite
  explanation, validation, and remediation guidance.
- This reference summarizes readiness; it does not authorize browser changes,
  setup mutations, ESS jobs, or external API calls.
