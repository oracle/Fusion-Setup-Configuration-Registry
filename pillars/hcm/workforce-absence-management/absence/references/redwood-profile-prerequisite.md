# Absence Redwood Profile Prerequisite

Read this reference when invoking one of the six Absence setup skills below.
The invoking skill owns this prerequisite; profile reads and approved changes
use the existing Apps Common provider.

| Absence skill | ProfileOptionCode | Required configured level | Required value |
|---|---|---|---|
| Leave Agreements | ORA_ANC_AGREEMENTS_VBCS_UI_ENABLED | Site | Y |
| Absence Categories | ORA_ANC_CATEGORIES_VBCS_UI_ENABLED | Site | Y |
| Absence Certifications | ORA_ANC_CERTIFICATIONS_VBCS_UI_ENABLED | Site | Y |
| Absence Plans | ORA_ANC_PLANS_VBCS_UI_ENABLED | Site | Y |
| Absence Reasons | ORA_ANC_REASONS_VBCS_UI_ENABLED | Site | Y |
| Absence Types | ORA_ANC_TYPES_VBCS_UI_ENABLED | Site | Y |

## Entry Check

For each live invocation, first resolve the project's target environment and
the invoked skill's exact code from this table. Invoke
[Apps Common](../../../../../core/fusion-api/apps-common/SKILL.md), selecting
[Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md)
with `ProfileOptionCode` only and level `Site`. Read the provider's
[profile-options guidance](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md)
before execution. The provider resolves the exact profile definition and
reads its configured `siteProfileOptionValues` child, including pagination
when present. Do not construct a separate profile API client, use FSM import,
or change the project's selected Absence task to another offering.

Continue only with an exact profile definition, a complete successful configured
Site collection read, and exactly one `SITE` value whose `ProfileOptionValue`
is `Y`. Use the Absence `absence/scripts/verify_redwood_readiness.py` captured-response
verifier, scoped to the six profile codes above. All live reads and writes
remain delegated to the existing core Profile Options provider. Configured Site `Y` is sufficient for this read-only readiness check;
do not require `SiteLevelEnabled` or `SiteLevelUpdatable`. These capability
flags are separate from the configured feature value and remain relevant to
the separately approved write workflow below. Do not invent missing flags.
An effective `profileValues` result or a Product/User override of `Y` does
not establish the configured Site value. A supplied assertion, previous
project, different environment, or another Absence skill's profile is not
current evidence. Reuse a completed check only within the same invocation
and target; recheck when the target changes or a new invocation begins.

This entry check precedes task-specific Fusion reads, View/Search/History,
sample metadata, exports, source preparation, Task Hook preview and live
submission. It also precedes a DFF handoff made through one of these six
skills. Check each separately invoked dependency skill's own code; do not
enable all six profiles for a request involving only one skill. The common
DFF task remains a separate workflow; this table supplies no profile for
employee Absence Recordings or another unlisted task.

Offline explanation, planning or local source editing can proceed with the
prerequisite recorded as unverified. Such work does not authorize a live
operation or a profile change. Before entering a live branch, complete the
check above. Read-only task rule graphs only inspect this prerequisite; a
blocked lookup never writes a profile as part of Task Hook validation.

## Offline Absence Readiness Verification

Pass captured responses from the existing core provider to
`python3 pillars/hcm/workforce-absence-management/absence/scripts/verify_redwood_readiness.py`
through standard input:

```json
{
  "profileCode": "ORA_ANC_TYPES_VBCS_UI_ENABLED",
  "definition": {"ProfileOptionName": "ORA_ANC_TYPES_VBCS_UI_ENABLED"},
  "sitePages": [{"items": [{"LevelValue": "SITE", "ProfileOptionValue": "Y"}], "count": 1, "offset": 0, "hasMore": false}]
}
```

Only the six mapped Absence profile codes are accepted. The verifier makes
no external calls or writes. It returns `enabled` only for exact, complete
Site Y evidence, `not_enabled` for a complete empty collection or non-Y value,
and `unresolved` for malformed, mismatched, ambiguous or incomplete evidence.
Exit code 0 means enabled; exit code 1 stops readiness. A failed provider read
remains `lookup_failed`; do not pass partial evidence as a successful read.

## When the Site Value Is Not Y

When the exact definition supports Site but its configured Site value is
`N`, blank, another value, or absent, pause the Absence operation and tell
the user which Redwood page is not enabled at Site level. Offer to set only
that profile's Site value to `Y` through the selected core provider.

Before offering a write, let the provider verify
`SiteLevelEnabled=Y`, `SiteLevelUpdatable=Y`, and the caller's
`FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV`. If the definition is missing or
ambiguous, the Site level is unsupported, the response is malformed, the
read fails, or the write privilege/update flags are unavailable, report the
precise blocker. Do not treat a failed read as a disabled profile, create a
profile definition, alter definition flags, or request approval for an
unsupported write.

The provider selects an update of the existing `SITE` child or creation of
the missing Site value and validates its current resource key and payload.
Present the exact environment, profile code, Site level, current value
(explicitly show "not configured" for a missing child), requested `Y`, and
the provider-resolved method, endpoint and immutable payload. Obtain explicit
confirmation immediately before that write. Approval for the Absence task,
an import, or another profile does not approve this change.

For example: "The Absence Reasons Redwood profile
ORA_ANC_REASONS_VBCS_UI_ENABLED is N at Site level in <environment>. Set its
Site value to Y?" Include the exact provider-resolved request with that
confirmation; the example alone is not an execution approval.

After approval, delegate the one selected value change to the provider and
re-read the configured Site value. Resume the Absence workflow only after
the read verifies `Y`. If the user declines, leave the profile unchanged and
stop the live Absence operation. On a failed, uncertain or partial mutation,
retain diagnostics and reconcile through the provider; never retry a write
automatically. Do not combine profile enablement approval with the later
Absence Data Loader or DFF approval.

After a successful profile-value change, tell the user to sign out and back
into Fusion to see the change in their next session, following the current
core provider's post-mutation guidance. Site readiness is not evidence that
the user has the requested Absence task's write privilege or that its page
and data acceptance checks have passed.

## Evidence and Source

Persist the invoked skill, environment, exact profile code, Site scope,
observed value or missing-child state, read outcome, check time, and core
artifact references in the invoking skill's project validation artifacts.
When changed, retain the exact approved delta and verified result separately.
Record failures with their class and next action; exclude credentials and
tokens. The task-local CHECK_REDWOOD_PROFILE node returns `enabled` only
for verified Site `Y`; `not_enabled`, `unresolved`, and `lookup_failed`
all lead to the existing issue path. After an approved external enablement,
rerun the entry check before restarting the task graph.

The six code mappings and Site `Y` requirement come from the user's supplied
Absence prerequisite. Global Human Resources' Manage Administrator Profile
Values and Position Budgets demonstrate delegation and re-read gates; the
stable technical contract is the existing core Profile Options provider.
