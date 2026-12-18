# Formula generation context

The deterministic helper resolves and packages inputs. The current Codex
session reads the resulting JSON and authors formula source. No nested Codex
process, model API key, remote AI workflow or new token handling is needed.

## Read contracts

Reuse the parent's
[Formula Type resolver](../../ora-resource/ora_reference_lookups.md):

`GET /hcmRestApi/resources/latest/fastFormulaTypesLOV`

Read every page and require one exact `FormulaTypeName` match. Retain
`FormulaTypeId` and `FormulaTypeName`; never infer a type ID from a template.

Then use the implementation-specific template service:

`GET /hcmRestApi/redwood/11.13.18.05/fastFormulaAssistants/templates`

Read the complete catalog without a Formula Type filter so global language
rows are included. Select starter templates locally using the resolved type.
Check the selected row's `formula_type_id` and `formula_type_name` against the
LOV, require `active_flag=Y`, `systemprompt_flag=N`, nonempty `code`, a positive
`object_version_number` and one unambiguous `template_code` when a template is
used. `rule` contains optional additional instructions. No compatible starter
template is a supported outcome: continue using the language specification,
resolved type contract and user requirement. Record `template: null` and
`template_selection.status: not_available`; never invent template text or a
fingerprint. Ambiguous candidates or an invalid explicitly selected code still
block selection. A null type binding is not proof that a
template matches a resolved Fusion Formula Type. Array responses represent the
service's complete collection; items collections must provide boolean `hasMore`.

The template contract is based on the template endpoint response above. If unavailable,
stop that live route.

## Language specification

The design describes language rules in `FF_FORMULA_TEMPLATES.FORMULA_TEXT`
for active `SYSTEMPROMPT_FLAG=Y` rows, ordered by `SORT_ORDER`, then
`TEMPLATE_ID`. The seed source is `FormulaTemplatesSD.xml`. The user confirms
that the web service supplies both language rules and templates. Read active
rows with `systemprompt_flag=Y` from its unfiltered catalog, take `code` as
language text and concatenate by numeric `sort_order`, then `template_id`.
Record the fingerprint of the ordered rows and assembled specification.
Confirm these fields on the deployed service. Missing rows or a different
shape block generation rather than silently substituting model knowledge.

A hash records contents, not authority. No language specification or customer
templates are bundled with this skill.

## Invocation

Requirements JSON contains `message`, exact `formula_type`, optional
`template_code`, optional `editor_code`, and relevant type-contract/business
details. Requirement text and template code are passed as data, never shell code.

From this skill directory, routed live discovery is:

```bash
python3 scripts/prepare_context.py \
  --requirements /path/to/requirements.json \
  --live \
  --properties <selected-trusted-profile> \
  --environment <alias> \
  --project-dir <initialized-project> \
  --output-dir <new-artifact-version> \
  --dry-run
```

Remove `--dry-run` to perform discovery. The dry run performs no network calls,
authentication or writes. Output is persisted in the new version directory
under the project's artifacts folder; use project artifact services for durable
writes and do not overwrite a version.
The core client selects and refreshes its approved external token cache; the
helper never accepts a token argument or reads/copies the cache. The environment
alias is audit metadata; the trusted profile controls the actual target origin.
No automatic browser opening is requested; if authentication needs operator
interaction, resolve that through the existing authentication workflow.

The helper's complete output includes `requirements`, `formula_type`, nullable
`template`, `template_selection`, `generation_mode`, `language_specification.text`,
available versions/hashes and explicit not-run stages. Codex reads this context and
writes `formula.txt` through the skill workflow. The helper never labels that
source compiled or business-verified.
