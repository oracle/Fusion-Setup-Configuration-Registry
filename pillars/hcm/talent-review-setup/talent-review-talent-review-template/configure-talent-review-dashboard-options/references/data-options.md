# Create-time Data options and Display options

Use this reference for creating Talent Review templates only. Existing-template
updates require a future update contract; do not treat a create package as an
update or copy configuration rows from the schema export.

## Authoritative field mapping

[data-option-fields.json](data-option-fields.json) is the single mapping of UI
labels to CSV columns. Its groups contain 13 population filters, six actions,
and seven color-code options. Qualify individual names by group: Manager, Job
and Location appear in both filters and color-code options. If the user's
context does not distinguish them, ask which group they mean.

Normalize enable to `Y` and disable to `N`. Accept the user's spelling
"Profiency" as Proficiency during natural-language intake. Do not add a CSV
column or another catalog entry for the spelling variant.

| User scope | Normalized create input | Effect |
|---|---|---|
| All data options | `data_options.all` | All 26 catalog flags on the template row |
| Population filters | `data_options.groups.population_filters` | All 13 filters |
| All actions | `data_options.groups.actions` | All six action flags |
| All color code options | `data_options.groups.color_code_options` | All seven color-code flags |
| Individual Data option | `data_options.fields["group.field"]` | Exactly the mapped template flag |
| All display options | `all_display_options` | UseAsDisplayOptn on every configured metric, predefined or custom |
| Individual metric display | `metrics[].use_as_display_optn` | UseAsDisplayOptn for that configured metric only |

Expand all-data first, then group commands, then explicit field exceptions.
Individual metric choices override `all_display_options`. This precedence is
for intentional specific exceptions such as "enable all actions except Add
goals"; conflicting instructions at the same scope must be clarified rather
than silently overwritten. Resolve a clearly stated later correction normally.

Omitted Data option fields are not materialized: leave their CSV cells blank;
do not invent defaults or copy example-export values. The existing metric
display default remains `N` when neither group nor individual choice is supplied.
Data options and metric Display options are separate scopes: an all-data command
does not change metric flags, and an all-display command does not change the
26 template flags. Neither command creates additional metrics, preferences,
colors, shapes, or rating-level assignments. A display-disable request with
supplied preferences/assignments still fails existing eligibility validation;
ask for correction instead of dropping the supplied data.

## Dependencies

- Proficiency may be `Y` only when Competency is `Y`. Disabling Competency
  also sets Proficiency to `N`, including when a broader filter command enabled
  it. If the user explicitly requests Proficiency enabled and Competency
  disabled, block and clarify. If only Proficiency is enabled and Competency
  has no explicit enabled value, ask whether to enable Competency too.
- Enabling potential assessment requires a user-specified existing assessment
  by name, code, or ID. This also applies to all-actions and all-data enable.
  Ask for the missing assessment before final package generation. The
  questionnaire selector is not a flag; never write `Y` or `N` into it.
- When the assessment action is disabled, no assessment lookup is needed and
  no questionnaire reference is emitted for creation. A simultaneously supplied
  assessment reference conflicts with the disabled action; clarify it.

## Questionnaire lookup and offline handoff

Execute `resolve_potential_assessment` from the task's reference lookups through
the shared REST client only after the active implementation workflow reaches
this lookup. Read `restBaseUrl` from the selected configuration; never hardcode
a tenant or runtime `rv` path. Send `REST-Framework-Version: 9`, use `fields=*`,
and collect every page of the TR-filtered `questionnairesLOV` collection.

Match name, code or ID by its explicit field, case-sensitively. For an untyped
value, compare Name, QuestionnaireCode and QuestionnaireId without guessing
from numeric appearance. Require exactly one matching row. Require nonblank
Name, QuestionnaireCode and QuestionnaireId; use the code for the CSV, leaving
generated ID columns blank. Reject an explicitly non-TR row or an inactive
Status when returned. Missing code, ambiguous match, incomplete pagination,
auth failure or transport failure blocks generation; do not use the ID as code
or create an assessment as a fallback.

Pass current evidence through `data_options.potential_assessment`:

```json
{
  "reference": {"field": "name", "value": "Example Assessment"},
  "target": "https://fusion.example.com",
  "checked_at": "2026-10-29T10:00:00Z",
  "pages": [{
    "offset": 0,
    "hasMore": false,
    "items": [{"Name": "Example Assessment", "QuestionnaireCode": "ASSESSMENT_1", "QuestionnaireId": 123, "SubscriberCode": "TR"}]
  }]
}
```

`reference.field` accepts `name`, `code`, `id`, or `untyped`. The example is
synthetic and is not target evidence. The caller must bind target and retrieval
time to the active authenticated environment and the exact declared query,
retain current complete readback, and revalidate before import; the offline
builder's structural checks do not prove provenance or freshness. Keep raw
identity-bearing evidence in the authorized execution context; project
diagnostics retain sanitized match summaries only.

Example normalized choices (attach the resolved evidence above when enabled):

```json
{
  "data_options": {
    "groups": {"population_filters": "Y", "color_code_options": "N"},
    "fields": {"actions.add_notes": "Y", "population_filters.competency": "N"}
  },
  "all_display_options": "Y"
}
```

The offline builder uses the catalog to expand flags and enforce dependencies.
It requires every emitted column in the current schema ZIP and fails closed
on missing columns. Normal FSM validation and the separate Core Data Loader
preview/approval remain authoritative before any upload or initiation.
