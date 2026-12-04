# Payables Enterprise ID resolution

This policy is shared by Invoice Options, Payment Options, Distribution Sets
and Reporting Entities. The single
implementation is `../scripts/resolve_enterprise_context.py`. Task adapters use
its offline selection functions. Package the parent script and this reference
with all four tasks; do not copy the implementation into individual tasks.

## Preparation and user interaction

1. Obtain a fresh exact-task current-data export through the normal routed
   export workflow. Use the independently selected target environment/release
   and the existing task package checks. Match the requested business identity
   to the export. If it exists, prepare an explicitly intended update; if it
   does not, prepare a create. Do not silently turn a requested create into an
   overwrite. Ambiguous identity must be corrected before proceeding.
2. For an update, retain EnterpriseId from that exact exported row. Do not run
   create resolution, prompt for another ID, or change enterprise identity. If
   the row is missing, ambiguous or lacks context, refresh/correct the export.
3. For a create, inspect nonblank EnterpriseId values in the exported header
   rows. Repeated occurrences of one ID count as one distinct value. Use exactly
   one distinct value automatically. An explicit conflicting ID is a context
   mismatch to correct, not permission to override the selected baseline.
4. With **multiple distinct nonblank exported IDs**, ask **Provide the
   Enterprise ID for this Business Unit.** Do not call CRM to choose between
   those IDs. Apply the user's ID to that operation only.
5. With **no nonblank exported ID** (including empty/all-blank exports), first
   try the CRM lookup below using the selected **Business Unit name already in
   the request**. Do not ask for Enterprise Name or another BU name.
6. If CRM is unavailable (including ERP-only tenants), unauthorized, fails,
   returns no exact active BU, or is ambiguous/incomplete, ask **Provide the
   Enterprise ID for this Business Unit.** Keep the create pending until the
   user responds. A CRM failure is not proof that the BU/enterprise is invalid.
7. A directly supplied ID passes positive signed-64-bit integer validation and
   skips CRM. It is scoped to its operation; never seed another row/run's
   default. Resume task-specific BU, ledger, location, reference-set and other
   checks. Enterprise resolution never satisfies those receipts or grants an
   import. Retain normal Data Loader preview, approval and readback validation.

The CLI prints `NEEDS_INPUT` with an operation ID, reason code and an ID-only
prompt and exits 2 without writing a resolved design. `multiple_enterprise_ids`
means ask for the intended ID without CRM. `crm_unresolved` means missing-ID
CRM resolution could not complete; ask for ID directly. The executing agent
must display the prompt and wait for the response, then rerun against the same
fresh target baseline. Do not report this as a Fusion import rejection or stop
with a technical field error without asking the user. Resolve each pending row
independently; supplied IDs are not inherited by other rows.

## Shared preflight

Run only at the active task workflow's preparation step, after export and before
normalization. This command does not export or import. Relative paths below are
from the Payables parent; store actual outputs in the active project's artifacts.

```sh
python3 scripts/resolve_enterprise_context.py \
  --task manage-distribution-sets \
  --baseline <fresh-exact-task.zip> \
  --design <design.json> \
  --output <new-resolved-design.json>
```

Keep `operations` in the existing task design schema. For a requested response,
add an intake-only per-operation object alongside `operations`:

```json
{"enterpriseContext": {"DST-H": {"enterpriseId": "9001"}}}
```

Pass `--properties <existing-Core-auth-properties>` for missing-ID creates so
the shared preflight can try the selected BU through CRM before requesting
input. If credentials are unavailable, it returns the same ID-only fallback.
No Enterprise Name input is required or used as a lookup trigger.
The selected target must be supplied in `referenceContext` with `environment`
matching the export's ProcessEnv and `baseUrl` matching the Core client's HTTPS
origin. The task's normal environment/release/identity checks still apply. Do
not place auth information in the design. Use the emitted resolved design for
task-specific preflight and normalization; keep the original user request
unchanged. Output must be new.

## CRM contract and limits

The current published Sales/Fusion Service resource is:

`GET /crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits`

Query `q=Name='<selected BuName>'` (escape literals, then URL-encode), requesting
`BusinessUnitId,Name,EnterpriseId,Status`. Require exactly one exact active
(`Status=A`) BU across complete paginated results, with valid IDs. Never use
`BuAltKeyByName` to discover EnterpriseId: that finder already requires it.
Bound reads to 20 pages of 100 rows. Incomplete pagination takes the direct-ID
fallback. Use Core `data_loader_metadata.get_json` and its existing OAuth session;
no custom credentials, direct SQL, BICC or new authentication implementation.
No live request is made by task normalization or by the shared unit tests.

Endpoint access depends on tenant services and the executing identity's roles.
Do not add roles or infer CRM availability from a Financials subscription. No
unverified role requirement is hard-coded. The runtime handles failures through
the direct-ID fallback. Do not hard-code 1/202 or borrow another environment's ID.
The CRM receipt records the selected BU and baseline fingerprint. Enterprise
Name is not requested or verified.

- [Get all business units](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-subscriptionbusinessunits-get.html): Name is the BU name; EnterpriseId is the enterprise identifier.
- [Setup Assistant company-profile response](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-setupassistants-name-get.html): EnterpriseName exists, but CompanyProfiles.Id identifies a setup task, not the EnterpriseId required by Payables. No direct Enterprise Name lookup contract was established.
