# Manage Subledger Application Defaulting Rules

Classify each application, process category, event class and event type as new,
existing-update or unchanged before applying defaults. Classification is per
object, not per load: creating a child does not turn its existing parent into a
new object. Creation defaults never fill omitted fields on existing objects.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AllowReversalsFlag | N | New application only, when its reversal option is omitted | No | |
| ValuationMethodFlag | N | New application only, when its valuation method option is omitted | No | |
| TransferToPeoplesoft | N | New application only, when its transfer target is omitted; grouping compatibility requires N but does not authorize changing an existing application's target | No; an explicit or existing incompatible value requires an explicit correction | |
| AutomaticallyDeleteInvalidTransactionsFlag | N | New application only, when automatic deletion of invalid transactions is omitted | No | |
| MaintainSupportingReferenceBalancesFlag | Y | New application only, when the supporting-reference-balance option is omitted | No | |
| GroupSourceDataOnImportFlag | N | New event class only, when grouping configuration is omitted | No | |
| CalculateAccountedAmountsFlag | Y | New event class only, when this option is omitted | No | |
| CalculateGainLossAmountsFlag | N when GroupSourceDataOnImportFlag is Y; otherwise Y | New event class only, when this option is omitted after grouping is resolved | No; do not silently override a conflicting supplied value | |
| DefaultUserJournalCategoryName | Exact EventClassName | User omits DefaultUserJournalCategoryName for a new event class | No | |
| ApplicationDescription | Concise functional description of ApplicationName | New application only, when its description is omitted | No; generated value must not exceed 256 characters | |
| ProcessCategoryDescription | Concise functional description of ProcessCategoryName in its application context | New process category only, when its description is omitted | No; generated value must not exceed 240 characters | |
| EventClassDescription | Concise functional description of EventClassName in its process-category context | New event class only, when its description is omitted | No; generated value must not exceed 255 characters | |
| EventTypeDescription | Concise functional description of EventTypeName in its event-class context | New event type only, when its description is omitted | No; generated value must not exceed 240 characters | |

## Existing Objects and Partial Updates

| Situation | What Happens |
|---|---|
| An existing object omits an option, description or journal category | Preserve its existing value and omit the unchanged mutation column when the current loader contract permits. Do not apply creation defaults, regenerate descriptions or infer clearing. Explicit clearing needs user intent and a supported current loader representation |
| A requested update changes grouping, calculation or the application's transfer target | Evaluate only the affected compatibility rules against current values merged with explicit requested changes. A parent transfer-target change requires complete evidence for all its affected existing event classes, not just a selected child; do not change those classes implicitly. Resolve required omitted current values through inspect_fah_application_event_model; missing current evidence blocks rather than triggering creation defaults. Keep current-value evidence separate from writable changes |
| A requested grouping change conflicts with a preserved flag or parent transfer target | Disclose the conflict and propose the compatible changes for explicit customer correction. Do not silently change omitted gain/loss flags or the existing application's transfer target, even when a new event class is being added |
| Only a description changes | Validate and compare that description; preserve all omitted fields and do not demand unrelated flag inputs or generate replacement descriptions elsewhere |
| A load contains existing parents and new descendants | Apply defaults only to the individual new objects. Preserve every existing parent's options/descriptions; adding a grouped class requires the existing application's compatible transfer target or an explicit approved correction |
| No explicitly requested semantic change remains | Return the reviewed no-op; do not create a default-only or empty load |

## Authoring Regression Scenarios

| Scenario | Expected Result |
|---|---|
| Existing class has grouping Y and gain/loss N under parent transfer N, with accounted amounts N; request CalculateAccountedAmountsFlag=Y | Emit only the explicitly requested flag plus required identity/linkage. Preserve grouping, gain/loss, parent transfer and descriptions; do not apply creation defaults to existing objects |
| Mixed existing-object updates and new descendants in one request | Classify each object independently. Apply defaults only to the new objects and preserve every omitted existing field; a new class never authorizes resetting its existing application's transfer target |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.APPLY_DEFAULTS | step | 40 | apply_default | applied->MSA.ENFORCE_DESIGN;blocked->MSA.HANDLE_ERROR | MSA.CHECK_DEPENDENCIES | stop | After dependencies are ready; apply creation defaults only to individually new objects, preserve omitted fields on existing objects and retain required current-state compatibility evidence |
