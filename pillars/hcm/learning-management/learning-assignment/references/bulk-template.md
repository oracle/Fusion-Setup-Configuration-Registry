# Bulk assignment workbook

Offer `assets/learning-assignment-profiles-intake.xlsx` from the Learning Assignment
area. This is business intake, never a Data Loader payload or approval artifact.
The shared `profile-workbook-schema.json` defines its headers, field guidance and
supported business-choice labels for both the generator and intake reader.

## Layout and compatibility

- Profiles: one row per intended profile, with a user Assignment Name, existing
  Learning, Assignment Type and optional Start Date, Note and Assign As.
- Audience: one or more rows linked by Profile Reference. Preserve each method,
  identifier, attachment selection and Include Manager choice. Repeated references
  on this sheet combine criteria in one profile; do not split a mixed population.
- Processing: Once/Continuous, withdrawal policy, initial deadline and the
  separate conditional deadline for future entrants. Date and quantity/unit
  columns complement the legacy written Due Rule and Rules in Natural Language.
- Renewal and Validity: optional structured business inputs. Interpret them via
  profile_renewal and profile_configuration under their existing contracts.
  Written instructions remain supported. Never silently prefer structured data
  over conflicting written instructions or discard a populated field.
- Validity's appended Earlier Completion Expires column retains the existing
  completion policy (`expire_current`) for reassignment. Omit it for Don't
  reassign. A due-date choice is Required only; renewal-derived expiry needs
  renewals. The configuration owner still validates the complete rule group.
- Instructions, Field Guide and Choices: reference-only sheets. Their cell values
  cannot attest current metadata, identity, privileges, defaults or approval.

Event is a supported Learning Type. Its Processing inputs must use Once and,
when Required, On a specific date. Continuous, relative deadlines and Event
renewals remain blocked; preserve conflicting written instructions for correction.

Supported sheet names and column positions are retained. Version 4 removes the
Related Materials sheet and its guidance and choices.
Older workbooks with short headers and no Validity sheet remain accepted as
intake drafts. Unknown sheets still raise a finding. The reader accepts Excel
numeric dates for all declared date columns and positive numeric quantities while
continuing to reject numeric identifiers that may have lost leading zeros.
`business_requests` keeps Assign As and advanced choices in pending_interpretation,
with original sources, and retains Processing/Renewal/Validity configuration_inputs.
Resolve these through the existing connected owners before Core capture. This
reader does not construct a native configuration or claim a Draft is load-ready.

Missing conditional answers remain follow-ups after verified effective defaults.
A Required assignment needs a complete initial due rule. Required Continuous also
needs its later-entrant rule; Once has neither later-entrant settings nor a stop
policy. Voluntary has no due rules or renewals. Include Manager controls a
criterion, not a global exclusion from other selected hierarchies; verify and
report overlaps. Unsupported audiences and unqualified advanced scheduling retain
their blockers, including when an older workbook requests them.

For Worker assignment filtered lists, select **Worker assignment filtered list**,
put the existing list name or native decimal list number in **Reference**, and
optionally choose **List name** or **List number** as Identifier Kind. A blank
kind checks both and preserves ambiguity. Follow [the Worker list contract](worker-filtered-list-contract.md)
for actual access, applicability and native dynamic preparation.

Related Materials files and URLs are unsupported and are not included in this workbook.
An older Related Materials sheet is flagged as unsupported; resolve that scope before loading.

## Dropdowns and current choices

For **Analysis report criteria**, Reference accepts an exact report name or full
catalog path. Choose **Report name** or **Report path**; blank infers a path from
its leading slash. The parent must exactly match the current configured folder.
Keep the original spelling and spaces. IDs, browser URLs and nested subfolder
search are unsupported. The resolver verifies the reference before creating the
native name-only criterion. Selecting the same report by name and by path is a
duplicate, not two audiences.

The reusable blank template contains supported **business intent** dropdowns;
they are not a cached tenant lookup. Assign As has no invented environment list.
Leave it blank for the normal skill selection when the environment is unknown.
Version 4 marks dropdown headers green, freezes Profile Reference as well as
headers, and keeps all data rows blank. Dropdowns cover rows 2–1000. Field Guide
and Choices explain conditional fields without requiring users to enter raw codes.
Processing Frequency is supported for Continuous using fresh current choices or
the validated Default on omission under [frequency preparation](profile-processing-frequency.md).
Evaluate As uses [secured selection](profile-evaluate-as.md): accept name, number,
work email or PersonId, or default to the verified logged-in user; eligibility
and effective audience context must pass before review. A frequency setting
does not establish an exact execution time.

When the active workflow selects target-specific template preparation, complete
its project/Run Book/target/readiness checks and only the declared current
Describe/LOV reads from `ora_reference_lookups.md`. Keep observations in private
runtime storage. The generator performs no network or authentication operations.
Supply the fresh owner observations with:

```text
node scripts/build_profile_workbook.mjs --output <new-private-copy.xlsx> \
  --choices-json <private-current-observations.json> \
  --expected-origin <selected-https-origin> \
  --expected-principal <current-principal-binding> --product-date YYYY-MM-DD
```

The observation format is:

```json
{
  "origin": "https://synthetic.example",
  "principal": "SYNTH-ADMIN",
  "product_date": "2026-11-03",
  "observed_at": "2026-11-03T10:00:00+00:00",
  "choices": {
    "assignAs": {
      "complete": true,
      "choices": [{"code": "SYNTHETIC", "meaning": "Example department"}]
    }
  }
}
```

This is a synthetic shape example, not live evidence. The host owns provenance
and authorization; a caller-written JSON file is not proof of a real read.
The generator checks exact expected origin/principal/product-date bindings,
aware timestamps no older than ten minutes, complete nonempty observations and
unique meanings/codes. Assign As and Processing Frequency display current meanings.
Other fields retain canonical business labels using the existing source-qualified
code mapping or exact meaning aliases. Renewal rule/timing, validity begin/anchor,
prior-completion policies, month and unit lists can also be narrowed using current
observations. Due-mode aliases translate Relative/Specific date meanings.
Unreleased
processing/due modes are omitted. Missing observations do not fabricate a tenant
list; retain the generic intent choices or a blank target-only field. Scheduling
choices require frequency preparation/capture/readback; Evaluate As separately requires its secured selection observation.

Returned workbooks always require fresh lookup/identity/default validation at
load preparation. Workbook Choices values and validations are user-editable and
never become authority. Do not commit a target-specific workbook or observations
into reusable skill assets or project artifacts. Keep the checked-in template
generic. Update the schema, generator, reader, instructions and tests together.

## Local generation and verification

Use the bundled artifact-tool runtime (not repo dependencies). `--help` documents
arguments. `--dry-run` validates paths/options without writing or calling Fusion.
Output paths must not already exist. Build a fresh path, render every sheet with
`--preview-dir`, verify blank data rows and dropdowns, then replace the reusable
generic asset only after checks pass. `NODE_PATH` can point to the bundled
node_modules; the generator resolves artifact-tool through Node's package resolver.

For **Learning assignments filtered list**, enter its exact existing list name or
native decimal list number in Reference. Use [the Learning list contract](learning-filtered-list-contract.md)
for current selection permission and active Learning Records / Learning Audience
eligibility. Each row remains a dynamic native criterion; multiple lists and
combinations with Worker lists use the same Profile Reference. Do not supply a roster.
