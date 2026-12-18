# Payables Generic Lookups

## Read contract

Use Generic Lookups REST when a task must access a lookup through a generic
lookup view. The collection GET's `LookupTypeFinder` and `PrimaryKey` finders both accept `LookupType`
and `ViewApplicationId`. Catalog prose about `ApplicationCode` is not authority
for an `ApplicationCode` finder or finder variable on this GET operation.

## Selected Payables endpoints

- **List lookup types**

  `GET /fscmRestApi/resources/11.13.18.05/genericLookups`

- **Get a lookup type**

  `GET /fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}`

- **List codes under a lookup type**

  `GET /fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes`

- **Get a lookup code**

  `GET /fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes/{LookupCode}`

Use the returned `genericLookups_Id` or exact returned item link; the parent
identity is opaque. Do not construct it from a lookup type, application ID,
display name, or guessed composite encoding.

Apply the same opaque-identity rule to child items. The child GET contract
allows the `{LookupCode}` path value to be a hash. Match the business
`LookupCode` in the child collection, then follow its exact returned item link.
Never interpolate the business `LookupCode` into an item URL merely because
the path placeholder has that name, and never generate either parent or child
hash values.

Use guarded REST for reads in view 200.
[Core Apps Common Lookups PATCH](parent-patch.md) handles changes to an existing
lookup type's Meaning or Description. The [FSM import workflow](fsm-code-create.md)
handles eligible lookup-code additions and updates.

## Exact parent resolution

When the reference rules select REST parent resolution, use `LookupTypeFinder`
for the scoped collection query, or `PrimaryKey` with the
same two variables for an exact parent query. Replace the placeholders below
with the reviewed lookup type and view application ID 200.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_rest.py --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  /fscmRestApi/resources/11.13.18.05/genericLookups/describe

python3 pillars/erp/financials/payables/scripts/guarded_rest.py --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  /fscmRestApi/resources/11.13.18.05/genericLookups \
  --query 'finder=LookupTypeFinder;LookupType=<exact type>,ViewApplicationId=200'

python3 pillars/erp/financials/payables/scripts/guarded_rest.py --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  /fscmRestApi/resources/11.13.18.05/genericLookups \
  --query 'finder=PrimaryKey;LookupType=<exact type>,ViewApplicationId=200'

python3 pillars/erp/financials/payables/scripts/guarded_rest.py --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  '/fscmRestApi/resources/11.13.18.05/genericLookups/<genericLookups_Id>'

python3 pillars/erp/financials/payables/scripts/guarded_rest.py --task-code AP_MANAGE_PAYABLES_LOOKUPS \
  '/fscmRestApi/resources/11.13.18.05/genericLookups/<genericLookups_Id>/child/lookupCodes'
```

Check the returned `LookupType` and `ViewApplicationId` against the requested
pair exactly, and inspect every result page before deciding absence or
uniqueness. Continue to an existing parent only with one exact match. Zero
matches means no resolved parent, not permission to create one or try another
view; multiple matches block as ambiguous. A `401` or `403` is an authentication
or privilege failure, not absence: stop and report it.

Retain owning ApplicationId separately from ViewApplicationId. Verify the
exact parent's Payables ownership and seed provenance before task operations.
Preserve links and paging information and follow the authenticated-account
contract for any subsequent requests. An empty child response can reflect
visibility limits and cannot establish code absence.

## Show a code in the UI when REST does not show it

Use this fallback for a read-only request to show an existing Payables lookup
code. First verify the exact Oracle-seeded Payables parent in view 200 and the
selected target and account. If a complete child GET omits the exact code, or
REST denies access to the child for that authenticated account, use its
existing signed-in Fusion UI session on the same target. If authentication,
the parent, or the account cannot be verified, stop and report the missing
prerequisite.

1. Open **Setup and Maintenance → Financials → Payables → Manage Payables Lookups**.
   Search for the exact lookup type. In its code table, match the exact code
   and requested Reference Data Set. If the set was omitted and several rows
   match, ask which set the user means before reporting values.
2. Report the visible values of the verified row and identify Manage Payables
   Lookups UI as the source. If the UI cannot expose a requested field, say
   it was unavailable in the UI. If the row is hidden or UI access is denied,
   say it could not be verified with the selected account.
3. Use search and read controls only. An FSM export is not required for this
   inquiry. Creator inquiries still follow [the code audit read](lookup-code-audit.md).
   For FSM code updates, the exact code and reference set must still be in the
   current task export. Finding the row in the UI does not satisfy that rule.

## Parent GET fields and CSV handling

The published [Generic Lookups parent GET](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-genericlookups_id-get.html)
and saved Payables view-200 responses cover LookupType, ViewApplicationId,
CustomizationLevel, Meaning, Description, ModuleId and RestAccessSecured
plus audit and ownership fields. The Payables task template's parent CSV also
has ReferenceGroupName, ModuleId1, ModuleKey, ModuleType, InsertLookupCode,
DeleteLookupCode, DeleteLookupType and ChangeSinceLastRefresh. Those columns
were absent from the compared GET responses. Audit attributes can vary as well.

Use the returned parent item and current requested text for
[Core parent PATCH](parent-patch.md). The missing CSV-only fields are not
needed for PATCH. Both parent CSVs stay header-only in code FSM packages.

## Validate saved lookup responses

For the code's creator, use the [code audit read](lookup-code-audit.md).
Parent configuration context does not contain or prove code-level CreatedBy.

After the selected workflow completes the shared-client GET and all pages,
validate the raw saved collection bodies with the Payables-owned checker:

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/generic_lookup_context.py \
  --lookup-type '<exact type>' --view-application-id 200 \
  --response-page '<page-0.json>' --response-page '<next-page.json>' \
  --project-id '<project-id>' \
  --output 'project/<project-id>/artifacts/<new-context-receipt.json>'
```

Save receipts in the selected project's `artifacts/` folder. Choose a new
filename in an existing directory. Omit `--output` for stdout.
Supply only the pages actually returned, in order starting at offset zero.
Each page must expose `items`, integer `offset`, `count`, positive `limit`,
and boolean `hasMore`; count must equal items length, offsets advance by
count, and the last page must close paging. Require exactly one returned
parent with the requested identity and a known `CustomizationLevel`. Unknown,
missing, lower-case or malformed configuration is unresolved, never a default
`U`. A finder delimiter (comma/semicolon) requires documented representation;
the checker cannot invent escaping or classify such a product key as invalid.

The pure API is `check_generic_lookup_context(response_pages, *, lookup_type,
view_application_id)`. Receipt format remains `core-generic-lookup-context-v1` for compatibility;
`RESOLVED` returns portable identity and configuration in `reference_context`.
`UNRESOLVED` returns safe error codes without server body, opaque links or
credentials. Output files are exclusively created, not overwritten.

The receipt always states `live_execution_verified=false`: saved JSON is not
proof of authenticated current data. The calling workflow must retain target,
privilege, request/response provenance and freshness evidence separately.
Configuration labels are U = User, E = Extensible and S = System;
operation permission belongs to the caller's source-backed policy, not this
technical identity checker. Parent context does not resolve a child's
predefined status, reference set or permission to change a child.
