# Library Goal lookup and reference resolution

Applies to Performance and Development Library Goals and every selected native
HDL, FSCR HDL, or REST create/update route. This is a declared dependency-read
step of each owner's LOOKUPS node. Core retains authentication, transport,
loader/schema discovery and approval ownership. No dependency maintenance is
permitted by this contract.

## Fields and sources

| Input field (code or exact meaning) | Read source |
| --- | --- |
| PerfCategoryCode | commonLookups/HRG_PERF_GOAL_CATEGORY (Performance) |
| DevCategoryCode | commonLookups/HRG_DEV_GOAL_CATEGORY (Development) |
| GoalSubTypeCode | commonLookups/HRG_SUB_TYPE_CODE (Performance) |
| LevelCode | commonLookups/HRG_GOAL_MEASUREMENT_LEVEL |
| PriorityCode | commonLookups/HRG_PRIORITY |
| TypeCode | commonLookups/HRG_GOAL_TYPE; must match owner variant |
| TaskTypeCode | commonLookups/HRG_GOAL_TASK_TYPE |
| UomCode | commonLookups/HRG_GOAL_QUANTITATIVE_UOM |
| BusinessUnitId / BusinessUnitName | hcmBusinessUnitsLOV |
| DepartmentId / DepartmentName | departmentsLov |
| LegalEmployerId / LegalEmployerName | legalEmployersLov |
| JobFamilyId / JobFamilyName | jobFamiliesLov |
| JobId / JobName | jobsLov |
| PositionId / PositionName | positionsLov |
| Target Outcome TypeId / TypeName | targetOutcomeSubscriptionsLOV, FindBySourceId;SourceId=119 |
| Target Outcome TypeItemId / TypeItemName | contentItemsLov, findByWord, scoped by selected type and value set |
| RelationshipCode, Language, target/measurement criteria, content supplier, DFF segments | Owning current metadata must supply an enum, lookup type or LOV binding; no guessed lookup types |
| StatusCode, Visible | Declared lifecycle/audience mappings (I/A and ALL); no generic LOV call |
| SourceSystemOwner | Native adapter HRC_SOURCE_SYSTEM_OWNER validation and existing source-system policy |

Only resolve supplied fields, metadata-required fields and declared defaults.
Scope IDs are optional; omission never requests the administrator's scope.
Native date, numeric and string serialization remains in the native generator.
Children use their own current writable metadata and supported route. No generic
category-to-ItemText mapping is inferred: absent native mappings produce a
capability blocker, and transport selection follows mutation-routing.md.

## Execution and evidence

1. Pass current allowed task control, configured environment, read privileges,
   confirmed business input and the current resource root through the owning
   workflow. Never copy a captured tenant revision or credentials into input.
2. Use `scripts/library_goal_reference_handoff.py:prepare` with a Core-backed
   GET callback for FSCR HDL/REST; native `library_goal_hdl_resolver.read_live_evidence`
   invokes the same resolver. A fresh `ReferenceReader` is required on every
   validation pass. Bind `run_id` to `workerJourneyId:configuration_plan_fingerprint`.
3. `library_goal_references.py` reads current common lookup parent and all child
   code pages. It checks enabled/effective codes and unique normalized meanings.
   Supplied codes and IDs are validated too. A disabled code cannot fall through
   to another code's meaning. LOV reads first validate describe metadata, then
   complete all pages and require a unique exact name/ID and active record.
4. Trusted owner metadata supplies `field_contracts` for additional reference
   fields, with `kind=lookup`, `kind=lov` or `kind=enum`. Never accept these
   bindings from a requirements document. Unbound reference fields fail closed.
   Missing/ambiguous/inactive records, unsupported metadata, incomplete pages or
   unavailable access block preparation. Retain the field and reason in the
   redacted diagnostic; never drop it or substitute an arbitrary candidate.
5. Prepare returns canonical rows and a reference capture. Native mappings must
   come from the current full template and owner crosswalk; FSCR mappings must
   come from its registered schema. The native context exposes `referenceCapture` for the same handoff.
   Compare all supplied semantic fields from the immutable Core source after
   projecting through the verified mapping to typed values (ISO dates and numeric
   IDs), before wire serialization. Generated loader technical fields remain
   bound by the native context and Core source fingerprint, not by a lookup. Writable-field/schema validation remains mandatory.
   The native resolver also populates `resolvedReferences[GoalName][field]`,
   including DepartmentId, fixing the missing native scope evidence.
6. Loader preconditions require `referenceCapture`, `capturedLibraryRows`, the
   immutable source fingerprint and active Run Book ID. REST preview preconditions
   require `referenceCapture` and compare it directly with outgoing payloads.
   Use the existing guarded approval/executor. Their refresh callback must rerun
   `prepare`/native live evidence, target reads and metadata checks; loading saved
   evidence or merely renewing a timestamp is forbidden. Any changed resolution,
   mapping, payload, run or environment invalidates approval before submission.
7. Verify stored codes and IDs after successful execution using the owning
   readback rules. Lookup success does not complete an implementation task.

## Conditional current assignment reference

`goal_assignment_references.py` is the declared read adapter when the source
explicitly requests a logged-in person's assignment-derived scope. `assignment_scopes`
(or native request `assignmentScopes`) maps row indexes to requested canonical
scope fields. No selections means no person/assignment call.

Resolve the caller using `workerAssignmentsLOV?finder=findMyAssignments` and the
existing active-primary identity guard. Validate current `employmentAssignments`
metadata and query both `AssignmentId` and `PersonId`; include required selected
foreign keys and child LOVs. Validate the unique returned assignment identity.
A child LOV item is only a choice until its ID matches the selected parent key.
JobFamilyId comes from the matched selected job; legal employer is additionally
validated against legalEmployersLov. Missing selected keys, incomplete child
collections or null references block rather than guess. Standalone scope names
always use their own LOV, and conflict with assignment-derived selection blocks.
Do not persist person/assignment data in project artifacts.

## Fresh runs and discard

There is no persistent business lookup cache in this resolver. A new run must
repeat source intake, metadata, all applicable lookups, duplicate/target reads,
capability selection and approval. Prior run captures cannot validate against a
new run ID. Retired-run evidence remains audit-only. Authentication token reuse
is separate from business-data freshness.

## Native alias normalization (audit correction)

The live native adapter reads the full template before resolving values. It
normalizes supported semantic names, physical fields and labels through the
existing catalog/crosswalk, then resolves codes and IDs. The original input
fingerprint is retained separately; the generated native values and reference
capture use the same canonical rows. Duplicate and ambiguous aliases still
block. This ordering applies to both Library Goal variants and does not alter
FSCR/REST mappings or native serialization/default rules.
