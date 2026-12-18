# BU source-flag create support

## Support basis

Source ID: `USER-BU-FSM-FLAG-CREATE-20261116`. The user confirmed: “FSM should save them if flags pass Y/N validation.” Record this as user-confirmed product behavior for these BU FSM CREATE inputs. It is not a claim of new source-code proof or completed native verification.

See [the current BU/LE default table and omission policy](bu-le-fixed-create-flags.md). It supersedes earlier forced codes and the no-default policy for SelfAssessFlag/AllowOffsetTaxFlag.

## Mapping and verification

Use [the current default/omission policy](bu-le-fixed-create-flags.md). Defaults are not fixed-value constraints. Retain resolved inputs in the candidate/evidence; native blanks are accepted only for declared fields, excluding both BU subscriptions.

The reviewed BU VO/specialized EO marks these fields IsUpdateable=false. Retain that metadata fact in the contract; the user’s separate create-support confirmation is the basis for accepting initial input. The current table separately defines LE defaults and omissions. No updates or changes to THIRD_PARTY/SITE behavior are authorized. Other populated fields without support remain blocked.

Do not request another omission waiver for covered fields. Complete schema, task and exact-package approval checks. Record requested/candidate/actual values and accepted omissions separately. Successful import does not prove retention. Wrong nonblank values, missing rows/evidence, automatic retries and existing-profile updates are not authorized by this policy.

## Evidence boundary

TC23 target export release: 11.13.27.01.0. Prior code review label: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; deployed-binary parity remains unverified. The generic MigratorHelper.readXML initialization implementation was not available in the retained review. This update explicitly uses the user confirmation rather than attributing a create override to that unreviewed implementation.

## ADF insert-only attributes and retention diagnosis

An FSM CREATE action and a SQL INSERT do not automatically bypass ADF attribute
updatability checks. Distinguish these settings when reviewing VO/EO metadata:

| ADF setting | XML property | Meaning for ordinary attribute assignment |
|---|---|---|
| Never | `IsUpdateable="false"` | Read-only, including assignment on a new row; any internal create initialization must be established separately. |
| While New | `IsUpdateable="while_insert"` | Accept initial input while the entity is new; prevent ordinary changes after its first successful commit. |
| Always | `IsUpdateable="true"` | Permit assignment subject to the remaining entity, view, security and validation rules. |

Oracle documents [attribute updatability](https://docs.oracle.com/en/middleware/developer-tools/adf/12.2.1.4/develop/creating-business-domain-layer-using-entity-objects.html),
the [`while_insert` metadata value](https://docs.oracle.com/cd/E37643_01/apirefs.1112/e17483/constant-values.html),
and [VO restrictions inherited from the EO](https://docs.oracle.com/middleware/12213/adf/ADFFD/defining-sql-queries-using-view-objects.htm).
A VO-only change cannot relax an underlying EO read-only restriction. Review
both the specialized EO and corresponding service VO, including applicable
base-EO inheritance and runtime overrides. A default or internal initializer
may supply a read-only attribute; do not infer that every such field is
unsupported for creation solely from IsUpdateable=false.

For BU, inspect BusinessUnitTaxProfileVO.xml, BusinessUnitTaxProfileEO.xml and
its base PartyTaxProfileEO.xml. For LE, inspect LegalEntityTaxProfileVO.xml,
LegalEntityTaxProfileEO.xml and the same base EO. The import handlers are
BusinessUnitTaxProfileServiceAMImpl.java and LegalEntityTaxProfileServiceAMImpl.java;
the retained review shows delegation to MigratorHelper.readXML. Its generic
initialization behavior and exact deployed-build parity remain unverified.

When supplied initial values should be supported, a proposed product change is
While New on the relevant EO attributes with compatible service-VO settings.
Confirm that the reader assigns them while the entity is new and respects this
setting. For fixed system flags, explicit initialization in the entity's
create/import path is another option that preserves read-only external access.
Evaluate affected consumers and retain existing-record immutability; do not
change every flag to Always or broaden the shared base EO without a scoped
product requirement.

These are product-side fix options, not an implemented or deployed fix. Updating
the skill does not edit Fusion VO/EO metadata or prove persistence. Keep the
declared create allowlists, current defaults/omission policy, subscription policy and
exact-package approvals unchanged. Do not drop a supported requested flag or
reintroduce a create blocker solely because the retained metadata is read-only.

For a successful import with missing values, locate the first loss of data:
actual approved CSV and exact template headers -> generated import XML ->
entity values before/after readXML -> entity values before posting/commit ->
database INSERT bind values and fresh saved-value readback. Separate an omitted
package value, conversion/mapping loss, read-only filtering, create-time reset
and export-only discrepancy. Import success and local Y/N validation do not
prove that the field was written. Report the cause as provisional until the
responsible stage is observed. A new import or existing-profile correction
continues to require its own authorized workflow; diagnosis does not authorize
resubmission. Apply the standing 2026-11-17 omission policy; keep other historical exceptions scoped to their runs.
