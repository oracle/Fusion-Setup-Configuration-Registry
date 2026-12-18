# Inherit defaults from the selected learning item

This create-workflow step reads the selected learning item's configured validity
and renewal settings and uses them for omitted assignment configuration. Explicit
user input wins. It does not choose the learning item, assignment name, audience,
due date, processing mode or tenant business rules.
Inherited values are proposals for the named profile's intake acceptance under
[per-profile input scope](friendly-intake.md#per-profile-answers-and-explicitly-shared-values).
Identical item defaults do not authorize sharing answers across profiles.

## Declared read and preparation

At `LAP.RESOLVE_REFERENCES`, after the existing route, ready-task, target,
same-session principal, read privileges, create scope and eligible catalog-owner
identity checks, select `resolve_assignment_learning_defaults`. Use Core REST
GET with Framework 9 to obtain current `learningCatalogItemDetails/describe`,
then call `profile_preparation.review_with_item_defaults` with that Describe,
the existing Core GET callback and the normal review arguments. This is an
explicit reference-read step, not permission for exploratory Fusion calls.

The adapter checks advertised item GET and all requested attributes before one
GET of `/hcmRestApi/resources/11.13.18.05/learningCatalogItemDetails/{learningItemId}`
with `onlyData=true` and an explicit `fields` list. The numeric ID must come from
the independent eligible owner read; a title or search index hit is insufficient.
Core owns authentication, configured-origin/principal binding and transport;
the callback must enforce its 15-second timeout, no redirects and no helper
retries. No network, login, payload upload or approval mechanism is added to the
pillar. Standard Core auth/error classification still applies.

Require returned ID and number to match. Owner format/delivery subtypes may map
to the generic detail type only within the verified family. Hold the observation
in memory, bound to target, principal, item identity, family and Assignment Type,
with an aware observation time and integrity digest. Digests detect accidental
change; they are not authentication or approval. Never persist item payloads or
observations in a project or source file.

| Item detail fields | Assignment use |
|---|---|
| `validityPeriodBeginRule` and `validityPeriodExpiryRule/Number/UOM/From/Day/Month` | Same-named validity settings; only the selected rule's applicable dependent fields survive preparation |
| `isRenewalsEnabled` | `enableRenewals` with literal Y/N |
| `renewalPeriod`, `renewalOption`, `dueInNumber/UOM`, `dueOnDay`, `dueMonth`, `reassignNumber/UOM`, `reassignOnDay/Month` | Same-named renewal settings; item `dueInUOM=ORA_CAL_YEARS` becomes `ORA_YEARS` as in the item-selection UI |

Explicit nulls mean no configured item value. Missing response attributes,
incomplete/denied reads, invalid values, identity mismatch or missing metadata
are failures, never empty defaults. Preserve the unresolved draft and sanitized
failure class/code; do not silently use lower defaults after a failed read.
Missing values after a successful read can use independently established lower
precedence observations or ordinary clarification. Do not manufacture the UI's
initial reset values as item defaults.

Courses, learning paths and self-paced items can inherit supported renewal
settings for Required assignments. Voluntary omits renewal fields and locks an
observed validity start to Completion date; explicit incompatible choices still
produce findings. Events remain supported under their existing Once/specific
Required due-date contract: read validity only, never inherit renewals.

## Merge, refresh, proposal and capture

`review_with_item_defaults` calls the ordinary review with a validated private
observation. Precedence is explicit user input, independently resolved values,
item, tenant, then delivered observations. Keep field origins. Explicit blanks,
invalid choices and contradictory instructions stay visible for correction.
Do not use a prior resolved profile as `user`: retain original inputs separately.

`profile_configuration.models_from_defaults` translates effective native values
to the existing structured validity/renewal models. It does not invent missing
calendar anchors or completion policy. Explicit structured groups replace the
inherited group; explicit raw-field conflicts are reported. Rule switches remove
obsolete inherited fields, disabling renewals removes inherited renewal fields,
and renewals derive expiry and require the existing reassign-regardless policy.
Current writable loader schema, Profiles Describe, selected codes/choices and
product date/time-zone validation remain mandatory for configured values.

Show effective settings and origins together in the business proposal. On a
learning or Assignment Type change, discard the former observation and inherited
values, retain explicit user choices, rerun the owner/read/preparation checks and
issue a revised proposal. Mode changes rerun ordinary applicability checks.

Before `profile_proposal.select_for_core`, repeat the same declared item read and
pass the observations by profile reference in `learning_default_observations`,
with the current context and aware `now`. Evidence is valid for at most five
minutes. Changed defaults or identity require a revised proposal, even if the
user later overrides the changed field. Unchanged fresh evidence can continue;
it does not refresh expired choice/configuration evidence or confer approval.

Use the returned selected rows' configuration preparations with the existing
native audience builder, `bind_configuration_population`, and
`validate_configuration_capture` on actual Core session records at
`awaiting_task_rules`. A stale observation or changed serialized setting blocks
before Core preview. Core retains its immutable preview and single approval.
After terminal load success, `reconcile_configuration` compares all saved active
and inactive settings to the original captured expectation. This proves saved
configuration only; assignment processing and learner readback remain separate.

## Evidence and limits

Inspected on 2026-11-11 in VBS CodeSearch, `Main-HCM-Learning`,
`learning-administration-ui`, branch `main`:

- Item-selection chain (maintainer source evidence retained outside distribution): revision `50eaa763e7883e0e3f452c2edcf3f84182eb0d89`; reset groups at lines 47–67, item GET at 69–75, validity at 123–144, renewal inheritance from 165 onward.
- Service catalog (maintainer source evidence retained outside distribution): revision `a5e31272761beeb6c2c9a0cb1b61931475d42459`, lines 1295–1327; ADF REST HCM 11.13.18.05, Framework 9, resource `learningCatalogItemDetails` with runtime metadata. Index reported 2026-11-11 14:06:08 UTC.

These sources establish implementation intent, not deployed parity or a public
API guarantee. The target's current Describe must pass at execution. Offline
tests cover the reader, all nine supported renewal examples across three
families, validity modes, explicit overrides, selection/type changes, Events,
Voluntary, stale/failed evidence, Core serialization and saved-setting mismatch.
No live inherited-profile create was performed for this change.

Tenant Redwood metadata-rule evaluation (including Legal Employer/Business Unit
context), [Processing Frequency](profile-processing-frequency.md), Run As, DFF defaults and mandatory
pre-submit population verification are separate work. This step neither
implements nor implicitly requires them.
