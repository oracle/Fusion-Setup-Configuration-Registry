# Disabled unified catalog profile: enable or continue

Profile: `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD`.

This user-requested policy distinguishes feature readiness from load permissions.
It supersedes the unconditional interpretation of the Events Design Rules profile
row for the narrowly defined Public Draft create case below. The requirements still calls
for Y for unified catalog/CAP administration. Continuing with N does not satisfy
that requirements acceptance outcome and is not proof of backend support with N.

## Required dialogue

Read current Site and effective values through the profile-options owner. If both
are N, explain these alternatives and ask the user to choose; never preselect
continuation on their behalf:

| Choice | Expected experience and limitations |
| --- | --- |
| Enable first | Enable the unified Redwood catalog listing and its CAP-based administration workflow after required CAP/security and enablement prerequisites. Verify intended-administrator access. Setting Y alone does not activate events, enroll learners, create audiences or repair search indexing. |
| Continue without enabling | Leave the profile N and attempt only Public Draft creation through Data Loader. Do not promise the unified catalog experience, certify unified CAP-based administrator access, or guarantee catalog/search visibility. Verify persisted Draft and activities independently. Fusion may still reject the load; stop and report its diagnostics. |
| Stop | Retain the proposal and current settings. |

Suggested question: “The unified catalog profile is off. Enable it first, continue
with Public Draft creation acknowledging the listed catalog limitations, or stop?”
This is a feature-scope choice, not Data Loader approval.

Enable first routes to the profile-options owner for prerequisite validation,
exact Site N-to-Y preview and its approval/readback. Do not request approval for an
unqualified environment-wide change or toggle it automatically.

## Retained continuation decision

Only after explicit user selection retain at request top level:

```json
{
  "catalog_profile_decision": {
    "profile": "ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD",
    "choice": "continue_without_enabling",
    "user_confirmed": true,
    "observed_values": {"site": "N", "effective": "N"},
    "acknowledged_impacts": ["unified_catalog", "cap_administration", "catalog_visibility", "backend_enforcement"]
  }
}
```

Keep `scope.unified_listing=true` so observation and the failed prerequisite stay
visible. Recollect evidence against the changed request fingerprint; never edit
saved bindings to manufacture current evidence. Changed settings, incomplete or
expired evidence, wrong targets and absent acknowledgement do not qualify.

`event_catalog_choice.defer` annotates only the fresh profile-N finding as
`feature_deferred_by_user`. Its status remains `missing`; it is never rewritten
as satisfied. The final report, Task Hook warnings and business preview disclose
all limitations. Core's existing exact-load approval is still required and binds
the retained request/evidence. Changed decisions invalidate the live session.

No waiver applies to functional or data access, CAP identity/permissions, loader
registration, required fields, schedules/resources, explicit owner denials or
backend failures. This increment supports only Public Draft creation; activation,
Private audiences, updates and other tasks retain their own prerequisites.
After success report persisted results separately from deferred UI/CAP-administration
acceptance. Do not automatically enable the profile, run index ingestion, replay
creation, or replace Data Loader with REST.
