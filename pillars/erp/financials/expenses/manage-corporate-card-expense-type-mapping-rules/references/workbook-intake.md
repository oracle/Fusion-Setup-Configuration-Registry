# Workbook intake

Workbook and preview destinations must be separate new paths under the selected
initialized project's artifacts directory. Completed or mismatched project state,
symlinked paths, existing workbooks and existing preview directories are rejected
before generation. Choose a new preview directory for every generated workbook.

Always **generate and give the implementor a fresh input workbook** before asking
them to enter setup information. Do not offer a static workbook with hardcoded
lookup choices. The generated workbook follows the report-template greyscale
pattern: dark grey title, light grey row-4 headers, literal text input from row 5,
500 prepared input rows, frozen headers and no Operation column.

The input sheets are Mapping Rules and Code Mappings. Lookup Types, Source Codes,
Card Expense Types and Description Languages show generated reference choices. Dependent dropdowns on
Code Mappings select only codes belonging to that row's Source Lookup Type.
Description Language is required whenever Description is supplied. Its dropdown
uses that existing rule's captured translation keys, independently read from the
exact baseline; these are not the environment's installed-language inventory.
The workbook contains no credentials, environment URLs, internal source links,
commands or embedded network connection. It is a snapshot; an offline workbook
does not fetch Fusion data itself.

1. Select the initialized project and environment through the active workflow.
   Export the exact task's current data and template through
   shared.setup-export.task-level-export. Keep both under project exports.
2. At the declared reference-refresh step, run scripts/refresh_references.py with
   --repo, --properties, --environment, --baseline and a new project artifact
   --output. Pass --source-lookup-type with the one exact Expenses-owned type
   for a scoped workbook. The reader verifies complete source-code coverage
   across both supported views. Source codes requiring unverified effective-date
   context are excluded from dropdowns and blocked if entered manually. It also
   checks the card-type management and all-rows
   finder populations and uses the active finder for default choices. Mapping
   targets use enabled card types. --dry-run shows the read plan.
   This uses only the selected core OAuth and REST client and GET operations.
3. Invoke scripts/intake_workbook.mjs through the installed spreadsheet skill's
   bundled Node and artifact-tool runtime with --references, --baseline,
   --environment, --output, --preview-dir and --python. For Create use the
   observed export's Python executable and pass the verified capture context
   in [Create qualification](create-workbook.md). Keep sibling
   scripts/workbook_languages.py available. It validates the baseline hash
   and derives the language choices locally. Use
   --model for a correction copy.
   Render and inspect every sheet, then provide the actual XLSX link.
4. When the implementor returns it, refresh the task baseline and references.
   Run scripts/workbook_intake.py with --workbook, --baseline, --references,
   --environment and a new --output. Reference sheets inside the uploaded
   workbook do not establish target validity. Report issues by sheet and row.
   Refresh the same source type on return. Exact ZIP preflight checks every
   transmitted rule and mapping, including a default carried forward unchanged.
5. Accept an updated workbook or chat corrections, preserving valid fields.
   Chat corrections must produce a canonical correction workbook that is
   reparsed; do not erase structural/formula errors by editing only parsed JSON.
6. A validated result contains operations for the portable FSM adapter and a
   separate requestedDescriptionEdits list. A named-language request is retained
   even when its text matches the root view value. Never drop that list or treat
   it as an ordinary default edit.
   An empty workbook is needs_input; identical values are no_change. Neither
   status authorizes an import. Stop and return those statuses without packaging.
7. Use scripts/prepare_candidate.py for validated requests only. It revalidates
   the original workbook and fresh snapshot itself; callers cannot bypass
   preflight by supplying edited result JSON. Build with the exact exported
   template and verify the package. Existing default and existing mapping edits
   compile with a complete baseline-derived translation preservation closure;
   exact preflight independently recomputes it. One existing-parent request with
   an explicit existing Description Language instead uses the supported
   [Description compiler](description-workbook.md), complete final TL state and
   standard validation proof. Grouped Create uses the verified-language and
   exact-ZIP proof path described in [Create qualification](create-workbook.md).
   Route results marked `ready_for_governed_preflight` through the active Run
   Book and Data Loader for candidate-specific approval. Clear and mixed
   requests stop.

Name and Source Lookup Type identify a rule. A new mapping needs its new header
in Mapping Rules; existing parents may be resolved from the baseline. Existing
blank values preserve the target. Leave both Description and Description Language
blank to preserve translations; a language alone needs correction. Exact Clear
requests removal of an existing optional value, subject to separate null and
candidate qualification; the staged ordinary compiler rejects it. New rule default
is MISCELLANEOUS only when that code is currently eligible. New blank mapped
target remains unmapped. Preserve leading zeros by entering codes as text.

Do not collect application IDs, audit fields, direct translation rows, SourceLang, deletion flags,
program assignments or report-template mappings. The importer resolves EXM
application short names to internal IDs. Retain legacy destination domains on
Edit. New rules serialize the source-backed EXM_CARD_EXPENSE_TYPE domain.

Reconcile each approved import with a fresh exact-task export. Nonproduction
verification covered Create, existing default and mapping-target updates, and
an explicit-language Description update within its bounded restoration scope.
Use a fresh export and workbook for a separately approved reversal of an
existing field change. Keep newly created records unless a separate governed
workflow establishes and approves their removal.
