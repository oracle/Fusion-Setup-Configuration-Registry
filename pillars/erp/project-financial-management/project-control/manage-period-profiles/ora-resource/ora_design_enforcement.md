# Manage Period Profiles: Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and scope | Resolve target, operation, new/existing/seeded state and exact identity. |
| 2 | Complete preserved state | Validate fields, dates, ordered groups and translations; compare before/after. |
| 3 | Route and recovery | Bind creation to the owning Data Loader FSM workflow; replacement is unsupported. |
| 4 | Preview and approval | Owning core.data-loader validates exact native artifact and applies its authoritative Task Hook and approval workflow. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Task Hook runtime input authority | Error |  | Final immutable ZIP, matching core-verified digest or selected data-load plan is unavailable/inconsistent | Complete core preflight first; evaluate only the exact final artifact and qualified independent evidence | No |
| Bulk create | Error | find_period_profile_by_exact_name | Any proposed profile fails a field, reference, language, grouping or retained-request check; or a proposed identity collides within the batch | Block the whole local package/preview. Submit one validated native package through the owning core workflow; never silently skip invalid profiles or split approval. Local all-or-none validation makes no claim of atomic Fusion persistence | No automatic correction or partial submission |
| Profile operation | Error | find_period_profile_by_exact_name | Complete create-collision result or preservation baseline unresolved, or requested new Name already exists | Verified absence is a valid create result; prepare only a new custom N profile and preserve every preexisting profile | No automatic identity correction |
| Translations | Error | resolve_period_profile_languages | Unsupported or ambiguous language | Resolve supported language | No substitution |
| Native import at Task Hook runtime | Error | find_period_profile_by_exact_name | Exact task/target/context, current native schema, qualified baseline, valid final archive, ready graph or retained core preflight is missing/invalid | Finish collection/preparation and owning core preflight first. Return evaluated rules before Task Hook preview and approval; unsupported operations remain refused | No |
| Changed group count or anchor | Error | find_period_profile_by_exact_name | Existing child removal can commit before incoming materialization; successful recovery not proven | Refuse replacement; do not remove existing groups | No |
| Rename, clear, seeded modification or partial groups/translations | Error | find_period_profile_by_exact_name | Outside the supported create scope | Use a separately supported workflow | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_period_profile_by_exact_name | Every profile operation | Exact complete target state | ora_reference_lookups.md |
| resolve_period_profile_languages | Translation supplied | Exact demonstrated self-source code pair for bounded creation | ora_reference_lookups.md |

FSM and CSV describe the same native package, with ASM_SETUP_CSV_METADATA.xml, PJO_PERIOD_PROFILE.csv, PJO_PERIOD_PROFILE_TRANSLATION.csv and PJO_PERIOD_PROFILE_DETAIL.csv. Preserve native member names, header order, metadata and quoting; header identity Name, detail identity parent Name plus FromAnchorPosition, translation identity parent Name plus Language. No CSV delete instruction is established. FSM/CSV import registration does not establish safe production execution; export support is separate. ESS is a supporting FSM stage with no standalone job selected. Direct REST CRUD, FBDI and HDL contracts remain unresolved and unselected. REST transport for FSM is not direct profile CRUD.

## Native FSM maintenance handoff

Acquire qualified template/baseline and reference evidence and prepare locally first. Use core.data-loader for source/mapping, authentication, configured-target, privilege and Run Book preflight. Only after core verifies its persisted preflight and final immutable ZIP should the owner invoke core.data-loader.task-hook data-load for PJO_MANAGE_PERIOD_PROFILES, Manage Period Profiles and the actual positive task sequence.

Evaluate the returned graph in prerequisite/transition order against that exact final archive and qualified independent request/reference evidence with scripts/evaluate_task_rules.py. Verify its digest matches core's final artifact digest. Check every proposed profile, all groups/translations and complete reference evidence; no first-row-only passes. Unknown sources/actions/nodes, changed intent or expired qualification block before preview. Return one ordered ruleResults entry per selected resource, with sanitized taskRuleEvidence hashes. The evaluator performs no network call, preview, approval or upload.

The owner calls Task Hook build-data-load-preview with evaluated ruleResults and finalData containing the final archiveSha256. Core obtains and retains its real preview and Run Book binding. After the exact-preview approval it calls approve-data-load-preview and verify-approved-data-load-archive on the same unchanged ZIP, then passes the returned taskValidationEnvelope unchanged to core.data-loader's retained-preflight submission. Never manufacture an envelope, substitute direct Task Validator calls, duplicate approval or add an alternate importer. Recheck reference/current-use evidence before preview/approval; corrections require fresh validation. After approval core uses only its retained artifact and approval-bound metadata, without source regeneration or reference-rule reruns.

Core recognizes ASM_SETUP_CSV_METADATA.xml, selects FSM and its registered UCM account and owns upload/initiation. Do not invent a business-object discriminator or direct profile CRUD endpoint. Return accepted initiation immediately; status and independent readback follow later explicit verification requests. A ready graph alone is not submission or business verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PP_DESIGN | step | 50 | design_enforcement | passed->PP_GATE;issues->PP_ERROR | PP_DEFAULT | stop | Task Hook evaluation after core preflight and data-load plan resolution after final-archive, reference and default verification |
