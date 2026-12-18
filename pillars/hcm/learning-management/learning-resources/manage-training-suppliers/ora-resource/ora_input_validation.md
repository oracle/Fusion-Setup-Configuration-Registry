# Manage Training Suppliers Input Validation

## Source Basis

- Apply this task's packaged input, reference, readiness and execution contracts.

Creation rows below apply only to create. Explicit update requests use the maintenance extension and the update rules below.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Supplier identity | User-provided Name | Block the row before proposal | Ask for the supplier name; never generate or recommend it | Every requested supplier |  |
| Tenant-required configuration | Required flexfield segments and accessible Set when enabled | Block creation | Request only the configured missing values | Tenant configuration makes the value mandatory | validate_required_supplier_configuration |
| Recommended fields | Description and Contact | Offer together once with a name-only choice | Follow the shared intake one-time offer; include both in the standard template and validate retained values without individual Skip prompts | Before the versioned proposal |  |
| Optional material | Administrator-only related material | Omit without prompting | Preserve supplied material; verify support or obtain explicit deferral/removal | Material is supplied |  |
| Data Loader source | Valid friendly Excel intake, technical Excel/DAT source, or internally mapped source | Block artifact preparation | Parse friendly headers or validate the technical source; generate only the business-friendly XLSX for customer entry | Every request | validate_training_supplier_dataloader_contract |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Contact is supplied | Resolve exactly one accessible HCM person or offer correction/removal | Continue with resolved contact or user choice | resolve_contact_person |
| Same-name supplier candidates exist | A name match is not a duplicate decision | Show identifiers and statuses; require use-existing or create-another choice | inspect_existing_training_suppliers |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name is nonblank and user-provided | Trim accidental outer whitespace only; reject missing or generated names | Every row |  |
| Description intake label | Explain as recommended but optional; leave blank when omitted without requiring explicit Skip | Every row before proposal |  |
| Description provenance | Accept user text; generate only from supplied context and label it skill-generated | Description is present or drafted |  |
| Contact intake label | Explain as recommended but optional; leave blank when omitted without requiring explicit Skip | Every row before proposal |  |
| Contact identifier | Accept full name, person number, person ID, or email; never choose among multiple matches | Contact is supplied | resolve_contact_person |
| Set and flexfield intake | Label these Conditional; show the accessible Set and configured segment choices when enabled, identify configured required segments, and state Not applicable when the tenant does not expose them | Every row before proposal | validate_required_supplier_configuration |
| Related material intake | Preserve supplied administrator-only URL or readable file; do not ask when absent | Material is supplied |  |
| Related material validation | Require a valid URL or readable file; allow removal because the material is optional | Administrator-only material is supplied |  |
| Data Loader source | Accept friendly `.xlsx`, existing technical `.xlsx`, `.dat`, or a validated ZIP containing DAT; generate the pillar-local business-friendly XLSX when no source exists | Every request | validate_training_supplier_dataloader_contract |
| Creation executor | Use `core.data-loader` for one or many rows; do not ask for a single-or-bulk or REST-versus-Data-Loader choice | Every request |  |
| System-populated values | Explain that status, supplier number, supplier ID, and audit fields are returned after creation; do not ask the customer to enter them | Every row |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TS.VALIDATE_INPUT | step | 1 | validate_input | valid->TS.RESOLVE_REFERENCES;no_changes->TS.NO_CHANGES;invalid->TS.BLOCKED;failure->TS.FAILED | none | stop | Create: validate supplied Name and source. Update: validate one existing target and explicit keep/replace/clear intent; never apply creation defaults; no_changes after baseline comparison returns without upload |

## Update Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Existing target | Resolve exactly one accessible supplier by number, ID or exact name; bind returned ID and number; missing or ambiguous blocks | Update only | inspect_supplier_update_target |
| Field intent | Accept name, description, contact and status with keep/replace/clear; omission means keep; name and status cannot clear; status replacement requires ORA_ACTIVE or ORA_INACTIVE plus live validation and the guarded inactivation contract; keep/clear cannot carry a value | Update only |  |
| Contact replacement | Resolve one accessible person; keep/clear does not search | Update contact replacement | resolve_contact_person |
| Update template | Require the update XLSX delivery receipt even for chat; reject unknown columns, conflicting actions or multiple rows | Update only |  |
| Field clearing | Require verified supplier-specific encoding or the explicitly marked fixed-target acceptance probe; no assumed blank or #NULL behavior | Explicit optional-field clear |  |
| Update source | Existing keys plus RestAction=PATCH and only changed fields; validate exact single-root single-row ZIP | Update only | validate_training_supplier_dataloader_contract |
