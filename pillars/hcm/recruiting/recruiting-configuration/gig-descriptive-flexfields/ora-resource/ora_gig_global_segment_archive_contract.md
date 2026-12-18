# Gig Global Segment Archive Contract

Use this structural fallback for **Global Gig create, copy, update, or disable**, after a selected-environment exact-task export attempt fails, times out, or returns unusable root/segment rows. It is prohibited for list/inspect, verification, and context-sensitive work. For copy/update/disable follow the confirmed operation-specific fallback below.

## Saved validated replacement — preferred local contract

The user supplied `Gig Descriptive Flexfields_20261021_101340_109.zip` on 2026-10-21 and requested automatic structural reuse when a fresh Gig DFF export has no usable rows. Never explicitly ask for an export/import package, ZIP, or path for segment creation, including after project deletion.

- Preferred reusable source: [Markdown structural template](ora_gig_global_structural_template.md#archive-bytes); decode its Base64 archive block before use.
- Template SHA-256: `d5178e8d5f4334a97c3a69fc5335b9a2ade0deb7b29776512b732a03b65f0d0b`.
- Structural validation/headers/mappings: [embedded JSON validation record](ora_gig_global_structural_template.md#validation-record).
- Original supplied SHA-256: `be8eaa978306212e0fba593067ec64af19615bcdbcd43786d7181ca1b052b596`.
- Original preserved locally at `project/draft-impl-project-2026-10-21/exports/recruiting/recruiting-configuration/gig-descriptive-flexfields/validated-contract-20261021.zip`; this project copy is optional for future reuse. The Markdown resource survives project deletion.
- Validated: exact task provenance, `IRC_MP_GIGS_DFF` / application `821` on every populated row, 14 safe unique members in export order, ZIP integrity, exact headers and field counts, one parent, one hidden context selector, and three Global rows in the original source.
- Observed source mappings: Character `ATTRIBUTE_CHAR1` / `TEXT_BOX`; Number `ATTRIBUTE_NUMBER1` / `TEXT_BOX`; Date `ATTRIBUTE_DATE1` / `DATE_TIME`. These suffixes are mapping evidence, not target availability. Date Time remains a separate compatibility check. Retrieve target value sets separately; never inherit source assignments.

The ZIP embedded in the Markdown resource is a sanitized structural derivative, not a populated current-definition export. It preserves exported member order, CSV headers, parent/selector configuration and all XML metadata except cleared `SubmittedBy` and `ProcessEnv`. Parent/selector audit fields are cleared and all custom child rows are removed. Its empty Global CSV is intentional; populate exactly the confirmed delta using the exported header and verified mapping record. Do not require an example Global row inside the decoded archive or reapply the populated-source adoption gate to this already validated derivative. Preserve the bundled metadata byte-for-byte when constructing its import package.

After the fresh exact-task export is header-only, has no usable parent/segment rows, fails, or times out, decode the Markdown archive block and verify its checksum and embedded validation record, bind it to the active project, and use it for Global create under the existing fallback confirmations. Keep supplied design answers. Disclose unavailable duplicate, column and sequence checks as UNVERIFIED. This structure does not establish current state, authorize import, or support list/Verify/context-sensitive fallback. Preserve the immutable submission approval gate.

Use only this workspace and explicitly supplied sources; never resolve an absent pin by searching another local checkout. If the Markdown resource is absent or its embedded archive/record fails validation, record the precise internal artifact-preparation gap and resolve it within the workflow without requesting another package from the user.

## Historical fallback

- Task: `ORA_IRC_MANAGE_OM_GIG_DESCRIPTIVE_FLEXFIELDS`; DFF: `IRC_MP_GIGS_DFF`; application: `821`.
- Captured: 2026-10-04. Resolve the archive path, source environment identity, and export process ID from a validated active-project contract or run record matching the SHA-256 below. Keep environment-specific locators and export provenance in that project record, not in this reusable resource.
- SHA-256: `0bd3c7b7bd7d4bc47279a1f9533cb86e52608a9d5f6464e534441595330ff0cc`.
- Captured configuration: one Global segment, `Social Security Number`, API name `socialSecurityNumber`, column `ATTRIBUTE_NUMBER1`, sequence `10`, display `TEXT_BOX`, value set `10/Number`, required `N`; no context-sensitive segments.

This is a structural contract and captured configuration evidence. It is not proof of current state and must not supply a standalone current segment list. Record fallback reason and capture time in the run and immutable preview. Reject checksum, recorded source-environment, task, DFF, or application mismatch. If the validated project record or its checksum-bound archive is unavailable, continue design intake and resolve another accessible structural source, preferring the validated Markdown template above. Do not request an export ZIP or path from the user. Record `ARTIFACT_PREPARATION` if no validated structural source is available; do not invent archive contents.

## Establish a Replacement Contract from a Supplied Export

The historical archive above is one verified structural source, not the only allowable source. Apply this procedure to an accessible source resolved within the workflow or an export the user independently supplies. Do not ask the user for a populated Gig export ZIP or its local path. Validate the original complete FSM ZIP; a screenshot, CSV fragment, Referral export, or hand-built archive is insufficient.

Before adopting the supplied ZIP:

1. Check ZIP integrity and safe, unique member paths; reject absolute paths, traversal, duplicate names, encrypted or unreadable members. Preserve the original bytes in a new project-local exports path without overwriting existing files. Compute SHA-256 before inspecting or transforming it.
2. Verify provenance as task `ORA_IRC_MANAGE_OM_GIG_DESCRIPTIVE_FLEXFIELDS`. Use exported metadata and available export records; if task provenance is absent or ambiguous, request the matching export record and keep the contract pending. Verify exactly one parent for `IRC_MP_GIGS_DFF` / application `821`; every populated child must have the same DFF/application identity. Reject another DFF or mixed identities rather than relabeling them.
3. Read the full member list/order, exact CSV headers/order, encoding, field counts, ASM metadata and hidden context-selector structure from the archive itself. Require the parent, Global-segment, context-selector and `ASM_SETUP_CSV_METADATA.xml` members, and a populated Global segment row sufficient to establish the transport fields and compatible display/storage mapping. Do not infer a missing member, parent, header or type mapping from Referral or memory. Resolve incomplete or contradictory structure before adoption.
4. Persist a project-local contract record under the skill's `current/` artifact directory containing source path, SHA-256, supplied/export capture time when known (otherwise explicitly unknown), task/DFF/application identity, member order, headers, encodings, metadata checksum, observed transport mappings, validation results and source provenance. Index it and reference it from the run. Record a different source environment as structural-only evidence; never copy its audit identities or value-set identifiers into the target submission. Keep runtime/personal data out of reusable skill resources and sanitize contract summaries.
5. Mark the contract validated only after every structural/provenance check passes. Bind archive construction to those exact source bytes and checksum; recheck before use. Record that it replaces the unavailable historical contract for this project. A future reusable pin must refer to an accessible validated source, with an actual computed checksum; never manufacture a checksum or merely edit the old pin to fit an unchecked package.

After validation, apply the existing Global delta transformation below using the newly recorded checksum instead of the historical one. Historical/supplied segment rows are templates only: exclude them from the output, retain and clear audits on required parent/selector transport rows, and add only the confirmed requested row. Retrieve target value sets separately and disclose unverified target duplicate, column and sequence checks. Contract acceptance does not authorize import; retain the immutable Data Loader preview and submission approval.

If no accessible source validates, retain design answers and record the exact internal structural-evidence gap without requesting a ZIP or path from the user. Do not report that Gig creation is unsupported or require a populated current target export as the sole remedy. Listing, verification and context-sensitive changes still require current target evidence and cannot use this fallback.

## Preconditions

- Validate ZIP integrity, the complete exported member set, metadata, exact headers, encoding, and every CSV row's field count. Require exactly one root row for `IRC_MP_GIGS_DFF` / application `821` and matching identity on every child row.
- Apply the name-based design rules in `../SKILL.md`; do not derive every new segment's type, column, display, or value set from the captured Social Security Number row. Confirm the complete new Global design: name, code, API name, column, sequence, value set, prompt, Short Prompt, data type, display type, and optional fields. Disclose unavailable duplicate, column-occupancy, sequence-occupancy, and value-set checks as `UNVERIFIED` and obtain explicit assignment confirmation.
- Validate uniqueness of code, API name, column, and sequence in the exact scope against available target evidence and confirmed assignments. API names contain 1–30 ASCII letters or digits and start with a letter; sequence is positive.
- Select an existing compatible target-environment value set. Context-sensitive work is outside this fallback.
- The output archive path must not exist.

## Transformation and verification

1. Preserve exported members, member order, headers, encoding, root, hidden context-selector transport row, and ASM metadata. Use the verified segment row only as a transport template; replace its data type-related column, value set, and display settings with the confirmed compatible design. Clear audit values for new rows and structural fallback transport rows while retaining exact field counts; never transplant another environment's audit identity or value-set identifier.
2. Retain only the root and hidden context-selector transport rows, with cleared audit values; empty every other CSV while retaining its header. Do not replay historical custom rows.
3. Add exactly one confirmed Global row in `ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv` with `ContextCode` `Global Data Elements`.
4. Supply the complete exported configuration fields and confirmed design/defaults. Preserve metadata byte-for-byte. Existing target/source properties must come from the explicitly confirmed fallback record, never from an unrelated template row.
5. Reopen the output ZIP; verify integrity, identities, unchanged headers/metadata, every CSV field count, compatibility, uniqueness, and the exact operation delta. Record SHA-256 and show the immutable `core.data-loader` preview for submission approval.

Stop with `ARTIFACT_PREPARATION` if construction or verification fails. Never overwrite or manually repair an archive. Authentication failures and unavailable fresh exports remain recorded diagnostics; fallback package preparation does not bypass live import authentication or submission approval.

## Operation-specific fallback record

Read [Global Fallback for Segment Changes](../SKILL.md#global-fallback-for-segment-changes) before using this contract for copy, update, or disable. The name-based new-row suggestions above apply to create/copy only. Confirm an older matching or requester-supplied complete source/target record as UNVERIFIED; do not fabricate missing identity or preserved properties. For update/disable preserve confirmed target keys, column, sequence, and all unchanged configuration in the single output Global row. For copy use confirmed source type and new identifiers/assignments; for disable change only EnabledFlag to N. Confirm optional values before freezing the archive. Do not replay unrelated historical rows or audit values. Require established existing-row import/key semantics for update/disable; a fallback must not silently create a missing target. The final preview identifies the fallback evidence, unavailable checks, exact operation/delta, and checksum for normal Data Loader approval.
