# Absence Execution Routing Boundaries

Select the operation's resource and purpose before selecting its executor.
These boundaries apply to the six Absence business-object tasks, including
their local lookup, design, error-handling and Data Loader handoff rules.
They clarify existing routes; they do not authorize a new live operation.

## Absence business data

The normal Data Loader route manages records and associations in these
registered objects:

| Setup task | Business object |
| --- | --- |
| Absence Types | `absenceTypes` |
| Absence Plans | `absencePlans` |
| Absence Reasons | `absenceReasons` |
| Absence Categories | `absenceCategories` |
| Absence Certifications | `absenceCertifications` |
| Leave Agreements | `absenceLeaveAgreementTemplates` |

Use each task's current operation support, registered template, field and
relationship rules, Task Hook checks, immutable archive approval, and exact
readback. A DAT `RestAction` is an input to that declared loader workflow,
not permission to issue the corresponding REST call directly. Preserve
explicit task exceptions, such as Categories' separately approved
association-only ZAP route, without extending them to another operation.

An unqualified prohibition on direct mutations or instruction to use Data
Loader in one of these tasks refers to its business data. It does not route
Application Common Features configuration or deployment through the object's
REST-mode loader registration.

## Application Common Features

Enter [Apps Common](../../../../../core/fusion-api/apps-common/SKILL.md) and
follow the selected nested provider's complete current workflow. Merely naming
a dependency does not perform its validation or approve its execution.

| Selected operation | Owning route and boundary |
| --- | --- |
| Read or change a Redwood profile's configured Site value | [Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md), through the task's [Redwood prerequisite](redwood-profile-prerequisite.md). Business-data approval does not approve a profile change. |
| Configure a common lookup type or code | Absence [Manage Common Lookups](../../absence-management-common/manage-common-lookups/SKILL.md), then the Apps Common Lookups provider. Ordinary LOV selection keeps its declared task resolver. |
| Inspect a value-set definition or manage a supported child value | Absence [Manage Value Sets](../../absence-management-common/manage-value-sets/SKILL.md), then the Apps Common Value Sets provider. Do not infer definition-create support from child-value support. |
| Define a DFF context, segment, or value-set assignment | Absence [Manage Descriptive Flexfields](../../absence-management-common/manage-descriptive-flexfields/SKILL.md), then the Apps Common DFF provider's task export, validation and approved FSM CSV import workflow. |
| Deploy DFF metadata | The DFF provider's separate REST deployment workflow after successful configuration import, with exact deployment identity, payload, privilege and immediately preceding approval. |

DFF **setup-data import** is the provider's task-scoped `FSM CSV Import`
operation through `core.data-loader`. It is distinct from an ApplCore REST
write: do not give an `/fscmUI/applcoreApi` endpoint or its JSON body to Data
Loader, and do not use an Absence business-object DAT to configure or deploy
the DFF. Values for already deployed business-record DFF/DDF segments retain
their task's metadata-backed business-data workflow.

For any common-feature operation not declared by its selected provider,
record the workflow gap and stop that operation. Do not substitute an Absence
loader, browser Save, direct REST call or a route from another offering.

Treat source examples and route declarations as review inputs. For an audit
finding, trace the actual caller, method, endpoint, payload and selected
workflow's prerequisites. A correct declaration alone is not evidence of
execution or a passing semantic audit, and these boundaries do not suppress
automated findings.
