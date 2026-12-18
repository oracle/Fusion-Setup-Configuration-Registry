# Profile preparation in the live session

Support all criterion types and aliases in the Benefits parent's
`excel_to_plan_copy_xml.CRITERION_SPECS`, using its maintained lookup and XML
contracts. This includes Person Type, Department, Gender, Disabled, all other
personal/employment/union criteria, Formula, Benefit Groups, derived factors,
Postal Code Range(s), and Service Area(s). See the parent's
[Supported Values](../../../../benefits-configuration/benefits-eligibility/eligibility-profiles/references/eligibility-reference.md#supported-values).

All OM profiles require Participant, Opportunity Marketplace and Specific
assignment (PRTP/ORA_OPP_MARKET_PLACE/APS). Blank profile cells continue the
previous profile. Conflicts, duplicates, unknown criteria and invalid sequences
block preparation. The adapter validates these OM values, delegates criterion
conversion to the parent using temporary profile copies, and sets APS on the
result. Captured input records and the parent's global mappings remain unchanged.

`core.data-loader` captures the supplied XLSX bytes once. Exactly one visible
Participant Eligibility sheet is required. Parse the eight optional supporting
tabs with the parent parsers: Postal Code Ranges, Service Areas, Derived Factors
- Age, Comp, LOS, Age and LOS, Hours Worked, and FTE. Omitted/blank/header-only
tabs create no objects. Unknown populated or duplicate supporting tabs block.
The OM adapter collects title-first worksheet rows through Core's unchanged
guarded parsing worker, then lets the parent locate each table's headers.
It does not use or relax the generic Data Loader reader's first-row header rule.
Explicit user-authorized exclusion is retained as session scope; it does not
permit unresolved criterion references. Supporting-only workbooks remain out
of scope. Never load the bundled template's examples automatically.

Before target requests, validate the active Run Book, target origin, exact task
code ORA_IRC_MP_ELIGIBILITY_PROFILE and its registered skill path. Capture OAuth
configuration once through Core. Use the parent's maintained effective-date-aware
resolvers for each criterion and supporting-object value. Person Type remains
EMP-only. Benefit Groups and benefit balances are existing target dependencies,
not additional create tabs. Use a separate resolver cache for mapping IDs.

Use the parent converters to validate service-area postal-range associations,
combined age/service dependencies, and criterion names against included package
objects. Missing dependencies and lookup failures block before preview. Load the
parent templates and map contract during validation; retain converted XML for
all ten batches in memory, with empty roots only for unused batches. Preserve
criterion grouping keys, applicable sequence/exclusion fields, and flags.

Expose captured profile records, supporting records and XML for Task Hook review.
The approval preview includes all populated supporting data along with profile
criteria and exclusions. No ZIP is generated before approval. After approval,
serialize the captured XML with the parent's ten-batch package builder and
validate in memory before the first write. Do not reread sources, templates,
configuration or mapping files. Follow [Import workflow](markdown-import-workflow.md).
