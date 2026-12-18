# Manage Tax Regions — Defaulting Rules

No region codes, reporting amounts, method codes, or effective dates are supplied
as seed defaults. Related tax-option and invoice-distribution defaults are outside this task.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing field omitted from proposed change | Preserve unchanged intent using the verified existing value from the named baseline resolver. Do not replace omission with blank Code, Description, Amount, From Date or To Date cells; field-intent serialization is owned by ora_input_validation.md | Optional existing region field has no explicit set/clear intent | No | find_income_tax_regions |
| reportingLimitMethod | No default. Ask for missing Method as required by ora_input_validation.md; never insert FEDERAL automatically | Creation or update candidate | No | |
| regionCode, reportingLimit | No inferred Code or Amount. Blank Code or Amount on creation remains null; preserve numeric zero separately from null for all Method values. On update, preserve omitted intent using the existing-field rule above; explicit blank behavior belongs to input validation | New region or explicit field maintenance | No | |
| startDate, endDate | No inferred dates. Preserve supplied values and explicit field intent. Supplied dates and explicit clearing to null follow the serialization rules in ora_input_validation.md. Omitted update input preserves the verified existing value | Creation or date maintenance within the supported contract | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.DEFAULTS | step | 40 | apply_default | preserved->TR.DESIGN;blocked->TR.ERROR | TR.DEPENDENCIES | stop | Preserve explicit field intent and evaluate only documented applicable defaults |

## Defaulting Boundary

Supplier/default-region options and distribution override are separate from
region maintenance. Preservation of omitted values is a change-planning
requirement, not an assertion of import null semantics.
