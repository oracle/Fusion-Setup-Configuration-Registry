# Manage Party Tax Profiles — Error Handling

<!-- fscr-supported-operations: create -->

## Error Situations

| Situation | What Should Happen |
|---|---|
| Unsupported party type or operation | Reject before candidate construction. BU/LE FSM and THIRD_PARTY/SITE REST creates are in scope; other types and lifecycle actions are not. |
| Business Unit missing | Report: Business Unit `{BuName}` for enterprise `{EnterpriseId}` was not found. Import the Business Unit before creating its Party Tax Profile. The Party Tax Profile row was skipped; no profile was created. |
| Legal Entity resolver returns no row | Notify **Not created — skipped**: Fusion could not resolve `{LegalEntityIdentifier}` during import. Compare same-target existence evidence before recommending identity or prerequisite correction. |
| Processing error | Preserve MigratorStatus diagnostics and stop before automatic retry. |
| Template contract fails | Reject candidate before packaging; do not alter header order or field count. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Skipped missing prerequisite | Import hook cannot resolve owning party | Notify the skipped requested PTP; verify identity/environment or correct the prerequisite before a newly approved candidate. |
| Processing error | AM returns MigratorStatus processing error | Correct data/configuration before a new approved candidate. |
| Scope rejected | Party type or lifecycle operation is outside scope | Correct request or use another governed task. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXPROFILE.DONESTATIC | terminal | 5 | terminal | none | TAXPROFILE.ENFORCE_CREATE_SCOPE | stop | Selected-method static rules pass; central validation/approval still required |
| TAXPROFILE.ALREADY_EXISTS | terminal | 6 | terminal | none | TAXPROFILE.FIND_PROFILE | stop | All requested REST profiles already exist; no load |
| TAXPROFILE.SKIPPED_MISSING_PARTY | terminal | 7 | terminal | none | TAXPROFILE.CHECK_PREREQUISITE | stop | Owning party missing |
| TAXPROFILE.BLOCKED | terminal | 8 | terminal | none | none | stop | Input or design rule blocks |

Sources: SRC-CODE-BU-AMIMPL; SRC-CODE-LE-AMIMPL; SRC-CODE-TAX-FIRST-PARTY-RAPIDSTART; SRC-CODE-TAX-FIRST-PTP-QUICKSETUP.

## FSM route failures and verification

For THIRD_PARTY/SITE, follow the REST procedure instead of interpreting the FSM
registration objects as profile-create inputs. Missing input is awaiting_input;
unverified owner/site, incomplete or unauthorized GET, missing current loader
registration/template, unsupported settings or a changed archive block at their
own stage. Preserve the exact reason and required correction. A published REST
API does not prove loader availability; never offer a direct POST or UI save as
a recovery route. Duplicate errors require fresh same-owner readback, not upsert
or automatic retry. Existing profiles are skips regardless of settings changes.

After approved REST submission, inspect native Data Loader row diagnostics and
notify conclusive noncreation immediately. Report Created and verified only
after successful processing plus fresh exact REST readback bound to the request
and approved artifact. No profile after complete authorized readback is Not
created; pending, inaccessible, stale or mismatched readback is Creation
unverified. Include the party/site business number, environment, receipt/log and
next action for every requested row. An empty registration export is not PTP
absence evidence. See ../references/third-party-rest.md.

A failure or gap in required scoped export evidence, the template, resolver, validation, approval, upload, import or reconciliation is a blocker at that stage. Apply Scoped export readiness below to unrelated object failures. Report the failed stage and available process identifiers; preserve row warnings, skips and partial results. Offer correction or exact-identity selection, skipping the affected row, or stopping where applicable. Never offer UI creation or application-page Save as recovery. Import acceptance is not verified persistence: when checking results, reconcile a fresh same-task CSV export before reporting profiles created.

## Completed export with missing or unknown status

Use the shared engine's automatic ProcessLog check and `ExportDiagnostics`;
classify a server-side object failure as `process_failed`, and inconclusive
completion/package evidence as `catalog_or_metadata_mismatch`. Preserve the
reported object/message and any partial ZIP. Never infer success from a
completed flag, a detail-row success count, or a downloadable archive.

Apply [Scoped export readiness](../SKILL.md#scoped-export-readiness): a failed
Legal Entity Tax Profile object blocks creation. An absent LE CSV is accepted
through the verified zero-row creation path when its scoped log confirms no
matching profile rows and only the known empty-result column-information warning. An unrelated failure can leave a BU member eligible only
for independent scoped validation, not automatic import. A corrupt required member, header mismatch, contradictory row counts or
unresolved identity blocks its scope. A missing member alone requires the
verified zero-row evidence check rather than an automatic creation blocker. For JBO-27023, retain the wrapper error and obtain
nested row/attribute validation details; do not invent an affected party or
repair Fusion data. No automatic resubmission or alternate write route is added.

## Supplied export-pair preparation

For a supplied data/template-report pair, distinguish ZIP/CSV/HTML input defects
from task, environment, release or schema mismatches. The offline preparation
helper reports `BLOCKED` with the exact reason before publishing run inputs.
Preserve both original files. Correct a mismatched source or obtain a fresh
same-task pair; do not edit export metadata, copy an old schema fingerprint, or
relax existing concrete types/create rules to force acceptance. A report is not
current data and its `Required`/`Alternate Key` flags do not redefine task rules.
For warning/partial exports, missing selected members or absent metadata types,
use the existing scoped-readiness or verified-zero-row workflow with its export
log evidence. Never translate a preparation error into a missing LE, absent PTP,
or confirmed FSM defect. Successful preparation does not resolve a subsequent
FSM owning-party lookup discrepancy; retain the noncreation notifications below.

## EBS mapping/support findings

Report unknown/ambiguous column mappings, missing target identity, invalid setting values and unreviewed inherited-field support separately. Preserve the exact source setting/value and explain the missing rule/evidence; do not claim that file parsing or header matching proves import acceptance. For BU migration, validate values independently of create support: an invalid value and a read-only/unverified support finding may both apply. Preserve the original value in either case. Resolve support evidence first; do not offer blank/default substitution or routine omission as the solution to a supplied-value retention request. Earlier package-specific omissions do not carry forward. A later explicit user correction or scope change requires a newly validated candidate. A saved blank/NULL instead of supplied N/Y is accepted only for the fields in references/bu-le-fixed-create-flags.md; other missing/wrong values remain retention mismatches; existing profiles remain create-only skips. A log/CSV row-count mismatch is an export artifact defect, not a user source-file defect.

## Missing identity and create-if-missing disposition

Ask a targeted intake question when LegalEntityIdentifier cannot be resolved;
do not present an adapter/Fusion error for missing user input. Keep the row as
awaiting_input and resume when the identifier arrives. Do not ask again for an
explicitly supplied identifier or require a separate name for identifier-only
intake. Follow [Identity intake and create-if-missing outcomes](../SKILL.md#identity-intake-and-create-if-missing-outcomes).

A verified absent PTP is create-eligible, not an error. Only a missing owning
LE is a missing prerequisite. For a scoped zero-row result, use the checked LE preparation helper. Preserve
server warnings and raw export/log evidence. The matched template supplies
schema only. The seeded TaxQuickSetupFlag is task/UI context, not grounds for
blocking this create case. An unresolved scope, failed object or contradictory
row count still requires diagnosis.

For exact-identifier LE creates with verified zero exported profile rows, apply [Verified zero-row LE creation](../SKILL.md#verified-zero-row-le-creation) and `scripts/prepare_le_create.py`. Accept the documented empty-result CSV omission; do not ask for a PTP that does not yet exist. Use the genuine matched template for schema, retain raw absence evidence and keep owning-LE resolution deferred to the source-backed FSM import resolver. Data Loader Task Hook and exact-candidate approval remain required.

## Noncreation notifications

Follow [Creation outcome notifications](../SKILL.md#creation-outcome-notifications)
when the user requests notification if a PTP is not created. This is task-scoped
completion/error monitoring under Data Loader's bounded contract. Inspect FSM
row warnings even when package status is Succeeded, loaded equals total, and
failed is zero. Notify a conclusive skipped/rejected requested row immediately
with identity, environment, reason, diagnostic log and next action. Return an
outcome for every requested profile; harmless warnings do not prove noncreation.

An unresolved owning-party warning is **Not created — skipped**. Missing logs,
pending processing or inconclusive reconciliation require an explicit
**Creation unverified** notification with the actual import
status and resume path. Preserve partial results. No retry, prerequisite creation
or scheduled background task is authorized by notification monitoring.

## Existing owning party conflicts with FSM warning

A matching same-target database row is positive owning-party existence evidence.
If FSM still reports that the LE/BU must be imported first, retain the supplied
identity and classify an owning-party resolver discrepancy under
[Creation outcome notifications](../SKILL.md#creation-outcome-notifications).
Check evidence currency and exact candidate value, then investigate the deployed
lookup and import-session context; do not infer a missing prerequisite from the
warning or request a replacement identifier without contradictory identity evidence.

In the reviewed source, `LegalEntityTaxProfileServiceAMImpl.importData` calls
`MigratorHelper.findByAltKey(getLegalEntityVO(), "AltKey", identifier)`. Its null
result removes the PTP row and emits the dependency warning. The task's
`LegalEntityVO` reads `XLE_ENTITY_PROFILES` without an explicit date, PSU or
transacting-entity predicate, and its entity `LegalEntityAltKey` contains only
`LegalEntityIdentifier`. These definitions do not establish the runtime reason
for a no-match; the framework helper and deployed session/context still require
diagnostics. Do not claim an identified product defect from these facts alone.

Code reviewed on: `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`. Exact deployed-code
parity is unverified; confirm the target release before attributing a defect.
Sources: import resolver (`LegalEntityTaxProfileServiceAMImpl.java`, line 377),
lookup VO (`LegalEntityVO.xml`, line 523),
entity alternate key (`LegalEntityPEO.xml`, line 1093).

## User-confirmed BU source flags

For the nine fields in [BU source-flag create support](../references/bu-source-flags-create-support.md), the product confirmation resolves the prior create-support finding. Do not report them unsupported merely because reviewed VO/EO update metadata is read-only. Invalid Y/N input still blocks preparation. A native import rejection or persisted-value mismatch remains a separate failure with the actual field/value and diagnostics; retain values and do not resubmit automatically.

## Fixed BU/LE create-context conflicts

For [the BU/LE create flag defaults](../references/bu-le-fixed-create-flags.md), reject invalid codes but retain valid supplied values even when they differ from defaults. Record accepted native blanks separately without claiming retention. Both BU subscriptions and unlisted fixed context remain strict. Wrong nonblank codes, missing rows and missing/inconsistent evidence are not accepted omissions. Keep other historical exceptions scoped to their runs.

## Insert-aware ADF persistence diagnosis

Use [the insert-only diagnosis](../references/bu-source-flags-create-support.md#adf-insert-only-attributes-and-retention-diagnosis) when a valid, populated create package produces blank or different saved values. Read-only metadata can affect initialization even for INSERT; distinguish it from While New. Trace the actual CSV, generated XML, readXML entity state and INSERT binds before declaring a cause. Report While New or create-initializer changes as product fix proposals until reviewed, deployed and verified; do not claim a skill edit changes runtime metadata or authorizes another import.
