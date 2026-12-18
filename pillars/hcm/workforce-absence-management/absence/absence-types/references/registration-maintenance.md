# Absence Types registration maintenance

Use only when the requester explicitly asks to diagnose, restore, stage, or
publish the registered Data Loader business object whose exact discriminator is
`absenceTypes`. This is separate from normal Absence Type business-data loads.
It changes registration metadata, not Absence Type setup records.

## Select one operation

- `capture-registration`: read the current Fusion registration and complete
  registration-management source without saving or publishing.
- `stage-source-only`: capture and validate the complete source, prepare an
  immutable candidate and exact diff, obtain fresh approval, save the approved
  configuration in the authenticated registration application, generate and
  verify its JSON, and stop without publishing to Fusion.
- `publish-registration`: publish one complete immutable registration only
  after a separate exact-payload approval, then verify the live hierarchy and
  generated template.

Approval to capture, stage, save, or generate JSON never authorizes
publication. A successful registration-application save does not mean the
Fusion registration has been restored. If the requester says they will
publish, stop after the verified save and report only that the source is
staged. Say it is ready for publication only when publication compatibility is
proved or a separately validated environment-bound publication artifact is
ready; otherwise report the publication blocker.

## Required context and preflight

Require an existing project, active Run Book, exact configured Fusion origin,
the diagnosed registration failure, and the selected operation. A
`capture-registration` operation produces the current complete registration
source; `stage-source-only` and `publish-registration` require that complete
source and its provenance as input. Read `core.fusion-api.rest-api-client` and
its standard Fusion REST reference before Fusion calls. Use its configured
OAuth service unchanged and never implement task-local HTTP or accept
credentials pasted in chat. The Redwood business-page profile prerequisite is
not applicable to registration capture, staging, or publication.

Record the selected operation under the owning skill's project artifact path.
Persist the exact non-secret execution candidate, semantic diff, SHA-256 of
those exact execution bytes, source fingerprints, approval state, result,
verification, run record, and token usage. If a report requires redaction,
store a separately labelled redacted copy with its own hash; never substitute
redacted bytes for the approved execution artifact. Keep secrets and
token-cache content out of artifacts. Preserve unrelated repository and
registration changes.

Before any side effect, validate the exact environment, source provenance,
privileges, current IDs, all components, complete payload shape, destination
paths, approval requirement, and expected template-generation side effects.
Fail closed on drift, incomplete source, ambiguous identity, hidden overwrite
risk, or an unsafe path.

## Declared read-only steps

Use `REST-Framework-Version: 9` for every Fusion request.

1. GET
   `/hcmRestApi/resources/11.13.18.05/dataLoaderBusinessObjects/describe`.
   Verify that the deployed `registerBusinessObject` action accepts the
   `jsonPayload` parameter and advertises
   `application/vnd.oracle.adf.action+json`. Advertisement does not prove write
   privilege or correct deployed behavior.
2. Resolve exactly one live root whose `BusObjFileDiscriminator` is
   `absenceTypes`. Read its item, complete paginated child collection, every
   component and required attribute collection, and the current UCM template.
   Preserve numeric identifiers as strings.
3. Read the complete current source and generated JSON from the existing
   authenticated registration-management application. Prefer a purpose-built
   connector. If none exists, use the installed browser capability for visible
   read-only inspection and export. During capture, do not save, publish, run
   SQL, alter application code, or treat historical source as current.
4. Require the full root and child registration rows plus every attribute row,
   exclusion, REST setting, translation, key definition, override, and URL.
   A UCM DAT, attribute workbook, REST-derived contract, screenshot, summary,
   or previously observed network request is not a complete publication source.
5. Compare the generated source IDs and parent IDs with live target IDs. Record
   whether discriminator-based remapping is required and whether the target's
   deployed publication path has proved that remapping. An indexed source file
   is not proof of the deployed runtime revision.

Stop when the complete current source cannot be established. Do not reconstruct
hidden registration fields from the UCM template or a partial REST response.

## Hierarchy invariant

Require exactly this ten-component graph:

```text
absenceTypes
|-- absenceTypeDDFs
|-- absenceTypeDFFs
|-- absenceTypeRegions
|   `-- absenceTypeRegionUsages
|       `-- absenceUsageRules
|-- certifications
|-- events
|-- plans
`-- reasons
```

Every child must have the exact `ParentBusObjFileDiscriminator` shown by the
graph. Match source and target components by discriminator, not array position.
Resolve target-native numeric IDs only from fresh target reads. Never save
environment-specific target IDs into the canonical APEX registration source.
When source and target IDs differ and remapping is not deployed or proven, a
canonical APEX save is not publish-ready: prepare a separate, immutable,
environment-bound publication artifact or stop. A previously observed failed
remap is a blocker until the deployed path is corrected or the environment-
bound artifact is independently validated. Never disguise a target-only
workaround as a reusable source repair.

## Complete immutable candidate

Preserve every root and child field, REST context and version, supported
operations, translations, `ParentId`, `ParentUserKeys`, exclusion flags,
metadata overrides, URLs, and attribute row. Never publish a partial hierarchy
or a child-only repair.

Produce before any save or publication:

- the complete immutable JSON candidate;
- a semantic before/after diff;
- SHA-256 of the exact candidate bytes;
- environment, selected operation, endpoint or APEX action, and source
  fingerprints;
- a complete rollback snapshot with the same provenance requirements;
- the expected generated-template effect and verification gates.

A changed baseline, candidate, target, operation, or source fingerprint
invalidates approval and requires a new preview.

## Stage A — original-state restoration

Use Stage A only when the requester explicitly wants the prior registration
restored before another change.

1. Establish the original `MapEventTypeCode` exclusion values from complete
   source or authoritative history. Its absence from an old UCM template proves
   DAT omission only; it does not establish every original exclusion flag.
2. Preserve all unrelated source values. Change only the reviewed restoration
   fields and, in a separate target-only publication artifact when required,
   the target-native BO and parent identities. Retain every parent file
   discriminator.
3. Present the exact environment, `stage-source-only` operation, full candidate
   link and hash, semantic diff, and the statement that Fusion publication is
   excluded. Obtain fresh approval immediately before the APEX save.
4. On the current APEX page, click **Generate JSON Script** exactly once. That
   action performs the single `JSON_SCRIPT` save and returns the generated JSON;
   do not click **Save** first. Treat any changed page behavior as drift and
   stop. Do not retry automatically. Capture the response and complete
   generated JSON.
5. Verify the generated JSON contains exactly the ten discriminators and all
   nine parent relationships. Verify the Stage-A field exclusion and no
   unrelated change.
6. Confirm that no Fusion publication occurred. Report `Stage 1 source is
   staged and ready for you to publish` only when publication compatibility is
   proved or a separately validated environment-bound publication artifact is
   ready. Suppress that phrase and report a blocker when remapping is unresolved
   or known to have failed. Never report the target as restored after a save.

Stage B is prohibited until the requester publishes Stage A and a fresh live
read proves nine of nine parents, ten of ten DAT sections, ten of ten workbook
sheets, and the expected Stage-A `MapEventTypeCode` state.

## Stage B — minimal field modification

Start only from the verified published Stage-A baseline. Clone its complete
source and change only the confirmed `MapEventTypeCode` inclusion flags. Do not
alter IDs, parent IDs, parent discriminators, `ParentId`, `ParentUserKeys`,
children, keys, operations, REST settings, URLs, translations, or another
attribute. `ChildEventTypeCode` remains a separate field and is never an alias.

Produce a new complete candidate, semantic diff, SHA-256, and rollback snapshot.
Obtain new approval for the selected save or publication operation. Stage-A
approval cannot authorize Stage B.

## Save-only execution

Immediately before an APEX save, recheck the captured source fingerprints and
candidate hash. Use only the authenticated registration editor selected during
preflight. On the current page, the approved save-and-generate action is one
click on **Generate JSON Script**, which performs one `JSON_SCRIPT` save; do not
also click **Save**. Never click Publish, remove the registered BO, change the
target environment, or run an unreviewed generated script. An uncertain save
result is reconciled through read-only inspection and is not automatically
retried.

Persist a redacted save result and regenerated JSON. Verify all ten rows, all
nine parent relationships, the approved field delta, and absence of unrelated
drift. If a target-specific publication artifact is required, keep it separate
from the canonical registration and bind it to the exact environment.

## Publication execution

Publication is a separate operation and requires fresh approval immediately
before the mutation. Present the exact environment, endpoint, complete payload
link and hash, semantic diff, rollback snapshot, and any unresolved deployment
compatibility. Approval of the plan, APEX save, business-field change, or a
different payload is not publication approval.

After approval, recheck baseline fingerprints and hash. Use one shared-client
POST to:

```text
/hcmRestApi/resources/11.13.18.05/dataLoaderBusinessObjects/action/registerBusinessObject
```

Use `Content-Type: application/vnd.oracle.adf.action+json`,
`REST-Framework-Version: 9`, and body
`{"jsonPayload": <complete-registration>}`. Pin the access token in memory so
the write cannot be automatically replayed after authentication failure. Never
put the token in arguments, logs, or artifacts. Never retry a publication after
an uncertain result.

## Verification and return to business-data work

After publication, re-read the live root and every component immediately, then
wait for one fresh generated UCM template with bounded read-only polling. Require:

- nine of nine exact parent relationships;
- ten of ten DAT sections and workbook sheets;
- stable component identities and no unrelated field drift;
- for Stage A, the confirmed original `MapEventTypeCode` state;
- for Stage B, `MapEventTypeCode` present as an optional String and
  `ChildEventTypeCode` still separate.

A completed save, publication response, ESS request, or template-generation
request alone is not acceptance. Only after Stage B passes may QA ZIP creation
or an Absence Type business-data test resume.

## Failures and recovery

Classify input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process timeout, process failure, artifact
persistence, and approval blockers. Read-only authentication may refresh once.
APEX saves and live publications are never automatically retried. On an
ambiguous write, reconcile read-only and stop. A rollback is a separate complete
registration publication with its own immutable candidate and fresh approval;
never auto-rollback or delete the registered BO.
