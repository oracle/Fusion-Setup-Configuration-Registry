# User-Defined Tables Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | MERGE row model | Use matched rows for exact values and range rows only when a low and high range define the business condition. |
| 2 | MERGE table matrix | Define columns, dated rows, and cell values as one coherent table design. |
| 3 | MERGE optional entry validation | Attach a User Table Validation formula to a column only when it enforces the intended value rule. |
| 4 | Enforce the import route | Load setup data into Fusion only through core.data-loader using HDL for UserDefinedTable. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every supported UserDefinedTable component and HDL operation | Blocker | | An included SourceSystemOwner or SourceSystemId has a nonblank value, or parent linkage uses a source-key-qualified reference | Allow either, both, or neither source-system column; keep any included values empty. Never request, generate, default, derive, or copy source-key values. Missing columns or blank input are not blockers; retain all supported business-key, relationship, and effective-date checks | Yes |
| Minimum-release eligibility is checked by UDT.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at UDT.RETURN_ISSUES before task input validation, table or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |
| Every MERGE table design | Blocker | | The source does not declare one consistent matched or range row model. | Choose M with exact row names or R with complete low and high row bounds before preparing HDL. | Yes |
| A validation formula is assigned | Blocker | resolve_user_table_validation_formula | The supplied FormulaName or FormulaId does not resolve to exactly one formula whose FormulaTypeName is User Table Validation, or the formula does not use text ENTRY_VALUE or does not return FORMULA_STATUS. | Resolve the formula through the captured Fast Formula endpoint and use the documented User Table Validation formula contract; FORMULA_MESSAGE is optional and FORMULA_STATUS returns S or E. | Yes |
| A no-flex HDL source is prepared | Blocker | | UserTableAttributeCategory or a FLEX:FF_USER_ROWS_DFF column is supplied even though the selected variant is without flex context. | Remove the flex-context attributes and retain only the selected business-object attributes. | Yes |
| A row flex context is prepared | Blocker | | UserTableAttributeCategory, FLEX:FF_USER_ROWS_DFF, and context-qualified segment columns do not agree on one context code. | Use one reviewed context code consistently and qualify each row segment with that context. | Yes |
| An HDL operation is selected | Blocker | resolve_user_defined_table_hdl_metadata | The action is neither MERGE nor DELETE, or any included component does not currently support it | Require current component-specific support; MERGE_DELETE explicitly includes DELETE | No |
| A table DELETE is requested | Blocker | resolve_user_defined_table_delete_target | The current target or intended LDG is missing, ambiguous or mismatched | Resolve exactly one existing table and retain its current identity; do not apply MERGE name-to-code derivation to an existing deletion key | Yes |
| A table DELETE has child records | Informational | | None solely because child records exist or parent-to-child cascade behavior is unverified | Do not require child enumeration, child-removal order or proof of cascade as a prerequisite for a table-only DELETE. Disclose known child records and unverified effects without claiming automatic removal. Do not add independent child DELETE records without explicit scope and a confirmed contract. Retain exact target/scope validation, all other gates and the existing Fusion failure workflow without automatic retry | No |
| A table DELETE is requested | Informational | | None solely because other-object usage has not been checked | Do not require a check for references from other objects, a usage scan, absence-of-reference evidence or a usage resolver before deletion. Missing external-usage evidence is not a preview or execution blocker. Do not claim the UDT is unused; retain every other deletion gate and handle any Fusion reference-related rejection through the existing failure workflow without automatic retry | No |
| A standalone row or cell DELETE is requested | Blocker | resolve_user_defined_table_hdl_metadata | The date-effective deletion contract, target resolver or affected scope is unresolved | Component capability is confirmed, but date semantics and cell-target lookup remain outside the supplied evidence; stop that operation until sourced and authored | No |
| A DELETE source is ready | Blocker | | Data Loader validation, retained preview or exact deletion approval is absent | Use the owning core.data-loader session and its own approval gate, bound to the exact target, operation and destructive scope; authoring or prior MERGE approval never authorizes deletion | Yes |
| Every Fusion data load | Blocker | | The proposed route is direct REST, manual UI entry, or another non-Data-Loader mechanism. | Use core.data-loader to validate, preview, approve, upload, and initiate the HDL archive for UserDefinedTable. | Yes |
| Financial-services user-defined-tables reference | Informational | | The source is from Oracle Financial Services Lending and Leasing, not Oracle Fusion HCM Payroll. | Do not use its field or setup semantics to author the HCM HDL contract. | Yes |
| An update or correct action is requested for a non-predefined UserDefinedTable | Blocker | | UserTableName or Name, LegislativeDataGroupName or its resolved identity, RangeOrMatch, UserKeyUnits, or UserTableAttributeCategory or Context differs from the existing table | Preserve the existing table name, legislative data group, range-or-match value, unit of measure, and context. Only UserRowTitle or Row Title can be changed at the UserDefinedTable level. | Yes |
| Any action targets a predefined UserDefinedTable | Blocker | resolve_predefined_lov | Predefined resolves to Y | Do not prepare or execute any action for a predefined user-defined table. | No |

## FDOS UDT Creation Enforcement

| Applies When | Blocking Condition | What Must Happen |
|---|---|---|
| A UDT is created with supplied context information | The flow asks for a column name, column code, data type, or cell value instead of deriving it from the supplied context | Stop the intake flow and derive those details solely from the supplied context. |
| A UDT creation request has no context information | The flow proceeds without first obtaining the user's with-context or without-context choice | Ask the required creation-approach confirmation before collecting or deriving creation details. |
| A UDT is created without Row Title or UserRowTitle | The flow blocks or requests Row Title solely because it is absent | Continue without enforcing Row Title; it is optional for UDT creation. |

Predefined-table restrictions continue to apply to DELETE. Missing Predefined
metadata is not a value of N; require authoritative eligibility evidence and
stop on unknown status. This update does not invent a status lookup, relax the
release gate, authorize a direct REST write or change source-key policy.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |
| resolve_user_defined_table_hdl_metadata | Every MERGE or DELETE preparation | Current per-component action, keys, requiredness, template and date-effectivity | ora_reference_lookups.md |
| resolve_user_defined_table_delete_target | Table DELETE | One current table ID, name and exact LDG scope | ora_reference_lookups.md |
| resolve_user_table_validation_formula | Before accepting FormulaName or FormulaId for a UserDefinedTableColumn validation formula | FormulaId, FormulaName, FormulaTypeName=User Table Validation | ora_reference_lookups.md |
| resolve_predefined_lov | Before evaluating whether any action is permitted for the selected UserDefinedTable | Predefined=LookupCode | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| UDT.CHECK_RELEASE | decision | 2 | design_enforcement | supported->UDT.VALIDATE_INPUT;unsupported->UDT.RETURN_ISSUES;blocked->UDT.RETURN_ISSUES | UDT.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later table design rules |
| UDT.DESIGN_GATE | decision | 6 | design_enforcement | pass->UDT.RESOLVE_REFERENCES;blocked->UDT.RETURN_ISSUES | UDT.DEPENDENCY_GATE | stop | Enforce operation-specific MERGE or DELETE policy and the HDL Data Loader route; require the reference gate to validate current metadata and exact identity before preview. |

## Sources

- https://docs.oracle.com/en/cloud/saas/human-resources/faisa/create-a-user-defined-table.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faigp/user-table-validation-formula-type.html
- https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/overview-of-loading-user-defined-tables.html
- https://docs.oracle.com/en/industries/financial-services/financial-lending-leasing-cloud-service/14.12.0.0.0/losga/user-defined-tables.html
- Developer-provided UDT general and field-level validation instructions in the current request.
- Developer-provided Fast Formula type-validation endpoint `/hcmRestApi/resources/latest/fastFormulas?&q=FormulaTypeName=User Table Validation` in the current request.

## Minimum Release Enforcement Source

- Developer instruction: User-Defined Tables must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the task.

## Live Metadata Source

- Authenticated read-only UserDefinedTable Data Loader object detail, current UCM template, all four childBusinessObjects components and their attributes in HCM_FSCR_BRONZE_2701B on 2026-10-16 (release 11.13.27.01.0): all components report SupportedActionsCode MERGE_DELETE. See Live DELETE Metadata Evidence in ora_reference_lookups.md for per-component keys, date-effectivity and limits. No mutation was used to test deletion.
- User instruction on 2026-10-16: remove the blocker requiring other-object reference checks while deleting a UDT; retain all other instructions.
- User instruction on 2026-10-16: remove the table-DELETE child-record blocker; retain all other contracts. This changes the preparation gate, not the confirmed Fusion cascade semantics.
