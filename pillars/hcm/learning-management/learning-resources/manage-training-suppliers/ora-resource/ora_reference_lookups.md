# Manage Training Suppliers Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_contact_person | Contact is supplied | Any nonempty search string; explicit person IDs use the existing exact lookup | GET /hcmRestApi/resources/11.13.18.05/workersLov?finder=findByWord;FilterAttributes=DisplayName PersonNumber WorkEmailAddress,PrimaryAssignmentOnly=true,SearchTerms={quoted_search_literal}&onlyData=true&limit=10&offset={page_offset}&fields=PersonId,PersonNumber,DisplayName,WorkEmailAddress via parent scripts/contact_search.py | PersonId, PersonNumber, DisplayName, WorkEmailAddress | Show up to 10 accessible matches in server order; require explicit choice. Offer Next 10 using returned nextOffset only when hasMore=true; new search resets offset. | contactPersonId, contactPersonDisplayName, verified person number and email | Zero permits correction or Skip; many requires selection; never select automatically |
| inspect_existing_training_suppliers | Before proposing creation and after every Data Loader create attempt | Exact requested supplier name; loader-returned resource ID or resource number when available | GET /hcmRestApi/resources/latest/learningTrainingSuppliers?onlyData=true&limit=100; follow collection paging links or offset until `hasMore=false` | TrainingSupplierResourceId, TrainingSupplierResourceNumber, supplier title, status | Before create, retain every exact case-insensitive title match after complete paging. After create, prefer one exact resource ID or resource number match and require its title to equal the approved name; use an exact-name-only result only when it is unique | Existing or created supplier ID, number, title, and status plus the sanitized Data Loader result | Pre-create zero matches continues; one or many matches requires use-existing or create-another intent. Post-create zero, many, incomplete, or identity-mismatched results are `unknown` and must not be retried automatically |
| validate_required_supplier_configuration | Set filtering or configured flexfields are enabled | Supplied Set and configured flexfield values | GET /hcmRestApi/resources/latest/hcmSetsLOV?finder=findByWord;SearchTerms={url_encoded_search_terms}&onlyData=true&limit=100&fields=SetId,SetCode,SetName,Description and GET /hcmRestApi/resources/latest/learningTrainingSuppliers/describe | SetId, SetCode, SetName, Description; resourcesDFF contexts, segments, writable attributes, and requiredness exposed by live metadata | Prefer exact SetCode or SetId; otherwise require explicit selection. Require every configured required DFF segment and validate optional retained values against live metadata | SetCode plus SetId/SetName evidence; validated context and segment values | Zero or many Set matches, inaccessible metadata, missing required segments, or invalid values block; never default COMMON or invent a context |
| validate_training_supplier_dataloader_contract | Every create or update request before source preparation and approval; never refresh after approval | learningTrainingSuppliers | Supplier `scripts/training_supplier_metadata.py` delegates to Core Data Loader sample/attribute lookup: prefix discovery, versioned business-object describe, advertised `findBusinessObjectsForFSCR`, then returned child-component, attribute, and template links | BusinessObjectId, BusObjTopDiscriminator, component discriminator, attribute names, keys, data types, requiredness, flexfield contexts/segments, and template columns | Require exact BusObjTopDiscriminator learningTrainingSuppliers and validate every proposed Excel or DAT column against current metadata; the supplier adapter exposes `collection.finders` to Core's existing reader while retaining legacy resource-level support | Supported field catalog, accepted loader columns, template, and validation evidence | No exact match, inaccessible metadata/template, malformed or failed advertised finder, or an unsupported source column blocks Data Loader preparation |
| inspect_supplier_update_target | Before update proposal and after terminal load | Supplied supplier number, ID or exact name | GET /hcmRestApi/resources/latest/learningTrainingSuppliers?limit=100&offset={offset}; page until hasMore=false, then GET returned self item link; GET /hcmRestApi/resources/latest/learningTrainingSuppliers/describe | trainingSupplierId, trainingSupplierNumber, trainingSupplierTitle, trainingSupplierDescription, contactPersonId, trainingSupplierStatus, returned Set fields; mutable attributes and item PATCH | Exactly one matching existing identity; reject missing keys and incomplete paging; compare preapproval baseline; read back the same ID and number | Bound target, current values, mutable fields and verification result | Zero blocks; multiple requires explicit selection; failed reads are unknown, never create or retry a mutation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A lookup path is `TBD` | Stop before presenting the task as executable; do not invent a service path |
| A lookup returns 401 or 403 | Classify as authentication or authorization failure, not no-match |
| A result is ambiguous | Show distinguishing values and require user selection |
| Duplicate or verification lookup | Use REST GET only; do not use the browser UI |
| Collection paging is incomplete | Stop; do not claim zero duplicates or successful verification |
| Every create request | Run validate_training_supplier_dataloader_contract and use `core.data-loader`; never offer or issue a direct REST POST |
| Data Loader contract or source is unavailable | Stop and correct the metadata, template, or source; never substitute direct REST POST or browser creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TS.RESOLVE_REFERENCES | decision | 2 | reference_lookup | resolved->TS.CHECK_DEPENDENCIES;selection_required->TS.BLOCKED;blocked->TS.BLOCKED;failure->TS.FAILED | TS.VALIDATE_INPUT | stop | Resolve create references or update target plus replacement contact; validate live mutable fields and loader contract before artifact preparation |

## Supplier discovery and empty-result handling

Use the parent `scripts/supplier_search.py` adapter for supplier listing and selection.
Its [lookup contract](../../references/supplier-discovery.md) distinguishes a list
from a nonblank keyword search and an exact number/ID lookup. This contract replaces
unfiltered scans for supplied supplier selectors in the tables above.
An empty unfiltered response is unverified, not evidence that the account has no
suppliers. Do not diagnose missing privileges from an empty HTTP 200 response.

## Supplier status maintenance

Status updates use [guarded inactivation](../../references/resource-inactivation.md).
Use trainingSupplierStatus's live `lovResourcePath` and matching describe
`rel=lov` link. If framework-9 describe exposes only childRef, use the narrow
framework-4 supplier describe projection; require matching status attribute
name/type/mutability. Decode the declared finder rather than choosing a lookup
type locally. The observed mapping uses commonLookupsLOV and
`LookupTypeFinder;LookupType=ORA_WLF_RESOURCE_STATUS`. Never infer a nested LOV
URL from childRef. Complete bounded paging; require both lifecycle codes and
registered root loader status/update-key mappings. Missing/ambiguous mappings,
unsafe destinations, denied reads and failed/incomplete LOVs remain blockers.
Unknown dependency impact produces the explicit supplier warning rather than a
mandatory-provider blocker. Retain verified unsupported usage as a blocker.
Require the bound warning, exact live load approval, root preservation readback
and an honest unverified dependency outcome in the final report.
