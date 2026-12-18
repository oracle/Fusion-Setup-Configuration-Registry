# cmi5 self-paced content through Data Loader

Use this contract for a cmi5 ZIP attached to a new Self-Paced Learning item.
The package selects file format `CMI5`, parent `ORA_ONLINE_COURSE`, content
`ORA_CMI5`, MIME `application/zip` and nonvideo processing class
`ORA_OTH_CONT_TYPE`. Parent format and content subtype remain separate, current
target lookup decisions. Missing/disabled subtype or incompatible deployed
registration blocks preparation; never substitute SCORM, HACP or a Web URL.

## Package validation

Privately stage the original ZIP and use `self_paced_binary_contract.inspect_source`
for inferred format, or its normal `intent` path for an explicitly selected
format. Both enforce the same package checks:

- Find exactly one `cmi5.xml`, at root or nested, matching the filename without
  case sensitivity. Ignore desktop metadata only for discovery. Multiple cmi5
  manifests and competing SCORM/AICC definitions are ambiguous, regardless of
  archive order. Keep case-distinct content assets distinct.
- Reject unsafe/duplicate ZIP paths and symlinks using the existing file checks.
  Parse XML without DTDs/entities or network resolution. Require the standard
  `courseStructure` namespace, one course, at least one AU, and nonblank unique
  course/block/AU identifiers. Traverse AU groups through nested blocks.
- Each AU needs one nonempty launch URL. Validate absolute HTTP(S) syntax
  locally, without fetching it. A relative URL must resolve to an exact archive
  member relative to the manifest folder; ignore query/fragment for this check.
  Reject absolute local paths, traversal (including encoded traversal), malformed
  escapes, credentials, unsupported schemes and missing local launch resources.

Return classified `SPL-PACKAGE-FORMAT`, `SPL-PACKAGE-AMBIGUOUS`,
`SPL-PACKAGE-MANIFEST` or `SPL-PACKAGE-PATH` diagnostics before upload. These are
bounded import checks, not full XSD validation or cmi5/xAPI conformance testing.
Preserve launch methods, MoveOn criteria, mastery scores, translations,
extensions and all original bytes. Do not rewrite or repackage the content.
Manifest title/language observations may inform the normal reviewed intake;
they do not override explicit business choices or authorize execution.

## Preparation, approval and completion

Continue [ordinary execution](current-execution.md) and the
[file-content Data Loader procedure](file-content-dataloader-procedure.md).
Use `normalize`, the business defaults review, `confirm_creation_options`,
`to_request`, `resolve_file`, target-aware reference resolution and the existing
import-key initialization. cmi5 does not introduce an alternate executor.

Serialize the same parent, content and contentBinaries rows, preserving both
import-key correlations and exact source length/SHA-256. The content row uses
`type=ORA_CMI5`; omit derived child `status` and `autoCommit`. At most
20,000,000 raw bytes uses inline Base64; larger packages use the existing
approved deferred attachment transfer followed by metadata-only DAT. Explicit
Draft requests retain that route's lifecycle qualification. SPL creation itself
always uses `core.data-loader`, current registration/privilege/dependency checks,
captured-input validation and one exact retained-session approval.

Include the ordinary conditional nonvideo media job and Learning-item ingest
in the combined preview. Group cmi5 with other nonvideo content; do not create
a job per AU or per item. The exact-byte Pending Upload/Unknown/New/Y allowance
is for upload reconciliation only. Final content must be `ORA_CMI5`,
`ORA_ACTIVE`, `autoCommit=P`, with matching independently read attachment metadata,
the requested parent publication state, successful processing and specialist
search verification. Retain uncertain receipts; never repeat creation to repair
a processing or verification failure.

Sparse maintenance of an existing cmi5 item preserves its single attachment
and runtime commit mode under the existing update workflow. This adds no content
replacement/deletion route. Report learner launch, xAPI progress/completion and
MoveOn rollup as not performed until tested. Preserve the existing rollup
profile decision through its owner; do not tune player/profile settings as part
of cmi5 upload.

## Source provenance and verification limits

Authenticated CodeSearch inspected on 4 November 2026, HCM Bronze series
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64` (index timestamp
2026-11-04 11:50:15 GMT):

- LearningContentProcessingEnums.java, lines 61–129,
  revision `/st_fusionapps_pt-v2mibhcmbronze/47`, 2026-04-08: distinct online
  format, `ORA_CMI5` subtype and online-content classification.
- ImportAMImpl.java, lines 934–991,
  revision `/st_fusionapps_pt-v2mibhcmbronze/69`, 2026-07-14: root/nested,
  case-insensitive cmi5 manifest discovery in the attachment importer.
  Lines 1270–1286
  distinguish self-paced cmi5 from legacy content; lines 1439–1467 map the
  imported subtype and derive commit mode P.
- Cmi5JAXBParser.java, lines 31–61:
  parser rejects DTDs and external entities. File revision was not exposed in
  the inspected source excerpt; search listed modification 2025-12-12.

[Current Oracle cmi5 documentation](https://docs.oracle.com/en/cloud/saas/talent-management/falct/cmi5-features-supported-for-self-paced-learning.html)
describes self-paced ZIP import, AU grouping, relative/external launches and
runtime completion. [cmi5 Quartz specification, sections 13–14](https://github.com/AICC/CMI-5_Spec_Current/blob/quartz/cmi5_spec.md#130-course-structure-data-requirements)
defines course/AU identities and launch references. Nested manifest acceptance
here follows Fusion source compatibility, rather than changing the standard's
root-packaging requirement.

Indexed source has not been matched to a particular deployed target build.
Offline tests establish adapter behavior, including Data Loader serialization
and synthetic receipt/readback; they do not establish a live cmi5 upload or
learner runtime acceptance. Each execution retains the current target checks
and independent completion contract used by other file formats.

## Completion policy is not an upload prerequisite

Oracle's [current cmi5 support documentation](https://docs.oracle.com/en/cloud/saas/talent-management/falct/cmi5-features-supported-for-self-paced-learning.html)
describes completion timing with `ORA_WLF_ROLLUP_ON_COMPLETION` both enabled
and disabled: MoveOn-based rollup versus waiting for the AU Terminated statement.
It does not require a Site Y value to import a package. The public profile guide
recommends keeping the setting enabled; that recommendation does not establish
a default for an unset target or authorize a configuration write.

For uploaded cmi5 and SCORM creates, `completion_policy` is collected and
assessed automatically by the foundation owner. Confirm the exact profile
definition and complete effective/Site-value collections. Preserve explicit
Y/N, null values or successfully observed empty collections. Missing runtime
values remain unknown: record their absence without claiming Y, N or a tested
completion behavior. A confirmed unset configuration does not block creation.
A failed collection GET (including 404), denied read, wrong definition identity,
duplicate values or unsupported value still blocks. Do not convert an API
failure into an empty collection. Other required profiles retain their gates.

### Observing an unset Site value

For this task's completion-policy check, use the complete
`profileOptions/ORA_WLF_ROLLUP_ON_COMPLETION/child/siteProfileOptionValues`
collection to inspect whether a Site row is configured. A successful empty list
means no configured Site row; an item GET ending in `/SITE` can return 404 when
that row is absent. Do not treat a failed collection GET as an empty list.
Verify the exact profile definition independently. Keep configured Site value
and signed-in effective value separate, including null or absent values; never
infer Y or N from absence. This task permits a confirmed unset completion policy
for uploaded cmi5/SCORM creates. This observation does not authorize creating a
Site value or relax another task's required-profile checks.

No profile change is part of this create route. A requested completion-policy
change goes through the profile-options owner with its own current-state and
approval checks. Package, loader, publication and independent content checks
remain mandatory; learner launch, progress and completion remain not performed
until separately tested. An old blocked preparation needs fresh evidence and
a new Core approval preview, never reuse of a canceled session.
