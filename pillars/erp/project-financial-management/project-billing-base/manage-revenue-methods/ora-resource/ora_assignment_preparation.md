# Revenue Method assignment preparation

Use this resource with the six task rule resources, not instead of them. The
helper validates/materializes assignment rows for new methods and prepares
existing configurator event-only changes from qualified complete state. It performs no
network calls, imports, approval or template packaging, and never marks a task
or native job successful.

For the complete interactive sequence, use ora_assignment_intake.md. Display eligible choices, capture the selected natural names and calculation level, and treat NONE as valid for ordinary optional associations. No field is selected merely because it is available.

## Supported matrix

| Classification | Extension Based | Process Configurator Based |
|---|---|---|
| Rate Based, Amount Based, As Incurred, As Billed | No child, or eligible ordinary revenue extensions including Current/ITD/custom | Eligible revenue configurator assignments, with backing extension and event |
| Percent Complete | Matching active Percent Complete Revenue child, plus compatible custom nonpredefined children | Invalid combination |
| Percent Spent | Matching active Percent Spent Revenue child, plus compatible custom nonpredefined children | Invalid combination |

Current and ITD are not a special mutual-exclusion pair. Extension Based permits
at most one **active predefined** extension; two different nonpredefined custom
extensions are not prohibited by that rule. Duplicate method/extension/configurator
identities are rejected irrespective of status. A percentage required child
cannot be inactive. The ordinary UI selector excludes the six reserved Percent
Complete, Percent Spent and Process Configurator Invoice/Revenue names.

## Qualified inputs and command

For creation capture assignment_choice first: NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR. Prompt if missing; prior explicit input is sufficient. NONE defaults an omitted calculation level to Associated Project. A selected extension/configurator requires asking the level only if missing. Preserve explicit compatible values and reject explicit blank/invalid values. No optional association is defaulted. NONE for percentage creation means no additional optional assignment, with the required percentage child explained.

Apply the Project artifact boundary in SKILL.md before invoking this helper.
Use the public project artifact workflow for canonical input qualification,
output containment and a fresh destination; the helper uses exclusive creation
and does not replace an existing artifact. It returns exit 2 when output
creation fails. Do not import framework functions or add a parallel writer.

Run the applicable named readers in ora_reference_lookups.md. Normalize
their complete observed rows into JSON collections named extensions,
configurators and events under references; retain raw owner evidence, hashes,
completeness, target and locale separately. Custom references need current target
evidence; delivered references are described in ora_delivered_extension_lookup.md.

Every selected or materialized extension, including percentage and process-backing
children and inactive assignments, must have StartDateActive on/before the target
application current date and EndDateActive blank/null or on/after it. Equality is
valid. Both UI selection and the native entity existence validator enforce these
rules; the preliminary native name resolver alone is insufficient.

The owning workflow supplies qualified target application-date context in
references.application_date (YYYY-MM-DD), retaining target, observation and
provenance evidence separately. The helper does not acquire or certify that
context. Do not substitute the workstation clock, infer it from client timezone,
invent a reader or ask the user for a method date. Unavailable qualified context
is REF_UNAVAILABLE for affected assignments. Malformed context or missing/invalid
extension dates is REF_INCOMPLETE; future/expired references are REF_INELIGIBLE.
Reference dates accept YYYY-MM-DD or YYYY/MM/DD; EndDateActive must be present
even when blank/null. Legacy --as-of remains ignored and cannot override context.

Display only eligible extension choices without selecting one automatically.
Ordinary methods with NONE in either mode need no extension or date context.
Configurator/event-only choices do not require extension-date context; actual
process assignments still validate their backing extension.

Delivered Current/ITD Revenue Fee, Process Configurator Revenue and the required percentage references resolve through the structured lookup in ora_delivered_extension_lookup.md. FSM omission is expected and is no longer a handoff blocker for those known names. The helper records which authority was used and gives any provided current observation precedence. Custom extensions retain current-reference requirements. The reference lookup is product reference data, not proof of a target read or saved import.

The JSON also contains methods, a list of native parent fields plus the non-native business field assignment_choice with an
assignments list containing the advertised native child fields. Materialize
explicit parent mode before invocation. Preserve missing versus supplied
empty values; defaults apply to omitted values, not explicit invalid values.

```text
python scripts/validate_assignments.py --input <project-qualified-input.json> --output <project-assignment-result.json>
```

Exit 0 means locally prepared assignment rows; exit 1 means consolidated issues.
Never upload the returned methods if issues exist. The helper deliberately does
not certify reference provenance, parent name/rate/length validity, target
absence, whole-package schema, installed languages or saved-state preservation.
Those remain mandatory checks in the main task resources and owning workflows.
Never pass an existing operation under methods as creation. Use the separate
event_updates contract below for the one supported maintenance delta.

## Existing configurator event-only updates

Use the same CLI and artifact-boundary checks, but supply event_updates instead
of methods. The two modes cannot share an input/package. Each request contains
only exact BillMethodName, BillingExtensionName=Process Configurator Revenue,
Name (the existing configurator), EventTypeName (the new event), and optionally
BillMethodFlag=R. Other update fields are rejected, not ignored.

references.method_state is the owning reader's complete fresh native baseline:
a list of groups with origin=custom, parent (all 11 native columns), assignments
(all 9 columns, every sibling) and translations (all 6 columns, every language).
Cells remain strings, including exported blanks. Use the current template's
exact headers; an unsupported schema blocks preparation. Retain the independent
custom-origin and export/provenance proof outside this normalized collection.
references.events supplies qualified current eligible event evidence.

The helper locates the exact existing ordinary PROCESS_CONFIG_BASED method and
active BILLING_EVENT assignment, at either calculation level, and deep-copies
its complete state. Only the requested EventTypeName and derived transient
EventAdjustFlag change. Extension/configurator identities, order, status,
parent values, inactive siblings and translations survive unchanged. Do not
apply create defaults or require unchanged references to pass new-selection
checks again. Plan association alone is not a reason to refuse this event delta.

The result includes methods with parent, assignments and translations plus the
explicit before/after changes list. Any issue suppresses all prepared methods;
no row may be dropped into a partial upload. An entirely unchanged request is
no_op with no methods and no import. Build the native ZIP from the complete
prepared groups, then evaluate the final immutable archive against that exact
baseline and event-only delta using the normal Task Hook/Core handoff. Include
all three CSV members and original metadata. Never replace an assignment by
removing/recreating it or add a missing assignment as fallback.

After native completion, independently export and compare every affected parent,
assignment and translation against before-state, allowing only the approved
event changes. Also preserve unrelated methods. Treat EventAdjustFlag and
AsmFlag as transient input controls, not invented persistent differences. Local
tests do not establish native acceptance; retain actual live results separately.

## Materialization and verification

- Percentage create: add the matching required active child if omitted and record
  that default in the preview; retain explicitly supplied children for validation.
  Set native AsmFlag Y and include the child explicitly; native import does not
  promise the UI's automatic child creation.
- Process mode: omitted backing name becomes Process Configurator Revenue;
  omitted transaction becomes BILLING_EVENT. Preserve explicitly wrong values
  for rejection. Require active Y, supported calculation level, unique positive
  processing order, eligible configurator and eligible event; at most ten rows.
- Native Name is the configurator name, not the revenue-method identity.
  EventTypeName is the event natural name and derives the stored transaction type;
  EventAdjustFlag comes from the actual event. Read event choices through eventTypesLOV; revenue-only and adjustment-disabled are required. Do not filter out MigrationFlag Y or add a separate prepayment test. Do not supply a fabricated N.
- Child keys are ORA_PJB_BILLING_METHOD.BillMethodFlag=R and the exact parent
  BillMethodName. Preserve target-native CSV headers/order and original ASM
  metadata. Include exactly all intended parents and validated child groups.
- Before handoff, validate every ordinary parent/rate/status/text rule and current
  absence, then evaluate the compiled graph through the owning Task Hook. The
  helper result is evidence for relevant rules, not a replacement graph result.
- After approved Data Loader execution, compare every persistent parent/child
  field and complete language group using a separate fresh export; preserve
  every pre-run row. Report transient AsmFlag/EventAdjustFlag separately from
  saved values. A terminal job or local test alone is insufficient for business Pass.

## Runtime boundary

Runtime preparation depends only on the bundled reference values and declared owning FSCR
read/import workflows. No source repository, remote view, storage or source
framework is required. The configurator REST identifier is ConfiguratorId;
native assignment input uses the selected natural Name, not that identifier.
