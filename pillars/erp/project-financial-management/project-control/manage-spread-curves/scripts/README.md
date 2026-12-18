# Native Spread Curve helpers

The helpers use Python's standard library. They make no network calls, authenticate no environment and submit no imports. `prepare_import.py` writes an explicitly requested new archive; `validate_import.py` returns findings only.

## Request

Use one `operation: create` or `update` for one or more parents and `rows` keyed by the exact native CSV member names. Values are strings. Create requires Name, StartDate, RoundingFactorCode and all Point1 through Point10; Description and EndDate are optional. Custom classification is blank. The ten nonnegative integer weights need a positive total, with no total-100 rule.

An update request can be as small as:

```json
{
  "operation": "update",
  "rows": {
    "PJO_SPREAD_CURVE.csv": [{"Name": "Example curve", "Point1": "7"}]
  }
}
```

Name matches one exact existing custom curve. Omitted columns and translation rows retain baseline state. Existing translation changes use `PJO_SPREAD_CURVE_TRANSLATION.csv`, exact `PJO_SPREAD_CURVE.Name` and `Language`, plus requested fields. No new translation identity, translated Name change, SourceLang change or clearing is supported. Translation rows in one package must have identical column masks. Supplied self-source create rows align Name/Description with the parent. For updates, simultaneous Description values for the same parent/language must agree; distinct text for other languages is permitted. Other retained or localized descriptions need not equal the parent. Parent Description is a locale-sensitive translation view, so readback checks it against the expected translation values compatible with the before-export alias and compares all translation rows strictly.

To change Description through a business parent row, supply top-level `parentDescriptionLanguage` with one exact installed B/I Fusion language code:

```json
{
  "operation": "update",
  "parentDescriptionLanguage": "US",
  "rows": {
    "PJO_SPREAD_CURVE.csv": [
      {"Name": "Example curve", "Description": "Updated English description"}
    ]
  }
}
```

US is illustrative, not a default. Each changed parent's exact translation in that language must already exist in the complete baseline. Preparation copies the request, maps Description to that existing translation's Description and removes it from the emitted native parent columns. A Description-only parent update therefore emits a Name-only parent row and an explicit existing-language translation delta. The preparation report discloses the mapping. The same language applies across the request; split different language choices or incompatible resulting translation column masks into separate packages.

A simultaneously supplied Description for the same parent/language must match; other languages may carry different text. Missing or invalid language, absent baseline translation, conflicting same-language Description, clearing, rename or changed SourceLang blocks. The original business request and explicit language remain the comparison authority for archive validation, captured validation and independent readback. Include `parentDescriptionLanguage` in that original request within validation/readback context. No runtime rule changes captured values.

A changed Description already present in the native parent CSV remains held with `PARENT_DESCRIPTION_HELD`, even if a matching translation is supplied. The explicit business language does not establish the native importer's session language. Create Description and unchanged native parent Description echoes remain allowed. For direct TL changes, omit the parent Description column to avoid the conservative native text-alias check.

## Reference evidence

For create or a changed scale, include `references.amountScale`. When translations are supplied or `parentDescriptionLanguage` is requested, include `references.languages`. Each contains the selected HTTPS `environment`, the exact `requestPath` declared in the resource's resolver, and `pages` containing actual GET response `items`, `count`, `offset`, `limit` and boolean `hasMore`. All pages are required; no filtered/active-only substitute is accepted. Scale items carry exact `LookupCode` and `Meaning`; language items carry `LanguageCode` and `InstalledFlag` B/I. Do not replace evidence with approval/pass booleans.

The host acquires references through the declared core REST client. The helper checks consistency, exact-code membership and pagination; supplied JSON cannot prove its own authenticity, freshness or privileges. ASM records also cannot prove a complete populated baseline was acquired. The owning export workflow establishes acquisition mode and freshness for every baseline, including empty baselines.

## Inputs and results

Preparation accepts the required selected `--project-root`, `--template`, `--baseline`, `--request`, `--environment`, `--output` and optional `--dry-run`. Template and baseline must have matching full current headers, task, selected environment, release and completed export metadata. ZIP members must be the two native CSVs and ASM metadata. No generated IDs or metadata are allowed. Actual metadata bytes are retained, updates emit sparse columns, and request ISO dates normalize to native slash dates before capture. Output must be a new artifact inside the selected existing project's artifacts root. Project-state identity, traversal and symlink checks run before setup inputs are read, including dry-run; exclusive creation prevents overwrites.

Offline validation accepts `--archive`, `--baseline`, `--operation`, `--environment` and optional `--context`. Context contains `references` and optional original `request` for exact requested-delta comparison. Without the original delta that comparison is explicitly deferred.

Current Task Hook evaluation uses archive mode on the exact Core-prepared ZIP, verified digest and independently qualified request/baseline/reference evidence before preview. The legacy event/context parser is for offline historical fixtures only; current Core does not produce that event and it is never an execution prerequisite.

Results are `blocked` or `locally_valid`, with blocking issues, transformations where applicable, deferred workflow checks and `serverValidation: not_run`. They do not claim Fusion acceptance or successful business verification. Core Data Loader owns source preflight, archive integrity, preview, approval, execution and recovery; the caller evaluates the returned graph against the final ZIP. Later independent task-export readback verifies effective requested and retained state.


Original request rows are copied without mutation; ISO/native dates are canonicalized to YYYY/MM/DD, and a parent Description
update is mapped to its explicit existing translation through the same
nonmutating contract in preparation, offline and captured validation. Create compares all requested parent/translation values and
identities, allowing empty omitted optional new-entity fields. Extra or changed
nonempty values/translation identities block. Update compares the canonical delta
with retained baseline state. `requestedDeltaComparison` is checked only after
successful comparison, failed on mismatch and deferred without original rows.

For execution use the public retained-preflight and Task Hook archive workflow in [the skill](../SKILL.md#validate-and-hand-off). run_load_session.py is an offline intent check only. Core verifies active Run Book, target profile, privileges and the exact immutable artifact.

## Bulk packages

See [bulk import](../references/bulk-import.md). A request has one or more unique parent rows and zero or more children joined by exact parent Name. Every curve keeps the original required fields and restrictions. Create keeps full native headers and exact ASM bytes; update requires identical requested column sets within each CSV, including parent rows. Split differing masks into separate packages. Never fill omitted update cells with blanks. Duplicate/near identities, cross-parent translated-name collisions, orphan children and unrequested rows block the whole package. Shared reference failures are consolidated; per-curve findings include parentRow, and batch findings include member/row. Validation changes no captured values.

## Independent readback

After terminal success and row-error inspection, obtain a separate fresh approved complete populated task export through the owning workflow. Supply an offline context with environment, operation, original request and qualified references, then run:

```sh
python3 scripts/verify_readback.py --project-root <selected-project-root> --baseline /absolute/project/PROJECT/exports/before.zip --after /absolute/project/PROJECT/exports/after.zip --archive /absolute/project/PROJECT/artifacts/proposed.zip --context /absolute/project/PROJECT/artifacts/context.json
```

matched_exported_state compares all requested values and exported retained state, including unrelated parents and translations. For an existing parent with a requested TL Description change, it identifies the baseline translations whose Description equals the before-export parent Description. That after-export parent Description must match an expected post-change Description from the same baseline-compatible language set; no blanket alias exemption applies. For these affected parents, an empty compatible set or an unexplained value blocks. Other existing parent Descriptions are compared exactly against the baseline. This bounds the exported alias without claiming the importer's session language. Every requested and unrelated translation field is still compared exactly. Additional translation rows for newly created parents are counted separately without inferring their origin; unrequested new relationships for existing parents block. The helper does not establish export freshness/authenticity, terminal import success or privileges; it performs no live calls and never runs automatically.
