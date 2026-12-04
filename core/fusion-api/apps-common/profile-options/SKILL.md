---
skill_id: "core.fusion-api.apps-common.profile-options"
name: "Apps Common Profile Options"
description: "Read effective Oracle Fusion profile values and manage configured profile-option values through the supported Application Common Features REST resources."
layer: "core"
pillar: "Core"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "Central platform team"
version: "0.2.1"
inputs: ["fusion_environment_context", "profile_option_request", "execution_options"]
outputs: ["execution_result", "diagnostics", "audit_summary"]
depends_on: ["core.fusion-api.rest-api-client"]
uses_core: ["core.fusion-api.rest-api-client"]
persists_project_state: false
workspace_outputs: []
applicability:
  industries: ["All"]
  countries: ["All"]
  fusion_releases: ["Current Oracle Fusion Cloud Applications release"]
side_effects: ["May read or mutate profile-option values after explicit approval."]
required_privileges: ["FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV to create, update, or delete profile option values"]
---

# Apps Common Profile Options

## Purpose

Provide focused access to effective and configured profile option values.

Read [profile-options guidance](references/profile-options.md) before acting.
Use `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` with a
relative `/fscmRestApi` endpoint. Validate the profile definition, level,
target, resource key, and body first. Read the current value and obtain
explicit approval before a write; do not retry a mutating request automatically.
Fusion enforces the required write privilege on the approved operation. Follow
the reference's authorization handling; no separate privilege-evidence lookup
or administrator attestation is required. This also applies when a caller
delegates its profile-value privilege check to this skill.

## Preflight and Error Handling

Preflight the environment, authenticated identity, profile definition, level,
resource key, body, and approval gate. Successful login or reads do not prove
write authorization; absence of separate privilege evidence does not prove a
missing privilege or block an otherwise valid, approved write. Stop on an
actual authorization failure and report the observed response. Classify failures under
`governance/error-handling-guidelines.md`; redact credentials, bearer tokens,
headers, and sensitive profile values from diagnostics.

After a successful create or update, re-read the same configured child resource
and compare the saved value with the approved value. For a delete, verify
absence through the selected child collection. Report a failed or mismatched
read-back as unverified; do not repeat the write automatically.

## Post-Mutation User Notification

After a successful create, update, or delete of a profile-option value, inform
the user that the change is effective immediately but is visible only in their
next Fusion user session. Tell the user to re-login to Fusion to verify that
the change is effective.
