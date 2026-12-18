# Bulk period-profile creation

Create several new user-defined profiles in one native FSM ZIP using the same preparation and Data Loader workflow as single-profile creation. This adds create cardinality; updates, replacement, clearing, delete, rename, seeded modifications and arbitrary added languages remain unsupported.

## Request

Keep the original single create object, or supply exactly this envelope with one or more complete objects:

```json
{
  "profiles": [
    {
      "operation": "create",
      "calendar_choice": "Accounting Calendar",
      "header": {
        "Name": "Example Accounting Profile",
        "StartDate": "2028/01/01",
        "TimePhaseCode": "G"
      },
      "groups": [{"NumOfPeriods": 1, "current": true}]
    },
    {
      "operation": "create",
      "calendar_choice": "Project Accounting Calendar",
      "header": {
        "Name": "Example Project Profile",
        "StartDate": "2028/01/01",
        "TimePhaseCode": "P"
      },
      "groups": [
        {"NumOfPeriods": 2, "current": false},
        {"NumOfPeriods": 1, "current": true}
      ],
      "source_language": "American English"
    }
  ]
}
```

These are synthetic examples. The first profile omits source_language and uses the target's single base language; the second explicitly selects a returned business-language label. The example label is not a runtime alias. See [language resolution](language-resolution.md) and supply --language-lookup for labels/defaults to preparation, task evaluation and readback. Every resolved self-source pair must still be demonstrated by the qualified target baseline. An explicit native code may continue using that baseline alone. No project-language fallback applies. Retain the user's actual calendar choice separately for each profile; do not synthesize it from TimePhaseCode. Pass --calendar-lookup <calendar-lookup.json> to preparation, native validation, task evaluation and readback. Acquire that evidence first through [calendar lookup](calendar-lookup.md). The returned meaning resolves each original calendar_choice; header.TimePhaseCode may be omitted and derived or explicitly supplied and checked. Every entry uses the same field validation and derivation as a single create. Description and EndDate are optional new-create fields; omissions become empty cells.

The preparer validates the entire batch in memory, checks all baseline and batch identity collisions, then writes one ZIP only when every profile passes. No existing rows are copied into it. A later invalid profile blocks the whole output; diagnostics identify its one-based PROFILE_index and check code. Names must be unique, including conservative trimmed/case-folded ambiguity checks. Each parent has independent relative positions, exactly one current group and both boundary rows. Repeated positions across different parents are valid.

## Local checks

Use scripts/prepare_import.py with the original --request file and --dry-run first. The request can now contain the envelope above. Existing output and project-path protections apply to the entire package.

For scripts/validate_import.py on a multi-parent archive, use --calendar-choices-json instead of --calendar-choice:

```text
--calendar-choices-json '{"Example Accounting Profile":"Accounting Calendar","Example Project Profile":"Project Accounting Calendar"}'
```

The mapping must cover every exact parent Name with no extras. This is retained choice evidence, never an instruction to modify native rows. The report includes profileCount, calendarChoices with one-based profileIndex, and native preparedRows. A one-profile report also retains calendarChoice for compatibility.

## Runtime

After core.data-loader verifies its persisted preflight and final immutable ZIP, resolve core.data-loader.task-hook data-load. Use scripts/evaluate_task_rules.py with the returned --route-plan, exact --archive and core-verified --archive-sha256 plus the qualified request/template/baseline and lookup evidence. It applies every domain rule to every profile and returns ordered ruleResults and taskRuleEvidence. It performs no network or submission operation. See SKILL.md and maintenance-handoff.md for the full active workflow.

Core Task Hook builds the real preview using finalData.archiveSha256 and the evaluated ruleResults. Show sourceLanguages label/code, origin and policy with core's prescribed approval Markdown unchanged. After approval the owner invokes approve-data-load-preview, verifies the same immutable ZIP, and passes the unchanged returned taskValidationEnvelope to core.data-loader's retained-preflight submission. Never fabricate envelopes, duplicate approval, regenerate the archive after approval or use a different importer.

One ZIP does not establish atomic Fusion persistence. Do not skip invalid profiles, silently split loads or replay a partially successful batch.

## Independent verification

Only after a separately requested verification, terminal import success and row-error inspection, acquire a fresh complete populated export through shared.setup-export.task-level-export and its approval workflow. Then compare supplied contents locally:

```text
python3 scripts/verify_readback.py --project-root <selected-project-root> --calendar-lookup <calendar-lookup.json> --template <template.zip> --baseline <before.zip> --request <request.json> --readback <independently-acquired-after.zip> --environment <selected-https-origin>
```

For catalog-based resolution, also pass --language-lookup <current-language-lookup.json> and --preparation-report <original-preparation-report.json> so a changed base cannot reinterpret the approved request.

This compares every requested parent, detail and translation, plus every baseline row, ignoring export row order. Missing or changed rows produce a nonzero mismatch result. Additional translation copies for requested new profiles are accepted only when every field except Language exactly matches the requested self-source translation, the language token is nonempty ASCII alphanumeric with at most four characters, and the profile/language key is unique. Additional rows on existing profiles, changed content/source language and every other unexpected row still fail. Malformed relationships and duplicate keys block before comparison. The report lists accepted copies in additionalTranslationCopies and sets languageCatalogValidation to not_checked; it does not certify which languages are installed or whether all installed languages received rows. This content policy uses no fixed language list. Concurrent unrelated changes also produce a mismatch for investigation. A matched supplied file cannot prove its independent acquisition, freshness, job status or row-error outcome. Calculated ranges remain consistency checks; no stored-offset fields are exported.

## Acceptance status

Local bulk checks and installed Task Hook CLI integration tests with synthetic archives are available under noship/tests. They prove local package and installed-interface compatibility only. Source verification for supported operations, or an explicit approved disposition of specific remaining source limitations, plus approved non-production bulk submission, terminal row errors, independent readback and applicable UI acceptance are required before production readiness can be claimed. The disposition must identify scope, evidence and re-review triggers; it does not establish source closure or waive runtime/merge approvals. Retain audit decisions and acceptance evidence in the selected project workspace.
