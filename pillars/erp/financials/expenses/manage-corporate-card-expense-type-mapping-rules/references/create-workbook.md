# Prepare a new mapping rule from the workbook

Use a single verified Expenses source lookup type. On Mapping Rules, repeat
the exact Name, Source Lookup Type and Default Card Expense Type for each
language you want to describe. Choose a different installed language on each
row. The compiler creates one parent and assigns each literal Description only
to the selected language. A single row can leave both Description fields blank.
Supply each source-code mapping once on Code Mappings.

## Capture the choices

During the selected reference-refresh workflow, use
`scripts/observe_setup_export.py` to observe one approved shared task-data
export. Retain the exact export and observation. Resolve lookup references
with `scripts/refresh_references.py --source-lookup-type`, using that data
ZIP. For installed languages, dry-run `scripts/refresh_installed_languages.py`
and bind the returned plan to the verified setup export observation, current
profile and reviewed read-only reference workflow. Select
`--execute-read-only --workflow-preflight` with that record. The capture
validates each page of the installed language finder.

Use the exact Python executable that ran the export observer for language
capture, workbook generation's `--python` argument, and candidate preparation.
Record `sys.executable` when starting the observer. If the export already ran
and several Python executables are available, check the observation's
invocation digest before starting the read-only capture.

```shell
python3 scripts/select_setup_export_python.py \
  --repo "$FSCR_REPO" --project "$FSCR_PROJECT" --properties "$FUSION_PROFILE" \
  --environment "$FUSION_ENV" --baseline "$CURRENT_EXPORT" \
  --receipt "$EXPORT_OBSERVATION" --candidate-python "$OBSERVER_PYTHON"
```

Read the returned `pythonExecutable` when the status is
`invocation_matched`. The helper compares the supported command and identity
without running the candidate interpreter, authenticating, or contacting Fusion.
Supply another known observer executable if it cannot match. Continue through
the normal capture and provenance checks with the matched executable.

Generate the workbook using `intake_workbook.mjs --installed-capture DIR
--repository REPO --properties PROFILE` and the normal workbook arguments.
The writer replays the capture and renders the verified installed languages
for new rules. Existing rule descriptions keep their per-rule language choices.
Provide this Create-ready workbook when the implementor is adding a new rule,
including a rule with no Description. For intake-only checks, pass the verified
`snapshot.json` using `workbook_intake.py --installed-languages`. This allows the
parser to group repeated rule rows by their distinct Description Languages.

## Verify the candidate offline

Send the original returned workbook to `prepare_candidate.py` with its fresh
baseline, task template, scoped lookup snapshot, `--installed-languages`,
`--installed-capture-result`, `--repository` and `--properties`. The installed
inventory must replay against the same project and baseline. Preflight checks
the exact ZIP's rule identities, application ownership, source and target
codes, every transmitted nonblank default, and complete final translation
state.

The compiler serializes a null root Description and each translation's
SourceLang equal to its Language. In the verified nonproduction Create, the
root displayed a Description from its own translations and the exported
physical translation rows retained their distinct supplied texts. Treat
the root Description as a view projection when reconciling persisted data.

## Run governed Create

After exact ZIP validation, `ready_for_governed_preflight` identifies a
candidate with verified source lookups and a bound installed-language capture.
All eligible source types use the same Create serialization. The compiler
leaves omitted descriptions and blank new mapping targets null and applies
each supplied description only to its selected language.

Live nonproduction evidence covers these cases.

- `EXM_FUEL_TYPE` and `EXM_MC_PRODUCT_CODE` persisted a new rule with
  distinct text for each selected installed language and a populated mapping
  target. Each language row retained its own SourceLang.
- An `EXM_FUEL_TYPE` rule persisted with KO text, a null US Description,
  an eligible `MISCELLANEOUS` default, and a GAS mapping with a null target.

Route the immutable ZIP and normalized blueprint to the active Run Book and
Data Loader Task Hook. Require candidate-specific
approval and compare a fresh exact-task export after execution. Other eligible
source types and input combinations use the same validation and retain their
own live evidence when exercised. Check the Run Book, environment, privileges,
and approval before submission.
