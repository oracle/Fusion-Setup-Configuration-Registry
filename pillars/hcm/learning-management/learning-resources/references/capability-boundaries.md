# Learning Resources executable capability boundaries

The supported execution boundaries below apply to creation and existing-resource
maintenance requests as identified in each row.
Data Loader-only creation is binding for all three tasks. A REST describe property
does not prove that the registered loader component supports that property.

| Capability | Current boundary | Required evidence before enabling |
|---|---|---|
| Existing instructor maintenance | Separate [maintenance workflow](instructor-maintenance.md); Training Supplier replacement and guarded status changes through Data Loader PATCH | Supplier replacement verified in recorded test environment request 122009; status-transition live acceptance pending. Inactivation permits unknown dependency impact only with the explicit warning and exact approval, followed by Fusion validation and readback with stated limits. Verified unsupported usage still blocks. Per-run identity, visibility, foundations, metadata, approval and readback remain required. |
| Existing classroom maintenance | Separate [maintenance workflow](classroom-maintenance.md); core PATCH and scoped material operations | Capacity increase verified in recorded test environment request 120938. Other fields/materials and status transitions still need live acceptance. Status-only inactivation follows the shared live capability/warning/approval/readback policy; unknown dependency effects remain unverified. Verified unsupported dependencies, relocation/capacity reduction, root clears and DFF updates remain blocked. |
| Existing training supplier maintenance | Separate [maintenance workflow](supplier-maintenance.md); Name, Description, Contact and Status replacement | Name/description replacement verified in recorded test environment request 119537; rename verified again in request 121838. Contact replacement acceptance pending. Status uses live validation and [guarded inactivation](resource-inactivation.md); unknown dependency impact permits preparation with the explicit warning and exact approval, followed by Fusion validation and honest readback limits. Verified unsupported usage remains blocked; live acceptance is operation-specific. Clearing remains blocked after failed null-encoding acceptance. |
| Classrooms with existing HCM locations | Existing declared loader route; live validation required per run | Registered learningClassrooms schema, applicable references, Task Hook and exact approval |
| Training suppliers | Existing declared loader route; live validation required per run | Registered learningTrainingSuppliers schema, same-name intent and applicable references |
| Standalone instructors | Existing ACTIVE-person root-only adapter | Existing instructor configuration and person checks; no readiness override |
| Ad hoc classroom address | Not mapped by current classroom adapter | Country-specific shared-address contract plus loader mapping and readback tests; never silently create an HCM Location instead |
| Classroom/supplier DFF and Set | Conditional on actual live mapped columns | Deployed segment/Set evidence and loader validation; metadata names from sample tenants are not universal segments |
| Instructor Training Supplier | Optional exact active reference supported | Current instructor writable describe, loader trainingSupplierId, complete supplier lookup and proposal/archive binding |
| Instructor Set ownership | Supported by the root adapter when filtering is verified enabled | Current profile assessment, live registered `setId` mapping, complete accessible Set choices and an explicit selection for every row; preserve ownership through proposal, capture and readback |
| Instructor email, inactive/terminated assignment, custom DFF | Not enabled by current validator | Verified read/loader contracts, schema and validator changes, proposal binding and integration tests together |
| Related materials | Separate post-create maintenance module; no loader mapping; verify live acceptance for the requested operation and environment | Follow [Related Materials](related-materials.md): live child contract, parent readback, exact-material approval, visibility, file validation and independent readback |
| Instructor VILT provider/account associations | Optional for creation and updates through the separate [VILT adapter](instructor-vilt.md); no root-adapter provider writes | Current configured provider/account selection, deployed child BO/key mapping, exact child-load approval and independent readback; target BO publication/live acceptance may remain pending |

VILT is not a prerequisite for creating or updating an instructor. Offer it as
an optional association in both journeys. A No during creation omits VILT; a No
during update preserves existing associations. When selected, list configured
providers, then accounts under the selected provider. Do not describe provider
accounts as immutable Fusion data or as limited to a later update: the current
restriction is the target's verified lookup/association loader contract. The
packaged adapter does not publish missing BO registration or validate external
provider identities automatically.
An explicitly selected VILT change remains pending until supported or explicitly
deferred; optionality does not authorize silently dropping the user's selection.

For supplied unsupported optional data, retain it as pending input and explain
the limitation; ask to correct, remove or explicitly defer before omitting it.
Required tenant values cannot be deferred. An explicit deferral is not evidence
that Set filtering or a DFF is disabled. Do not promise a follow-up was executed.

The instructor's 20-row bound is a local adapter limit, not a Fusion limit.
Preserve the complete request and offer separately validated bounded batches;
never drop excess rows, request a quantity declaration, or treat one approved
archive as approval for a different batch. Automatic multi-batch orchestration
is not yet implemented.

No direct POST, browser creation, registration publishing, core modification or
readiness override is a fallback for an unsupported capability. Keep requested,
created, reused, blocked, failed and deferred outcomes distinct. Submission is
not completion; a completed load is not successful business readback.
