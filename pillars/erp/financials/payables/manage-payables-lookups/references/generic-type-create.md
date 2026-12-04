# Create a Payables Generic lookup type

Use this route only for an explicit new Generic type request. Reuse
[Core Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
for reads and the [existing single-request Core write transport](generic-lookup-writes.md#write-transport)
for the approved POST. Do not change Core or create a second HTTP/auth client.

## Contract and scope

The type-create contract exposes POST
`/fscmRestApi/resources/11.13.18.05/genericLookups`.
LookupType and ViewApplicationId are create-time identities, immutable on update.
ViewApplicationId is an integer/int64 with precision 18 and no published value
allowlist. An explicit 200 therefore fits the published request schema; neither
the schema nor an offline test proves that the target deployment accepts it.
Do not transfer a child-code entity-mapping failure to this parent-type operation.

The task selects customer User-type creation, not seeded System/Extensible type
authoring or REST-security changes. These are task scope choices, not claims
that the Oracle schema forbids those fields. No nested codes, translations or DFF
are included. Creating a type does not establish that its child-code creation works.

| Field | Type-create handling |
|---|---|
| LookupType | Required exact nonempty string, maximum 30; same as targetKey |
| ViewApplicationId | Required explicit integer, precision 18; same as targetKey; 200 is accepted, never inferred from AP ownership |
| ModuleId | Required nonempty string, maximum 32; current evidence must establish the selected module belongs to Payables |
| Meaning | Required nonempty string, maximum 80 |
| Description | Optional string, maximum 240, or explicit null |
| CustomizationLevel | U; apply the documented U default explicitly when omitted, and disclose it in the preview |
| ApplicationId, ApplicationShortName and audit fields | Read-only; never send them in the body |
| RestAccessSecured | Not selected for this workflow; do not send, clear or weaken security to make creation succeed |

## Preparation and execution

1. Bind the selected environment and explicit create intent to exact LookupType,
   ViewApplicationId and the intended Payables module. If the new type's view is
   missing, ask for its intended lookup view; an absent type cannot supply one
   through discovery. Do not infer this type's view from another type.
2. Through Core, inspect the target service description and query the exact pair
   using [LookupTypeFinder](generic-lookups.md#exact-parent-resolution). Save all
   advancing pages with their request provenance. Require a complete empty
   result with sufficient current visibility. A collision stops create; a
   401/403, filtered scope, wrong query or missing page is not proof of absence.
   Do not switch views, use upsert, or silently convert the request to update.
3. Resolve the AP application module with resolve_payables_lookup_module in
   [reference lookups](../ora-resource/ora_reference_lookups.md), using the
   [Core BOSS client and its authentication route](../../../../../../core/fusion-api/rest-api-client/references/boss-rest-api.md).
   The taxonomy GET contract
   exposes moduleName, moduleKey, moduleType, alternativeId and moduleId.
   Read complete stable pages and require one AP/AP/APPLICATION/200 node.
   Some deployments expose moduleGUID instead of the documented moduleId;
   verify the current identifier contract and cross-check the GUID against a
   current lookup ModuleId before using it. Do not blindly request a field the
   target service does not expose. Stop on unverified mapping or ambiguity.
   Use the resolved identifier as ModuleId; a supplied different module blocks.
   This workflow selects the AP application module, not arbitrary descendant
   modules. Neither a lookup view nor a lookup's ApplicationId proves taxonomy
   ownership. Retain request provenance separately from saved JSON.
4. Prepare operation create, resource type, targetKey with only LookupType and
   integer ViewApplicationId, and the minimal body above. Supply moduleEvidence
   with the exact ModuleId, moduleName AP, moduleKey AP, moduleType APPLICATION,
   alternativeId string 200, and a nonempty evidence reference to that current
   taxonomy read and any required identifier cross-check.
   Do not include currentResource, currentParentKey or childEligibility; there
   is no existing parent or child to validate.
5. Run check_configuration_context.py using the same CLI shown in SKILL.md,
   passing the complete empty exact-query pages as response-page inputs. Apply
   defaults_applied, then require prepared_body_sha256 to match the prepared
   body. ABSENT means absent in supplied pages, not live privilege or approval.
6. Complete the task rule plan and environment/privilege checks. Present the
   exact environment, root collection, POST body, User configuration and intent
   to create only the type. Obtain approval bound to that exact preview.
7. Send one POST to the root collection via the existing trusted Core transport.
   Omit Upsert-Mode or set false. Apply the normal timeout, diagnostics,
   redaction and no-replay rules, including on 401/403. Never send a child POST
   as part of this request.
8. After success, follow the returned item link and independently repeat the
   exact type/view finder through Core. Require one matching parent; compare
   LookupType, ViewApplicationId, ModuleId, Meaning, any supplied Description,
   and CustomizationLevel U. Confirm ModuleId still matches the authoritative
   AP taxonomy node; record returned ApplicationId and ApplicationShortName
   separately from ViewApplicationId. Do not require them to equal the view or
   use them instead of the verified module binding. Retain the opaque parent
   and child links for subsequent requests.
   Report verified completion only after these fresh GET assertions pass.

On an uncertain POST, reconcile the same pair before proposing a newly approved
retry. On an unexpected persisted view, module, ownership or other mismatch,
report partial/unverified execution and stop; do not create another type, change
identity, relax security or delete the result automatically.

## Synthetic preview shape

This is offline input, not a real module, environment selection or approval:

```json
{
  "operation": "create",
  "resource": "type",
  "targetKey": {"LookupType": "ZZ_AP_EXAMPLE", "ViewApplicationId": 200},
  "body": {
    "LookupType": "ZZ_AP_EXAMPLE",
    "ViewApplicationId": 200,
    "ModuleId": "SYNTHETIC_AP_MODULE",
    "Meaning": "Example Payables type",
    "CustomizationLevel": "U"
  },
  "moduleEvidence": {
    "ModuleId": "SYNTHETIC_AP_MODULE",
    "moduleName": "AP",
    "moduleKey": "AP",
    "moduleType": "APPLICATION",
    "alternativeId": "200",
    "evidence": "synthetic-module-read"
  }
}
```
