# Project Numbering Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Execution context | Selected project, exact task, target environment and operation | PJN.MISSING_INPUT | Reuse known workflow context; obtain only the missing business choice | Every request | |
| Override identity | configure_by and determinant_name | PJN.MISSING_INPUT | Supply the intended Project Unit, Business Unit or Project Type name | Override create/update | |
| Default identity | operation update_default | PJN.MISSING_INPUT | Identify the default operation separately from a named determinant override | Default maintenance | |
| Method transition inputs | number_type when switching to Manual; next_number when switching to Automatic | PJN.MISSING_INPUT | Obtain only the missing business choice; do not choose Numeric, Alphanumeric or a counter for the customer | update_default or update_override changes Method | |
| New method | method and its conditional values | PJN.MISSING_INPUT | Supply Manual plus number_type, or Automatic plus next_number | New override | |
| Requested change | At least one explicitly supplied managed field | PJN.MISSING_INPUT | Identify the intended field change; a fresh matching request can return ALREADY_MATCHES | Update | |
| Dimension change | Explicit configure_by | PJN.MISSING_INPUT | Supply one intended supported page-level dimension; retain this operation separately from each override's dimension | change_configure_by | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Operation | Accept create_override, update_override, update_default or change_configure_by; retain each row's operation | Every request | |
| Configure By | Accept None, Project Unit, Business Unit or Project Type and their exact ORA_PJF_NONE, ORA_PJF_PROJ_UNIT, ORA_PJF_BU_UNIT or ORA_PJF_PROJ_TYPE codes; blank/null is not None. On an override this is the row dimension; page-level change intent requires operation change_configure_by | Supplied or required | |
| Parent request shape | Accept one explicit change_configure_by operation alone or alongside detail changes. Reject conflicting parent targets and detail-only fields on the parent item; a parent change needs no determinant_name, Method, Type, Prefix or Next Number | change_configure_by | |
| Determinant name | Require nonblank text for an override; retain exact spelling and dimension | Override create/update | |
| Method | Manual maps to MANUAL; Automatic maps to AUTOMATIC; blank/null is invalid | Supplied or required | |
| Manual Type | Numeric maps to NUMERIC; Alphanumeric maps to ALPHANUMERIC; require Type for Manual and an empty Type for Automatic | Effective resulting row | |
| Prefix | Text of at most 7 characters; empty text is distinct from omission; explicit null is retained as a clear request whose transport is unqualified, not converted to an empty cell; preserve case, whitespace and leading characters | Supplied | |
| Next Number | Accept exact signed decimal integer text or an integer input; at most 18 digits excluding the minus sign and scale 0. Zero, negative and 18-digit integers are valid shapes. Preserve exact integer text without floating-point conversion, truncation, rounding or added zero-padding; booleans and fractions are not integers | Supplied for Automatic | |
| Conditional fields | Manual requires Prefix and Next Number empty; Automatic requires Next Number and empty Type. An explicit contradictory supplied field is invalid. Apply the defaulting resource's required resets before validating the final row; the native contract determines whether the selected operation is supported | Effective resulting row | |
| Default update shape | Accept at least one supplied method, number_type, prefix or next_number for update_default. Default identity is resolved from the baseline; no configure_by or determinant_name is required or accepted on this item. Keep a separately explicit change_configure_by item distinct | update_default | |
| Input presence | Retain omitted, explicit empty and explicit null as separate states; validate the effective row after baseline preservation and required method-transition intent are established | Updates | |
| Managed fields | Accept only operation, configure_by, determinant_name, method, number_type, prefix and next_number as business changes; returned identifiers locate existing state | Every request | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Required business choice missing | PJN.MISSING_INPUT | Explain the missing choice and why it is needed; do not request technical identifiers | |
| Shape, enum, precision or conditional combination fails | PJN.INVALID_INPUT | Report the affected field and retained value before dependent work | |
| Input shape passes | valid | Resolve the current configuration and all applicable determinant and conflict references | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.INPUT | step | 10 | validate_input | valid->PJN.FRAMEWORK;issues->PJN.ISSUES | none | stop | Every numbering request; retain row identity and input presence |
