# Manage Instructors Reference Lookups

Optional VILT associations use the separate
[VILT lookup contract](../references/instructor-vilt.md): learningProviders
with complete bounded reads and ORA_VILT category, the selected enabled provider's
advertised providerAccounts child, then the selected instructor's advertised
learningVirtualClassrooms child. Request only declared non-secret fields and
retain target/principal/provider-bound explicit selections. Resolve both choices
again before preview. These reads do not configure providers or approve a load.

For `operation=update`, first follow the [Instructor maintenance extension](../../references/instructor-maintenance.md). The creation rules below apply only to creation. Updates bind one existing instructor and retained person, preserve Set/DFF values, validate only requested supported changes and never apply the creation duplicate exclusion.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_instructor_person | A supported identifier or partial-name search is supplied | Explicit user name/number/ID or version-bound selected PersonId | GET /hcmRestApi/resources/11.13.18.05/workersLov using the finder contract below through core.fusion-api.rest-api-client | PersonId, DisplayName, PersonNumber, DepartmentName, LocationName, JobName, BusinessUnitName, AssignmentStatusType | Complete exact literal match on supplied field; partial search requires explicit selection then fresh ID resolution | personId and accessible verified identity/assignment fields | Zero means no accessible match; many or partial blocks; never auto-select even one partial-name candidate |
| resolve_instructor_supplier | Optional supplier retained | Exact supplier ID, number or full title | GET /hcmRestApi/resources/11.13.18.05/learningTrainingSuppliers with onlyData=true through shared REST client | trainingSupplierId, trainingSupplierNumber, trainingSupplierTitle, trainingSupplierStatus | Complete bounded collection; exact unique match and ORA_ACTIVE | trainingSupplierId plus display/status and target-bound lookup evidence | Incomplete, zero, ambiguous or inactive blocks; user may explicitly Skip |
| inspect_existing_instructor | Person resolves uniquely or explicit later readback is requested | Resolved PersonId | GET /hcmRestApi/resources/11.13.18.05/learningInstructors with q=personId=<digit-string>, onlyData=true through core.fusion-api.rest-api-client | Root response including personId, instructorId, instructorNumber, instructorStatus and trainingSupplierId when present | Complete collection; zero matches required before create, exactly one matching person required for readback | Existing/generated instructor identity and observed values; missing fields stay unknown | Existing blocks create; incomplete cannot prove absence; readback zero/many stays unverified |
| validate_required_instructor_configuration | Before every root-only create | setFiltering=inspect; no supplied DFF values | GET /fscmRestApi/resources/11.13.18.05/profileOptions/ORA_WLF_LEARN_FILTER_BY_SET_MAPPING; on successful matching definition GET /fscmRestApi/resources/11.13.18.05/profileValues with the fixed ProfileOptionNameFinder; then GET /hcmRestApi/resources/11.13.18.05/learningInstructors/describe through core.fusion-api.rest-api-client using instructor_workflow.py validate-configuration | Exact definition HTTP status or unique complete current-session effective value plus resourcesDFF metadata | Exact definition 404 or effective N disables filtering; retain evidence and notice. Effective Y requires an accessible Set and mapping. Independently reject required, unknown, defaulted, non-global or incomplete DFF metadata | Current target/scope fingerprints, Set evidence and omission decision; dffInputRequired=false | Missing, ambiguous or denied Set reads remain unresolved. Enabled Set and supplied DFF values require supported mappings; legacy deferral is rejected |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A create-graph lookup path is TBD | Stop before presenting creation as executable; independent discovery still requires its own declared read readiness |
| A lookup returns 401 or 403 | Classify as authentication or authorization failure, not no-match |
| A person match is ambiguous | Show distinguishing person values and require user selection |

## Source-backed person query

Redwood instructor-details-page.js:31-47 and fetchWorkerLOVActionChain.js:22-43
under the Learning Administration UI (full paths in ../references/person-resolution.md)
declare findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,
AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,
FilterAttributes=DisplayName PersonNumber DepartmentName. Append SearchTerms for
names/numbers; selected exact IDs use q=PersonId=<digit-string> with the same finder.
Use fields listed above, onlyData=true and REST-Framework-Version=9. No email
contract is enabled. GET workersLov/describe and learningInstructors/describe are
metadata-only checks through the same shared client. The separately requested
instructor prerequisite-inspection route in ../references/prerequisite-inspection.md
has its own metadata-only readiness. Explicit person discovery and duplicate checks
use the independent read readiness in ../references/person-resolution.md; they do
not evaluate or satisfy the create Task Nodes. Post-create readback retains graph readiness.
Source-backed declarations are not proof of deployed metadata or target behavior.

Bound pagination to 100/page, 20 pages, 120 seconds; loops/errors/limits remain
partial. Do not follow response URLs. Exact matching is literal. Finder searches
department and number too, so partial results are candidates, not name matches.
Only ACTIVE person assignments resolve. Optional supplier input uses complete bounded collection reads and exact matching; supplier status must be ORA_ACTIVE. Ambiguous titles require refinement to an exact ID or number; never auto-select. Configuration validation is limited to explicit
verified disabled Set filtering and optional global DFF fields without an advertised context default.
See ../references/prerequisite-inspection.md. A planned graph is not a successful
configuration check; execute the resolver for the current target and proposal.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IN.RESOLVE_REFERENCES | decision | 2 | reference_lookup | resolved->IN.CHECK_DEPENDENCIES;selection_required->IN.BLOCKED;duplicate->IN.BLOCKED;blocked->IN.BLOCKED;failure->IN.FAILED | IN.VALIDATE_INPUT | stop | Meeting-template child: bind exact instructor/person/account/username and current validation choices, reject duplicate template IDs. VILT child add/update: verify exact instructor/person, read configured enabled provider and dependent Active account, refresh explicit choices and current associations; existing parent is not a creation duplicate. Root create: resolve person, duplicates, supplier and configuration. Root update: select an Active instructor, verify retained person, changed Active supplier and Status LOV; preserve Set/DFF |

## Update resolver contracts

- Default Active directory: fixed GET `/hcmRestApi/resources/11.13.18.05/learningInstructors`
  using `Services.browse_active`, complete bounded existing-resource collection
  reads and the exact fields in the maintenance reference. Filter Active status
  and literal name/number text locally; return at most 10 version-bound choices.
  Use this bounded choice list for a supplied search or an explicitly requested
  browse. A general update without a target asks for the missing instructor;
  an explicit list-all request uses the parent packaged Excel update workflow.
  It never uses workersLov as its candidate source. `selected_active_snapshot`
  validates explicit choice, fresh identity/status and linked-person visibility.
  Errors/limits are not zero matches; use exact instructor number if bounded
  directory discovery cannot finish. No direct write or create fallback exists.


- Existing target: `GET /hcmRestApi/resources/11.13.18.05/learningInstructors`
  with `finder=findByInstructorNumber;instructorNumber=<selected number>` or
  the existing `q=personId=<verified digits>` query, then GET its server self link.
- Snapshot DFF: GET the selected item's advertised resourcesDFF child link;
  preserve the observed values and independently compare them after the update.
- Retained person visibility: retain the `PublicPerson` security finder and exact
  `PersonId` check. For an explicit inactivation intent, omit the assignment-status
  finder parameter and require unique visibility. Reactivation still requires an
  `ACTIVE` worker assignment. Inactivation does not authorize employment changes.
- Supplier replacement: use the existing supplier resolver above; complete bounded
  reads, exact number/ID/title selection, Active status and stable key readback.
- Status: GET `/fscmRestApi/resources/11.13.18.05/commonLookupsLOV` with
  `finder=LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS`. Only currently returned status codes may enable transitions. Inactivation also
  requires [the shared capability and warning gate](../../references/resource-inactivation.md);
  unknown dependency impact requires the explicit warning and exact approval for Fusion validation.
  Verified unsupported usage remains blocked. Preserve VILT associations and do not run employment processes.
- Current writable fields: GET the exact instructor describe and validate only
  changed fields. Validate registered learningInstructors columns and UCM template
  through core Data Loader with no attribute-schema fallback. Metadata alone
  never authorizes a write or proves successful integration.

All update lookups use core clients with the pinned environment and login,
100/page, 20 pages and 120-second bounds. Partial/errors are not empty results.

## Supplier discovery and empty-result handling

Use the parent `scripts/supplier_search.py` adapter for supplier listing and selection.
Its [lookup contract](../../references/supplier-discovery.md) distinguishes a list
from a nonblank keyword search and an exact number/ID lookup. This contract replaces
unfiltered scans for supplied supplier selectors in the tables above.
An empty unfiltered response is unverified, not evidence that the account has no
suppliers. Do not diagnose missing privileges from an empty HTTP 200 response.

## Optional meeting-template child

Resolve the exact existing instructor and person, enabled provider, Active account and saved VILT association. Bind retained template choices to the current provider-validation plan and reject changed or expired choices. Never infer a template ID from its name. See [Instructor VILT](../references/instructor-vilt.md#optional-meeting-template-association).
