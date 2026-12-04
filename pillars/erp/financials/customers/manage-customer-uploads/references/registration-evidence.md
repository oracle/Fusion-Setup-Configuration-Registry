# Registration and argument binding



## Current delegated workflow

Use `review_delegated_registration(candidate, operation, environment, publication,
live, capability_evidence, runbook_control)`. It retains the full recipe checks
below, checks complete targeted live BO/FBDI identity and routing metadata,
and requires runBookTaskCode capability through `customer_loader_capability.review`.
The result is task prerequisite evidence, not approval or an exported core plan.
Follow [core delegation](core-delegation.md) for the actual decision and import.

At ARCU.EXECUTION_GATE, the declared read-only capability request is GET
`/hcmRestApi/resources/latest/dataLoaderDataSets/describe`, through the existing
core REST client and selected environment profile. Retain the complete response
with schema_version `ar-customer-loader-capability-v1`, environment_url, path,
captured_at, evidence_reference and response. Require the exact collection
initiateDataLoad action's runBookTaskCode parameter, not another resource/action.

Live registration evidence retains complete pages from the existing core targeted
Customers BO/FBDI metadata lookup. Preserve the request, pagination and complete
child metadata. Do not substitute an unfiltered absence inference, a finder with
duplicate interface rows, or a fabricated record. Shared environment prevalidation
is a separate check, not replaced by this task review.

### Template timestamp semantics

The public `dataLoaderBusinessObjects.LastUpdateDate` comes from
`TemplatesBusinessObjectVO`'s `TemplatesEO.LastUpdateDate` on `HRC_DL_TEMPLATES`,
joined by a left outer join. It is not the audit date of the registration that
holds `LOAD_ADAPTER_CONFIG`. No template row can mean a null date; regenerating
a template can yield a date later than the deployment qualification. Neither
observation establishes a registration-recipe change. This mapping was inspected
in Fusion source label `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261110.1800.S`;
it is source evidence, not certification of every deployed release build.

Missing/null template dates are allowed without a waiver. A supplied non-null
date must still be a valid timezone-aware timestamp; malformed values fail with
`REGISTRATION_TEMPLATE_TIMESTAMP_INVALID`. Empty strings are malformed, not
substitutes for JSON null. The result retains `template_last_update_date` and
reports `reported_bo_change_since_qualification: null` (unknown), never false
as an inference from a template date. `server_recipe_read_live` and
`private_recipe_unchanged_proven` remain false. Capture timestamps and their
ordering remain mandatory; the template date is not used for those checks.

The complete raw live evidence remains fingerprinted. The binding includes
`registration_review_policy: template-timestamp-informational-v1`; regenerate
the proposal through the normal workflow rather than reuse a preview made under
the previous policy. This adds no approval, read route or execution authority.

The full retained recipe must still match the reviewed contract, and the fresh
public metadata must still match the qualified BO identity, application,
interface, loader, UCM account and complete file-prefix set. Known registration
changes require renewed qualification. Public metadata cannot detect a private
recipe-only change; automatic detection of that change requires a supported
current full-recipe readback or a version/fingerprint covering that recipe.
This limitation also applies when the template date is populated. Do not invent
such a marker, edit an audit date, regenerate a template just to satisfy this
check, or promote an unqualified publication to a qualified one.

## Historical envelope workflow

The APIs below remain for retained evidence from core versions that produced
these envelopes. Do not synthesize these inputs on a different core workflow.

`scripts/customer_registration_review.py` compares supplied registration evidence
with the reviewed [registration recipe](../assets/customer-registration-contract.json)
and the actual central preflight envelope. It has no Fusion client, query,
submission, retry or approval capability. Registration IDs remain run evidence;
they are not defaults in the portable recipe.

Supply `ar-customer-registration-evidence-v1` with environment_url, a timezone-aware
captured_at, evidence_reference, boolean complete and records. The records are the
complete, unfiltered exact Customers discriminator readback. Each record preserves
BUSINESS_OBJECT_ID, UI_BUSINESS_OBJECT_ID, BUS_OBJ_FILE_DISCRIMINATOR,
BUS_OBJ_TOP_DISCRIMINATOR, OBJECT_TYPE, PRODUCT_AREA, PRODUCT_FAMILY, MODULE_ID,
APPLICATION_ID, LOAD_ADAPTER_INTERFACE_ID, LOAD_ADAPTER_REF,
BUSINESS_OBJECT_VO_FQ_NAME and full LOAD_ADAPTER_CONFIG. IDs must be strings;
LOAD_ADAPTER_CONFIG is raw JSON text. Missing, truncated or multiple rows fail.
Retain capture provenance and review its freshness; relabeling an old readback
with the current time does not refresh it.

Call `analyze(candidate, operation, environment, core_envelope, evidence,
runbook_control)`. It recomputes the central envelope fingerprint, verifies exact
archive/environment/FBDI/Customers/member/account/interface routing, requires
Run Book task-code support and the active matching project binding, and compares
all configuration content with the reviewed recipe. Different validation SQL,
scope resolver, arguments, metadata, disabled status or unknown properties require
an explicit authoring review. JSON formatting alone is immaterial; duplicate keys
and nonfinite values are invalid. Comparisons distinguish booleans from numbers.

The result provides `final_data` for inclusion in the actual Task Hook preview,
once every planned rule has been evaluated. `customerFbdiBinding` retains hashes
of the candidate, full normalized registration, argument recipe, preflight,
registration evidence, reviewed contract and project Run Book binding. Do not
manufacture passed rule results or replace the central envelope with this result.

After Task Hook creates a preview, call `preview_context` with the same raw inputs
and that actual preview. It recomputes the evidence checks and requires the same
binding in `finalData`, correct task/route and ordered capture time. The resulting
context is consumed by the existing loader-validation acceptance helper.
`preview_id` is the SHA-256 of the entire retained Task Hook preview, not a server
identifier. Include any eligible gap acceptance in the normal candidate decision.

`arguments_sha256` binds `applicationArguments` **and** the scope-resolver query
and binds. For this recipe, Fusion derives the batch name and import-process
argument from the eventual interface request; document and batch IDs are null,
and mode is ESSCREATE. These future values must not be fabricated before preview.
After submission, compare actual scope/process/staging evidence with that recipe.
The recipe hash does not prove the actual five values were passed successfully.

This check does not establish freshness/authenticity by itself, prevent a server
registration edit after capture, prove UCM privileges, classify field effects,
grant approval or establish live readiness. Retain these limits in the campaign.
Core still owns immutable upload, permission enforcement, initiation and status;
the task adds no post-approval metadata request or alternate import path.
