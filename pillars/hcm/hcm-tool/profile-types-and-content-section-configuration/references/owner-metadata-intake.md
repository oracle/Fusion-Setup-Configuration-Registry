# Resolve the owning profile type from GET and approved answers

The empty native template supplies structure, not configuration data. For a
new section, populate exactly one `HRT_PROFILE_TYPES_B.csv` owner row from the
declared Profile Types GET, supported mappings, and any approved answers or
explicit skill defaults. A populated owner-reference ZIP is **not required**.
This profile-type owner is distinct from a model section's corresponding
Person **section** prerequisite.

## Read once through the declared route

Use `core.fusion-api.rest-api-client` at the workflow's reference-lookup step:

```text
GET /hcmRestApi/resources/11.13.18.05/talentProfileTypes/{ProfileTypeId}?onlyData=true
```

Pass the actual item response, or a completely paginated collection containing
one exact matching row, as `--profile-types-response`. Require the independent
ID/code to match the seeded target. Do not fabricate a response from a request,
retry unsupported projections, or export current data to obtain missing fields.
Missing, conflicting, ambiguous or incomplete identity evidence blocks resolution.
Keep raw responses in temporary storage; audit their provenance without secrets.

## Resolve field by field

`scripts/resolve_profile_type_owner.py` is the shared local resolver used by
the builder and the independent owner-parent validator. It never calls Fusion.
Native column presence or XML type information alone does not prove a field is
mandatory. Its preparation requirements must not be described as Oracle's
mandatory-field contract.

| Native owner field | Resolution and user interaction |
| --- | --- |
| ProfileTypeId, ProfileTypeCode | Exact independently returned GET identity; users cannot override it through owner answers |
| ViewInstanceName, GroupingKey | Structural values `ProfileType` and the verified profile code |
| Description | Owning profile-type display name: preserve a nonblank observed value or approved override; otherwise use the explicit seeded-name default below without asking. A blank approved override needs a nonblank answer before import readiness |
| Summary | Preserve returned Summary; leave unavailable text blank with provenance, not a fabricated description |
| ProfileStatusCode | Preserve returned native value or `Status` code; this preparation path supports A/I and rejects unsupported codes rather than guessing a mapping. If absent, explain the profile-type status and ask for it |
| AutoCreateFlag | Preserve native value or boolean `AutoCreatePersonProfileFlag` as Y/N; for Person, ask descriptively if unavailable |
| ProfileUsageCode | Derive P for Person or M for supported model types; reject conflicts with observed or approved values |
| DateFrom | Preserve observed date or reuse the approved owner start date. Otherwise ask whether to use today's date or another date; never silently choose today |
| DateTo, ModuleId | Preserve supplied values; otherwise leave optional and blank without asking or inventing defaults |
| PidApprovalFlag | Preserve an observed explicit value; if absent use the configured skill default Y without asking. An explicit approved override takes precedence |
| Other native fields | Preserve supported directly observed native values. Unavailable optional values remain blank and are disclosed; do not infer values from unrelated fields |

The user-configured English `Description` defaults are:

| Verified ProfileTypeCode | Description default |
| --- | --- |
| PERSON | Person |
| JOB | Job |
| POSITION | Position |
| ORGANIZATION | Organization |
| TEMPLATE | Template |
| REQUISITION | Requisition |
| PREREQUISITE | Prerequisite |
| GUIDE | Guide |

Use this allowlist only after the exact seeded ID/code passes the GET identity
check. Do not title-case arbitrary/custom codes, infer a name from `Summary`,
or change any other owner attribute as part of this name default. The mapping
applies when GET `Description` is absent, null or whitespace-only, not when a
nonblank observed or explicitly approved name is available. Do not replace
localized/customized observed names. Record `configured_skill_default` with
`source_attribute=ProfileTypeCode` and `default_is_observed_state=false`, and
show the name in preview. This is a preparation default, not proof of the saved
name or an Oracle universal default. Strict preparation and validation reject
a missing name column or blank resolved name; an explicitly approved blank
prompts for the owning profile-type display name with the mapped suggestion.

The `PidApprovalFlag=Y` default is skill configuration, not an Oracle default
or observed saved state. It is not the section's `ApprovalRequiredFlag`.
Do not map that section approval flag to the owner's flag. Do not convert
null Include* values into invented Show* flags or use unverified aliases.
The approved section description belongs to the section, never automatically
to its owner Description. Section activation and owner DateFrom are distinct.

Pass existing approved owner answers separately through `--owner-values-json`:

```json
{
  "DateFrom": "2026/09/30",
  "PidApprovalFlag": "Y"
}
```

These are illustrative values, not dates to reuse in other requests. The file
contains only actual approved answers, not invented GET data. Explicit approved
answers take precedence over observed writable values, then supported skill
defaults apply. Explain any overrides or defaulted/unobserved values in preview;
do not silently expand section scope or claim all saved owner settings are
unchanged. Unknown saved-state completeness remains unknown.

## Ask only what is still needed

The resolver returns `status=needs_input`, descriptive `questions` with
supported suggestions, provenance and warnings when a preparation value is
unresolved. Reuse prior answers. Example: “The profile-type start date tells
Fusion when the Person profile type is effective; it is not the section's
start date. May I use today, YYYY/MM/DD, or another date?” Explain status and
automatic Person-profile creation similarly when genuinely missing. Never
ask for optional DateTo/ModuleId, ask again for the configured name or approval defaults,
or ask the user to supply technical identity evidence that a GET must resolve.

After answers are resolved, dry-run the builder with `--require-import-ready`,
then create the candidate and run `validate_fsm_owner_parent.py` against the
same empty template, independent GET and approved answers. Require exactly one
resolved owner row, unchanged native structure and consistent child keys.
Strict preparation stops before writing an unresolved candidate; draft mode
retains `import_ready=false` and actionable questions. Local readiness is not
execution approval or proof of live acceptance.

## Optional native-reference compatibility

If a trusted current populated native archive is already supplied, the optional
`--owner-reference-zip` mode may copy its exact owner row unchanged after identity,
header and environment checks. Do not require, automatically acquire, or promise
such an archive. Do not mix this preservation mode with owner-value overrides.
`extract_owner_profile_reference.py` remains an optional inspection helper;
its JSON is not a substitute for an archive in that optional mode.

Keep provider, duplicate, model-parent, Person subscriber-selection, immutable-preview
and Core Data Loader approval gates. Present the resolved parent values and
their provenance with the exact candidate before approval. After submission,
wait for bounded terminal status, inspect detailed logs, and use the declared
readback route; do not equate aggregate success with successful section creation.
