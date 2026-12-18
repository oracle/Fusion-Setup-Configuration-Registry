# Input Validation

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLLOOKUP.VALIDATE | decision | 1 | validate_input | valid->GLLOOKUP.DEPENDENCIES;invalid->GLLOOKUP.STOP | none | stop | Exact GL lookup task request |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Package identity | Exact metadata ObjectShortName GL_MANAGE_GENERAL_LEDGER_LOOKUPS | Hold package | Obtain the current exact-task export and template | CSV package review | |
| Lookup code identity | LookupType, LookupCode, ViewApplicationId, SetCode | Hold the affected row | Provide context from a single current lookup type and set | Lookup code row identification | |
| Lookup type identity | LookupType and ViewApplicationId | Hold the affected row | Use the exact type and application partition | Lookup type row identification | |
| Translation identity | Matching parent fields and Language | Hold the affected row | Verify that the translation references one parent | Translation row identification | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| CSV integrity | Preserve template member names and header order. Reject records with missing or extra columns. Preserve explicit trailing blanks. | Each supplied package | |
| EnabledFlag | Accept the literal codes Y and N for the code entity. Report invalid values before candidate generation. | FUN_APP_GENERIC_LOOKUP.EnabledFlag is supplied | |
| Active dates | Use the FSM metadata date type. When both dates are present, StartDateActive must be on or before EndDateActive. | Lookup code dates are supplied | |
| Business text lengths | Review the documented values against each field. Confirm the applicable length unit and any narrower import limit before enforcing a size rule. Preserve the original text and report the field, actual size, and applicable limit when confirmed. | Supplied lookup or translation text | |
| Package ownership | Preserve parent links, record keys, and audit fields from their authorized source. Review permission helpers and taxonomy projections before using them as business input. | Package preparation | |
| Code Description and US source translation | Carry the requested Description to the existing linked US source row only when its baseline Description matches the code. Preserve each row's exact nonblank exported `ChangeSinceLastRefresh`. Keep this field out of user input and leave other languages out of the candidate. | Existing lookup code Description changes | |

## Published types and ADF constraints

| Scope | Column | Type and declared limit | Requiredness in reviewed source |
| --- | --- | --- | --- |
| Lookup type and lookup code | LOOKUP_TYPE | VARCHAR2 (30) | Required in entity |
| Lookup code | LOOKUP_CODE | VARCHAR2 (30) | Required in entity and base table |
| Lookup type and lookup code | VIEW_APPLICATION_ID | NUMBER (18 digits) | Required in entity |
| Lookup base table | SET_ID | NUMBER (18 digits) | Required in table and resolved from SetCode for the package |
| Lookup type and code, including translations | MEANING | VARCHAR2 (80) | Required in entities |
| Lookup type and code, including translations | DESCRIPTION | VARCHAR2 (240) | Optional in entities |
| Lookup code | ENABLED_FLAG | VARCHAR2 (1) | Required in entity and base table |
| Lookup code | TAG | VARCHAR2 (150) | Optional |
| Lookup code | DISPLAY_SEQUENCE | NUMBER (18 digits) | Optional in base table |
| Lookup code | START_DATE_ACTIVE, END_DATE_ACTIVE | DATE | Optional in base table |
| Lookup code | ATTRIBUTE_CATEGORY | VARCHAR2 (30) | Optional persistence column. Context may require input. |
| Lookup code | ATTRIBUTE1 through ATTRIBUTE15 | VARCHAR2 (150 each) | Optional persistence columns. Segment rules depend on deployed context. |
| Lookup type translations | LANGUAGE, SOURCE_LANG | VARCHAR2 (4 each) | Required in translation entity |
| Lookup code translations | LANGUAGE, SOURCE_LANG | VARCHAR2 (30), VARCHAR2 (4) | Required in translation entity |

Evidence: package metadata and reviewed LookupTypeEO, LookupGenericEO, and their translation entities. [Financials 26D index](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/index.html) · [Common Features 26D index](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oedma/index.html) · [Base table 26A](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndlookupvaluesb-27471.html) · [Translation table 26A](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndlookupvaluestl-18283.html)
