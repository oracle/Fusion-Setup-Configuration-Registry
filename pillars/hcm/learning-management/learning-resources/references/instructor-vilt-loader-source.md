# VILT loader derivation source evidence

Reviewed 2026-11-06 using existing read-only workspace source copies located through
the Claw dev-codespace materialized-copy workflow. No configured Claw checkout,
source binding or SSH host exists on this machine. These observations are source
evidence, not proof of the recorded nonproduction target's deployed revision or successful query execution.

## Source identity

- `fusionapps/hcm/components/hcmCoreSetup/common/dataLoader/metaDataManager/common/MdmVo.java`:
  header `/st_fusionapps_pt-v2mib/56`, 2026/09/30 16:09:12;
  SHA-256 `8d0022843fc9d4eadbbf058f4ed340d30432e04f3c7be3ea66e5548411257743`.
- `fusionapps/hcm/components/hcmCoreSetup/common/dataLoader/core/model/applicationModule/DataLoaderAMImpl.java`:
  header `/st_fusionapps_pt-v2mibhcmbronze/91`, 2026/10/07 13:08:34;
  SHA-256 `6609681f041f5130acc69ff0dad8507ce7684afc9984225805fd1bf4ec33efb8`.

Headers identify the captured copies; their original retrieval provenance and
target deployment correspondence are not independently established by this review.

## Registration and payload contract

| Source location | Observed behavior | VILT implication |
| --- | --- | --- |
| MdmVo.java:14219 | Reads `foreignKeys`, `AttributeName` and `UserKeySets`; assigns `FOREIGN_KEY` to the native attribute | The supplied export uses the expected structure |
| MdmVo.java:14594 | Classifies user-key inputs as `FOREIGN_USER_KEY` when writable and `FOREIGN_USER_KEY_EXCLUDE` otherwise | Read-only provider number/type are staged helpers and need the exclusion classification |
| MdmVo.java:13507 | Persists foreign user-key attributes and SQL against the native foreign-key mapping | Presence in authoring JSON alone does not prove generated runtime mappings |
| MdmVo.java:13068 | Includes foreign-key metadata in the VO-map hash and persists/reuses the resulting mapping | Verify completed metadata regeneration and the resulting mapping; do not infer success from publication alone |
| DataLoaderAMImpl.java:7964 | Retains all mapped values in `stageValues`, including parent attributes | `instructorNumber` remains available to the instructor-ID query |
| DataLoaderAMImpl.java:8021 | Excludes foreign-key helpers marked for exclusion and fields with payload inclusion disabled | Do not send read-only provider helpers directly to the business REST API |
| DataLoaderAMImpl.java:10271 | Binds user-key SQL from staged attribute values | Query bind names must match the supplied lookup inputs |
| DataLoaderAMImpl.java:10477 | Processes only `FOREIGN_KEY` mappings, executes their populated user-key set and inserts the resolved ID in the payload | The loader supplies native IDs; the source row supplies business numbers and provider type |
| DataLoaderAMImpl.java:10698 | Uses the first non-null value in the first result row, failing if none exists | Keep the query's `HAVING COUNT(*) = 1`; runtime code alone does not reject multiple matches |

There is no circular requirement for an existing VILT association in this path:
the parent number is staged before lookup, and the native instructor lookup joins
the resource and instructor tables. Whether the supplied queries return the intended
records still requires target validation. Native instructor ID and root resource ID
must remain distinct.

## Live qualification

The adapter accepts the derived shape only with native reference type
`FOREIGN_KEY`, one advertised user-key set for each native ID, exact user-key
attribute names, compatible native REST inputs, correct parent/association routing,
and the expected helper payload classifications. The direct-number API contract
remains a separate supported shape.

The latest observation on the recorded nonproduction target reported null native reference classifications and
zero user-key sets. This does not qualify the source-backed path. It does not prove
which publication, generation, API projection or deployment step accounts for the
difference. Do not remove the check or change APEX automatically. Inspect the
target metadata-update process and child registration/mapping before an approved
Core load; final SQL resolution and preservation require actual load/readback.
# Product parent/reference source follow-up (2026-11-07)

Authenticated HCM Bronze Code Search revealed the product relationship needed
for a no-foreign-key workflow. The series is
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`; correspondence with the recorded nonproduction target's deployed
revision remains unverified.

- Instructor-to-VILT view link (internal locator omitted): original lines 18-33 map root `instructorId1` to child `instructorId`.
- Instructor REST binding (internal locator omitted): lines 23-27 expose the child; lines 30-32 and 53-55 configure root and association number finders.
- VILT row implementation (internal locator omitted): revision /10, 2026-08-28; lines 367-389 support resolving a provider number before create; if an existing provider ID is supplied, the native path does not require that number.

The selected-provider adapter path supplies the ID from the exact account choice
and relies on the parent REST relationship for the distinct instructor ID. This
avoids requiring SQL reference derivation for these two fields. It retains the
same Core capture, selection-drift, preservation and approval checks. Schema
qualification does not establish live create/update, provider/template readiness,
or atomic new-instructor creation.
