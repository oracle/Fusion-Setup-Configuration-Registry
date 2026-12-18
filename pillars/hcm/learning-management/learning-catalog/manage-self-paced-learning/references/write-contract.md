# Self-Paced parent write contract

Read for parent POST/PATCH preparation. This narrow assisted preapproval check
does not replace core loader validation or existing task preflight, Objective/
Ideal Learner capability, lifecycle, provider restrictions, content or access
checks. It adds no mutation route and does not authenticate metadata evidence.

## Mapping and date policy

Generic `description` maps to `learningItemLongDescription` unchanged. Explicit
long/short values remain independent; absent means omit, never clear. Empty,
whitespace-only and null description inputs block. Conflicting long-description
aliases block rather than selecting one. Do not generate a writable
`learningItemDescription` column: it is the derived plain readback. If the user
explicitly supplies that technical field, explain derivation and capture their
agreement to remap that exact text; an approval to execute alone is not that
agreement. Keep consent evidence in project/task context, not in Fusion columns.

For parent PATCH, `effective_instruction()` defaults absent/current intent to
`RangeMode=UPDATE`, previewed as **Effective on Fusion's current date when
processed**. Normalize “today” to `current` without consulting the laptop clock.
An explicit ISO calendar date uses `RangeMode=UPDATE;RangeStartDate=YYYY-MM-DD`.
Do not add end dates, span, correction mode, literal sysdate, or effective-date
body attributes. Publication dates have separate semantics. POST has no
`effectiveOf`. Ambiguous dates/timezone requests require clarification.

## Current captured-input validation

Use `self_paced_load_session.validate_captured(request, evidence, core_event)` for
new sessions. It consumes Core’s exact records/nativeSources and checks complete
headers and parent/content values against current request, metadata and owner
findings. `catalog_preflight.assess(..., stage="final", spl_event=core_event)`
uses the same check without requiring an archive that Core has not created.
No serialization or approval is performed by this validator.

## Historical archive checker interface

From this skill folder run:

```text
python -B scripts/validate_write_contract.py INPUT.json --artifact FINAL.zip
```

DAT is also accepted. Files are read only; no network, output-file, approval or
upload operations occur. The agent may use `description_values()` and
`effective_instruction()` to prepare values, then must validate the immutable
artifact, not just the intended payload. Preparation helpers never alter input.

Input example (synthetic; replace metadata with current owner-read evidence):

```json
{
  "environment": "synthetic-target",
  "artifactSha256": "<sha256-of-final-bytes>",
  "loaderContract": {
    "environment": "synthetic-target",
    "businessObject": "learningSelfPacedItems",
    "evidenceRef": "<current-owner-read-evidence>",
    "checkedAt": "2026-09-28T10:00:00Z",
    "expiresAt": "2026-09-28T10:15:00Z",
    "operations": ["POST", "PATCH"],
    "attributes": ["learningItemNumber", "learningItemLongDescription", "effectiveOf", "RestAction"],
    "restAttributes": {
      "learningItemLongDescription": {
        "type": "string", "updatable": true, "allowChanges": "always"
      }
    }
  },
  "rows": [{
    "rowId": "example-1",
    "identity": {"learningItemNumber": "EXAMPLE-SP-01"},
    "descriptionIntent": {"description": "An example description."},
    "effectiveDateIntent": "current",
    "payload": {
      "learningItemNumber": "EXAMPLE-SP-01",
      "learningItemLongDescription": "An example description.",
      "effectiveOf": "RangeMode=UPDATE",
      "RestAction": "PATCH"
    }
  }]
}
```

Derive `operations` from current supported action metadata (Create -> POST,
update -> PATCH), `attributes` from the root UCM template and registration,
and `restAttributes` from complete current root Describe observations. Copy
explicit `creatable`, `updatable`, `allowChanges`, `type`, `maxLength`/`precision`
when supplied; normalize any positive registered DataLength to `loaderLength`.
Unknown/contradictory metadata blocks at the existing owner before invoking this
checker. Absence of a CLOB length is not permission to invent or truncate one.
Use the existing evidence envelope's target and checked/expiry times; do not
renew stale evidence or fabricate flags to make validation pass.

Each row carries exact identity (number, retained import key for qualified v7 generated creates, or resolved ID for PATCH), normalized
description intent, and the complete expected root payload with string values.
Intent accepts only `description`, `learningItemLongDescription`,
`learningItemShortDescription`, and `learningItemDescription`. For explicit
plain-field input only, add `plainDescriptionRemap` with `value` equal to its
exact text and `evidenceRef` pointing to actual user agreement. Matching aliases
are allowed; differing aliases fail. Missing descriptionIntent means no
description columns are allowed. POST additionally requires the create evidence below; all other normal creation
creation checks remain at their existing owners.

The checker inspects every parent row in the actual artifact; include every
parent in `rows`. Extra/missing/changed rows, duplicate identities, unmapped
fields, hash mismatches, plain-description columns, and child item-description
columns block. It accepts unique DAT-only ZIP members without a Learning
byte ceiling; Core Data Loader handles its own validation. It rejects
DELETE/SET directives; those operations retain their own routes. Other child
fields remain the shared loader's concern.
All remaining fields, including Objective/Ideal Learner, retain existing checks.

Exit 0 and `ELIGIBLE_FOR_FURTHER_VALIDATION` mean these checks passed only.
Output includes artifact digest, row findings, date preview and qualification
warnings; `authorizesExecution` is always false. Record input/artifact findings
under SPL.VALIDATE_INPUT, metadata findings under SPL.CHECK_DEPENDENCIES, and
the final checker result under SPL.ENFORCE_DESIGN in Task Hook ruleResults.
Require all existing gates before approval; a graph marked ready is not evidence
the checks ran. Bind the result and input to the exact artifact and existing
approval. No postapproval revalidation of unchanged loads or automatic retries.
This is an assisted task integration, not a new core loader hook.

## Parent create requirements (version 1.5.3)

For historical archive-bound workflows this was a mandatory assisted check before Task Hook approval, not
an automatic shared-loader hook. Catalog readiness cannot substitute for its
passing result on the final bytes. Keep the existing CLI and output contract.
Explicit-number POST requires nonblank `learningItemNumber`, `learningItemTitle`,
`learningItemType`, `learningItemVisibility` and explicit `learningItemStatus=ORA_DRAFT`, plus every current root loader
attribute marked `ORA_W` or `For new records`. Missing/blank actual artifact
values and expected payload values block, with the affected field named.
Qualified v7 generated-number POST omits `learningItemNumber` from both parent
and content values and payloads, retaining the shared import key. Ordinary
creates include only populated fields in template order. They use current
[deployed metadata and identity checks](generated-numbering.md); source review
and prior successful uploads are not gates. A loader
or REST mandatory-number declaration is interpreted under the precise v7
server-generation exceptions in generated-numbering.md. ORA_W still requires
an actual create value. Older v5 evidence cannot authorize generated numbering.
PATCH inputs do not need the additional create evidence and may remain sparse.

Add `loaderContract.loaderAttributeDetails`: the complete root registration's
attribute-detail list, retaining `AttributeName`, `MandatoryStatusCode` and/or
`MandatoryStatus` exactly as observed. It must cover every root template column
in `loaderContract.attributes`. Unregistered unused template-only columns are
retained in the full registration audit but excluded from this executable field
list and populated DAT headers; supplied unmapped fields still block. Duplicate entries, missing status information,
contradictory create flags or required fields absent from the template block.
For example, a create-required attribute is represented as:

```json
{"AttributeName": "learningItemType", "MandatoryStatusCode": "ORA_W", "MandatoryStatus": "For new records"}
```

These details inherit the existing loader contract's target, source reference
and checked/expiry times; do not rebuild timestamps around old evidence.
REST Describe `mandatory:false` does not override loader create-required
metadata. Do not blanket-require `ORA_Y` fields: server-generated identifiers
and timestamps retain their existing treatment. Other business requirements
and access, content and DFF checks continue at their existing owners.

For each POST row, retain `learningItemTypeIntent` as the requested parent code
or exact meaning. Resolve it through `resolve_self_paced_parent_type` using the
root field's current advertised LOV and, when needed, the existing Apps Common
lookup owner. Read complete results; retain exactly one enabled, effective
match. Preserve the explicit parent format; clarify ambiguous intent. A Web URL
or a child `content.type` code does not select a parent learning subtype.

Normalize the advertised parent lookup type into
`loaderContract.restAttributes.learningItemType.lookupType`, alongside the
existing REST attribute observations. Never hard-code the lookup type or copy
the child lookup. Add this row-bound resolution (all values below are synthetic):

```json
{
  "learningItemTypeIntent": "Article",
  "learningItemTypeResolution": {
    "code": "TARGET_ARTICLE",
    "evidenceRef": "<existing-owner-parent-lookup-evidence>",
    "environment": "synthetic-target",
    "businessObject": "learningSelfPacedItems",
    "rowId": "example-1",
    "learningItemNumber": "EXAMPLE-SP-01",
    "lookupType": "TARGET_PARENT_TYPES",
    "checkedAt": "2026-09-28T10:00:00Z",
    "expiresAt": "2026-09-28T10:15:00Z",
    "validOn": "2026-09-28",
    "matches": [{
      "LookupCode": "TARGET_ARTICLE",
      "Meaning": "Article",
      "EnabledFlag": "Y",
      "StartDateActive": null,
      "EndDateActive": null
    }]
  }
}
```

`validOn` is the target's current calendar date observed by the lookup owner,
not an independently chosen backdate. It must agree within one calendar day
with the checked timestamp to accommodate target time zones. Dates use ISO
YYYY-MM-DD, inclusive boundaries; null means the owner confirmed no boundary.
Missing enabled/effective information is unresolved, not evidence of validity.
Require timezone-aware current evidence with at most a 15-minute lifetime,
matching target, root object, row, item number, parent lookup and intent. A
missing/expired/wrong-target observation, nonunique match, disabled code or
out-of-period match blocks. An attributed evidence reference is not independent
authentication: the existing owner must establish its provenance, current
principal and operation scope; this offline checker does not fetch or certify
caller-supplied evidence.

Serialize the resolved code into root `learningItemType` before preparing the
immutable DAT/ZIP. The checker compares that value with the resolution and the
actual parent record, independently of child content validation. Never silently
repair an artifact or default the type. Rebuild and revalidate changed artifacts
before the existing single approval; do not add postapproval live checks to an
unchanged load.

Record row/artifact errors under SPL.VALIDATE_INPUT, metadata/lookup evidence
errors under SPL.CHECK_DEPENDENCIES, and the complete passing checker result,
input and artifact reference under SPL.ENFORCE_DESIGN. An absent or blocked
checker result prevents approval even when catalog preflight is ready. This
check introduces no upload, approval, automatic retry or new REST route.

## Evidence and verification limits

Read-only source review in ADE view gparuchu_bronze1, under hcmLearn:

- `LearnerRestAM_DigitalLearningVOResources.xml:14` enables date-effective range validation.
- `PatchSelfPacedItemsTechTest.xml:12-18` sends Effective-Of RangeMode=UPDATE with a long-description PATCH.
- `DigitalLearningVORowImpl.java:4884-4894` routes long description into DescriptionLong.
- `LearnLearningItemTranslationDEOImpl.java:382-412` strips HTML and sets plain Description; short description has a separate setter.

Controlled test on 2026-09-28: request **21154** failed without effectiveOf;
request **21181** succeeded with RangeMode=UPDATE (1 loaded, 0 failed, no errors).
Long and plain descriptions matched the submitted plain text; omitted short
description remained null. Title, URL, visibility, effort, profile, content and
Draft status stayed unchanged; modification timestamp changed as expected.

This certifies the tested pod's current-date PATCH case only. Source version is
not proof of deployed build equivalence. Description POST, explicit-date PATCH,
clearing and lifecycle operations were not tested by that experiment. Qualify
create/explicit-date results accordingly; do not infer stored date boundaries.
For declared post-load verification, check terminal errors and exact parent/
content readback. Compare long and explicit short text exactly; assess derived
plain text separately (HTML stripping can make it different). Report omitted
short-field behavior and unexpected changes against baseline. Never repair
automatically. A separate approved Draft-create acceptance test is recommended.

## Registration boundary follow-up

See [date-effective loader evidence](../../references/date-effective-loader-boundary.md).
The REST `Effective-Of: RangeMode=UPDATE` contract is distinct from registration
support for loader `effectiveOf`. Require current registered attributes and
template columns before preparing a PATCH; historical successes do not establish
capability on a different registration.

The current bounded workflow also requires [SPL state and verification](state-and-verification.md). Omitted or Active create status blocks in both intent and final bytes. Activation uses a separately prepared and approved PATCH.
