# HCM Groups Defaulting Rules

Sources: HCM Groups Technical Design Document for FSCR, version 3, updated 18 November 2026; static time-ui baseline 9a641bcef237c879bc03ca245c2c4e73972e4378. Hand-Authored-HCM-Groups.txt is the developer-supplied field/section brief. UI observations are source facts, not tenant-tested API contracts. The original design-source baseline supplied no current-release public Oracle documentation or live Fusion metadata; runtime must verify reconstructed paths and the operation-specific provider contract. Later authoring amendments are identified below.

The default table records UI initialization and derived values, not an executable import payload. Do not copy create-only defaults over loaded records. Explicit field clears are subject to the mandatory restrictions. Explicit clear markers are never treated as omitted values and never receive an omission default.

The ID rows below are the user-requested preparation rules adapted from Time Device Event Mappings, 20 November 2026, with the subsequent explicit instruction to populate a numeric dummy GroupIncludedGroupId during create. This child-key instruction supersedes the earlier conditional server-generated omission rule. HGR.IDS applies the numeric local key strategy after HGR.DATALOADER_METADATA and HGR.DEPENDENCIES validate current registration, create actions, key fields, numeric format/precision and the parent-child structure. The authored local correlation rule is sufficient for preparation; no separate server-side substitution proof is required. A local key is preparation data, not a verified persisted Fusion identity or authorization to submit.

Authoring amendment, 26 November 2026: align local create correlations with Time Layout Sets and Time Device Event Mapping Sets. Current metadata validation remains required; a separate substitution-proof requirement is removed. This is an authored preparation contract, not evidence of a live load.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| FreezeCode / Status | ORA_HWM_GRP_STATUSES_DRAFT / Draft | New group and Status omitted; supplied-input authority must first be established | No | |
| New row Type | ORA_HWM_GROUP / Group | Adding a row and Type omitted | No | |
| New row Condition | INCL / Include | Adding a row and Condition omitted | No | |
| New row Priority | Next available 1-based position, starting at 1; displayed order is recalculated after move/remove | Adding or ordering Groups and Value Sets rows | No; retain explicit requested ordering and validate consistency | |
| GroupCode | Uppercase trimmed group name with whitespace replaced by underscores | New group; derived UI field, not an update default | Not a user-overridable default in the supplied UI evidence | |
| ApplicationUsageCode | HXT | New group only | Not a user-overridable default in the supplied UI evidence | |
| AppliesToCode | ALL_EMP | New group only | Not a user-overridable default in the supplied UI evidence | |
| RunTypeCode | EFF_DATE | New group only | Not a user-overridable default in the supplied UI evidence | |
| EvaluationStatusCode | NEVER_RUN | New group only | Not a user-overridable default in the supplied UI evidence | |
| MemberTypeFlag | false | New group only | Not a user-overridable default in the supplied UI evidence | |
| AssignmentToUseCode | ORA_HWM_PRIMARY | New group only | Not a user-overridable default in the supplied UI evidence | |
| IncludeSuspendedFlag | false | New group only | Not a user-overridable default in the supplied UI evidence | |
| EvalSourceCode | ORA_HWM_LIST | New group only | Not a user-overridable default in the supplied UI evidence | |
| GroupId on a new parent and its includedGroups rows | Allocate one unique positive numeric local parent correlation value per new parent in the prepared load; repeat its exact decimal value on every child for that parent. Keep it stable within that preparation. Fit the confirmed provider range/precision and the exact safe-integer range when the host uses numeric integers; serialize as decimal text when required by the loader. Never use floating point, prefixes, UUIDs or a fabricated persisted ID | New group only, when the current template exposes the parent and every requested child section with the required key fields; applies also when the parent currently has no child rows | Never overwrite a verified persisted GroupId; validate a supplied local value rather than silently replacing it | review_hcm_groups_dataloader_metadata |
| GroupIncludedGroupId on a new child | Allocate one unique positive numeric dummy local key for each new includedGroups row; keep it stable within the preparation and distinct from every other generated parent or child local key in that load. Fit the confirmed range/precision, preserve exact integer digits and use decimal text when required by the loader; never use alphanumeric placeholders, UUIDs, fractions or floating-point values | Explicit creation of an includedGroups row under a new or existing parent; use the child lifecycle, not the parent operation alone | Fill only an omitted new-row key; validate a supplied numeric local key without silently replacing it. Never generate or overwrite GroupIncludedGroupId for an existing child row | review_hcm_groups_dataloader_metadata |

Entire-group deletion receives no create/new-child defaults, generated IDs or priority recalculation. Preserve only the verified persisted GroupId and provider-required deletion fields; retain the selected name for identification, not as a fabricated mandatory update.

Create defaults do not become user-supplied search criteria. A Reuse Existing choice never writes defaults, generates a new GroupId or child key, or changes the chosen group's membership. Generate new-create IDs only after complete candidate search, the required reuse-or-create choice and name uniqueness pass; the reuse branch ends before HGR.IDS.

For the Complete Summary, retain an actual default-application ledger while applying defaults: business setting and child association, prior omission, satisfied condition, actual assigned value, verified business label/meaning and validation evidence. Include every default that was actually applied in the separate Defaults Applied section using its verified business display value. Never populate that section by copying this default catalogue. An explicit user value, unchanged existing value, inapplicable default, blank value or technical-only generated key is not an applied business default. Keep generated IDs/codes internally; display only resolved business meanings for settings that have business meaning. A missing required meaning blocks the summary handoff rather than exposing a code. Reuse and parent deletion do not invent defaults for display.

UI Name/Description initialize empty; empty Name still fails required validation. Optional Description initialization is not authorization to erase an existing Description. Restore-to-Draft and archive-to-INACTIVE are explicit state operations, not omission defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HGR.DEFAULTS | step | 20 | apply_default | success->HGR.METADATA;invalid->HGR.ERROR | HGR.INPUT | stop | Apply only documented non-ID create/new-row defaults after authority is established; defer both ID rows to HGR.IDS after provider review; parent deletion is a no-default pass; no default authorizes clearing or a deferred operation |
| HGR.IDS | step | 132 | apply_default | success->HGR.RESOLVED_INPUT;invalid->HGR.ERROR | HGR.DEPENDENCIES | stop | After current field/action, numeric format/precision and hierarchy validation, retain persisted GroupId without generating keys for parent delete; otherwise generate and validate the documented numeric local create correlations without an additional substitution-proof gate. Preserve persisted update identities; captured-source discrepancies require cancellation and corrected preparation, never mutation of a pending load |

## Reviewed Authoring Sources

- HCM Groups technical design, version 3, static source baseline 9a641bcef237c879bc03ca245c2c4e73972e4378; source limitations are preserved.
- Hand-Authored-HCM-Groups.txt supplied in this chat.
- User-requested Time Profiles review: pillars/hcm/workforce-time-management/time-and-labor-foundation/time-profiles/ora-resource/ora_input_validation.md (explicit clear/omission and metadata preflight), ora_reference_lookups.md (runtime host, Common Lookup delegation and Group LOV), and ora_error_handling.md (provider ownership and uncertain results).
- Current core/data-loader/SKILL.md and references/task-rule-registry-execution.md are authoritative for captured-source Task Hook input, provider preparation, approval, submission and status boundaries.
- User's updated scope decision: core group create/update/delete, membership rows and existing saved-rule references; defer archive/restore, criteria generation and ESS refresh. Time Profiles' profile-specific field, effective-date, history and assignment contracts are not copied.
- User-authorized parent-deletion amendment, 20 November 2026: support entire HXT group deletion through core.data-loader after exact persisted identity and current DELETE/provider checks. User supplied hcmGroups/{GroupId}; existing technical design R6 and state-action evidence describe HXT delete, no body, no explicit concurrency header, and dependency-specific backend rejection. Captured deployed OpenAPI advertises parent item DELETE; runtime must recheck live metadata. This authoring change performs no Fusion operation.
