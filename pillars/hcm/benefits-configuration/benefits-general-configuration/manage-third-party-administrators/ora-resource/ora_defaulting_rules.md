# Manage Third-Party Administrators Defaulting Rules

Always apply `ClassificationName=Third Party Administrator` to the `Organization` and
`OrgUnitClassification` rows before required-field validation and source
preparation. This task default is fixed: fill an omitted name and replace a
blank or conflicting supplied name with `Third Party Administrator`, disclosing any replacement.
Do not ask for `ClassificationCode`, derive a code, or perform a classification
reference lookup. Use the name alone; omit `ClassificationCode` from generated
DAT metadata, or leave its column blank when the current template retains it.
Validate the name-based source through `core.data-loader`. If live metadata
does not support that source, report a catalog/metadata gap without requesting
a classification code, inventing a value, or bypassing Core.

| Field and section | Default | Applies when | User override | Failure behavior |
|---|---|---|---|---|
| `ClassificationName` in `Organization` | `Third Party Administrator` | Organization row is authored | No | Apply this fixed name before required-field validation; disclose replacement of conflicting input. |
| `ClassificationName` in `OrgUnitClassification` | `Third Party Administrator` | Classification association is authored | No | Apply the same fixed name; never request a classification code. |
| `ClassificationCode` in both sections | Omitted; blank only when the template retains the column | Every generated source | No | Do not request, derive, or populate a classification code. |
| `LocationCode` and `LocationSetCode` | Complete explicit pair, otherwise location LOV `LocationCode` and `SetCode` | Create or update | Explicit complete pair only | Preserve explicit codes; derive only from one exact effective-dated match. |
| `Status` in `OrgUnitClassification` | `A` | Status omitted | Yes | Preserve a supplied valid value; stop if it is invalid. |

Do not default effective dates, organization names, identifiers, or optional EFF values.
Task location names are lookup-only and are never DAT substitutes for location codes.
For a location LOV HTTP 403, retain non-error `unverified_forbidden` and
continue independent checks under [reference resolution](ora_reference_lookups.md#reference-lov-http-403).
Do not guess missing location codes or bypass mandatory source/key validation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_TPA.APPLY_DEFAULTS | decision | 30 | apply_default | valid->BEN_TPA.ENFORCE_DESIGN;invalid->BEN_TPA.HANDLE_ISSUE | BEN_TPA.CHECK_DEPENDENCIES | stop | Always apply fixed ClassificationName=Third Party Administrator in both applicable rows without requesting ClassificationCode before source validation; apply the other documented defaults and resolved values; never default or invent an organization Name |
