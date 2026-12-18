# Instructor intake and performance

## Deterministic intake order

VILT provider/account association is optional when creating an instructor and
can also be added or updated for an existing instructor. No VILT selection is
required for an instructor-only request. For updates, follow the separate
[maintenance intake](../../references/instructor-maintenance.md); declining a
VILT change preserves current associations. Both journeys require configured
provider selection followed by configured account selection when VILT is chosen.
Use the separate [VILT adapter](instructor-vilt.md), which verifies
the deployed child BO mapping before enabling its Data Loader session.

Use these stages around the existing create graph; they do not add approval or
readiness overrides. Stop at the first missing input or failed applicable check.

| Stage | Next action | Completion condition |
| --- | --- | --- |
| 1. Scope | Retain the selected environment and resource. Clarify an ambiguous request for an instructor with a location. | Instructor has Person and optional Training Supplier; its displayed employment location is read-only. A new classroom or reusable HCM Location is a separate requested resource. |
| 2. Pre-intake | Verify login, functional access, resource scope, Set, DFF and page configuration. | Early prerequisite gate passes, permitting only missing/not-attempted person visibility to remain pending. Never require Person selection to deliver its intake template. |
| 3. Template | Retain the shared-DFF choice and generate/present the tenant-validated Excel template. | Current schema and conditional-field mappings are bound to the template and delivery receipt. No request to re-enter already supplied values. |
| 4. Person | Ask once for the missing identifier, search, show candidates and require explicit version-bound selection. | Fresh exact-ID resolution yields one ACTIVE person; complete duplicate inspection returns no instructor. On zero matches offer a refined identifier; never infer an identity. |
| 5. Optional inputs | Offer Training Supplier and Related Materials together once, and explicitly ask whether to create a VILT account association. | Preserve each decision separately. Resolve supplier; retain materials. For VILT use the separate adapter to select a configured provider/account and check child BO support; missing target mappings block preparation unless explicitly deferred. |
| 6. Create readiness | Complete row-level access, value validation, root-only configuration, task graph and active Run Book checks. | Every create dependency passes. A planned graph or early intake pass alone is insufficient. |
| 7. Prepare | Build proposal and exact shared Data Loader artifact, run Task Hook and archive cross-check. | One immutable preview identifies target, person, supplier/omission, operation and artifact hash. |
| 8. Approval and execution | Use the existing exact-artifact approval, then submit once. | Accepted request is monitored to terminal status and independently read back. No uncertain automatic resubmission. |
| 9. Accepted chat VILT/template follow-up | Use the [local journey coordinator](instructor-vilt-journey.md) after retained optional intake. Reconcile root, obtain exact provider-validation approval, present returned templates, then use the exact combined account/template batch approval and both readbacks, or the template-only batch for an existing account. | Explicit template selection and both child readbacks pass. Empty templates remain pending. Saved progress never substitutes for live gates or approval. |

Classroom/location work follows its own request, reference selection, preparation
and approval. It must not loop back into instructor Person or optional-field
intake, or block a ready instructor merely because classroom details are missing.
Do not submit either resource until its exact preview has been approved.

On expiry, changed target/principal or missing local evidence, retain all business
answers and refresh the affected provider evidence. Revalidate/regenerate the
template only as its configuration/schema binding requires. Never reconstruct a
candidate fingerprint or an approval from chat; rerun the declared reads and
rebind the retained exact identity. Report the resource and stage that remain
blocked rather than restarting completed questions.

## Packaged intake

Use the selected FSCR repository for every helper, template profile, rule registry,
and shared loader. An external properties file may select FAAS4; that does not
authorize importing code from another checkout. Do not create ad-hoc run scripts.

1. Retain the environment, Person selection and optional-field decisions already
   supplied. Complete security, DFF, Set and Redwood prerequisites using the parent
   assessment providers. Reuse unexpired same-request evidence through the gate;
   refresh only invalidated dependencies. A login, target, scope or input change
   invalidates affected evidence. Never reuse another user's access assessment.
2. Run `scripts/instructor_intake.py prepare-intake --context <context.json>
   --assessment <assessment.json> --evidence-root <private-root>
   --schema-evidence <current-loader-schema.json>
   --conditional-fields <current-discovered-fields.json> --output-dir <private-output>`.
   The gate validates prerequisites before generating the workbook. Supply the
   loader schema captured for this request and target; archived metadata from a
   different run is not acceptable. The packet reuses an unchanged workbook only
   after checking the gate, context, assessment, schema, conditional fields,
   profile and artifact hash. Omit --conditional-fields only when discovery
   establishes that no applicable supported conditional fields exist. The helper
   derives Set enablement from complete current-row foundation decisions.
3. In one response, show prerequisite notices, the actual workbook link, missing
   Person input, optional Training Supplier and optional Related Materials (files or
   URLs, administrators only). Collect materials alongside the details following
   [attachment intake](../../references/related-materials.md#collect-materials-during-resource-intake),
   retaining them separately from the root loader. Ask through the chat intake UI or
   accept the workbook. Do not ask the person question before showing the link.
   Record delivery only after the link is actually presented. A generated packet
   is not a delivery receipt. Declining new custom fields does not skip ordinary
   optional fields. Preserve an explicit Skip; never infer it from silence.
   Separately ask "Would you like to create a VILT account association for this
   instructor?" with "Yes, add a VILT account" and "No, continue without VILT".
   Reuse an explicit VILT answer already supplied; do not infer No from declining
   supplier, materials or shared custom fields. Retain the answer in private
   per-instructor intake decisions, outside normalized root loader values.
   For Yes, selection must come from configured providers and then accounts under
   the selected provider. Use instructor_vilt.py for lists, current account
   validation and the separate child-load session. Missing deployed BO mappings
   keep creation pending unless VILT is explicitly deferred/removed.
   Do not request free-text provider/account
   names, invent choices or silently proceed with a root-only load.
   Show configured account choices before collecting the instructor's provider
   username, and retain an unchanged account selection already supplied. For a
   request to select an individual Teams user, follow the VILT reference's
   list-first user lookup guidance. Explain an unavailable directory capability
   before offering manual entry; retain a list-only request pending support.
   Do not ask whether to add a meeting template. Chat VILT intake continues
   through separately approved provider validation with `--retain-templates`.
   Automatically bind a fresh catalog containing only `DEFAULT` and report it
   without a question. Multiple templates require an explicit M-label choice;
   a lone non-default also requires selection. Empty results remain pending.
   Saving still requires a separate template-only Core preview/approval after
   account readback. Honor earlier explicit deferrals and Skip. Existing Excel
   intake fields and parser behavior remain unchanged.
4. Use `instructor_intake.py normalize --format chat|excel --input <file>` for
   either path. For Excel, pass `--conditional-fields <current-discovered-fields.json>`
   using the same conditional DFF fields as template generation. Instructor Set
   columns are excluded even when filtering is enabled; legacy Set columns are
   rejected with a correction message. Chat JSON is `{"rows":[{"values":{"person":<value>,
   "trainingSupplier":<optional-value>}}]}`. Typed references can use kind/value;
   unqualified Person values use partial-name discovery and explicit selection.
   Supplier strings are search text. Try an exact title first, then show
   case-insensitive matches in supplier names and numbers, including status.
   Require explicit selection of an active supplier for partial matches, even
   when only one is found. Retain the selected supplier ID for exact resolution
   and proposal binding. Do not ask for a full title before searching or ask
   users to re-enter answers when switching modes.
   Normalization returns an `instructor-business-intake` packet with `creationRequest`
   (the existing root contract) and `viltIntake` entries keyed by the same `row_id`.
   Optional workbook columns collect Add VILT Account (Yes/No), provider, integration
   account, provider username, association status and Request Meeting Template
   (Yes/No). Blank cells mean pending; retain partial answers for chat follow-up.
   No plus account details or a requested template is a conflict. Active maps to
   `ORA_ACTIVE`; a blank status is not defaulted. Provider/account text remains an
   unresolved selector until current configured choices are explicitly confirmed.
   A meeting-template Yes is intent, never a template ID or permission to load it.
   Never pass `viltIntake` or the whole packet to the root loader.

   For enabled filtering, show accessible Sets in chat and require explicit
   selection for every instructor row. Populate the internal values automatically:

   ```text
   instructor_intake.py bind-set-selection --input <private-intake-packet.json>
     --configuration <current-configuration.json> --row-set-ids <private-row-to-set-id-map.json>
     --expected-origin <selected-origin> --expected-environment <selected-environment>
   ```

   The map is `{ "row1": "<explicitly selected accessible Set ID>" }`, not workbook
   input. This preserves `viltIntake` and adds `setId` only to `creationRequest`.
   It validates target, complete choices and the mapping, and never defaults the
   sole accessible Set or grants load authority. Build the proposal from the
   resulting `creationRequest`, rechecking current configuration before preview.
   When filtering is disabled, retain no Set value. Do not combine this binding
   with an earlier Set selector. For backward-compatible chat callers only,
   an optional `set` value remains an unresolved Set selector. Plain digit
   strings mean Set IDs; other strings require an exact accessible Set name or
   code. Typed selectors use `kind` (`set_id`, `set_code`, `set_name`, or
   `name_or_code`) and `value`. Proposal construction resolves the selector
   against current complete target-bound accessible Sets; ambiguous or missing
   matches require selection. Existing normalized `setId` requests remain valid;
   never supply both `set` and `setId`. Disabled filtering rejects retained Set
   inputs until the request is explicitly revised. Only the resolved `setId`
   enters the loader source and readback contract.
5. Use `instructor_workflow.py lookup-supplier` for retained supplier references,
   passing the same explicit target arguments as person lookup. Retain its
   target-bound `supplierLookup` in the resolved proposal row. Require active,
   unique and complete results. Validate writable `trainingSupplierId` against
   current instructor describe and loader metadata before preparation. Blank
   omits it. Supplier lookup never authorizes creation.
6. Validate the exact proposal and archive with shared loader/Task Hook. Ask once
   for final artifact approval; then submit, monitor via the shared status
   operation and read back the expected person/supplier association. Never retry
   an uncertain submission automatically.

The customer workbook exposes Person, optional Training Supplier and optional
VILT workflow inputs. Root status and availability remain generated/derived.
There is no customer Set column. The skill binds the explicit Set selection to
internal loader values automatically. Optional VILT choices are retained
separately from root data for the VILT adapter's child load;
related materials use their separate post-create route. Supplied or mandatory Set/DFF values remain blocked
until verified mappings exist; do not offer nonfunctional editable columns.

Timing output distinguishes metadata and workbook work. Each shared GET records
elapsed wall time including shared-client startup and authentication; it is not
pure server latency. Record those stage totals when investigating slowness, and
retain failure diagnostics privately. Identity requests use the shared direct
connection policy for authorized internal environments, preserving TLS and token
verification. ZIP timestamps are filesystem-safe on Windows.
