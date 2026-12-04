# Workbook Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Workbook source | A readable .xlsx workbook containing a Work Zones worksheet | Stop before validation or preview | Supply the workbook and preserve the Work Zones worksheet | Every request | |
| Work Zone row | Work_Zone_Name, Work_Zone_Label, Status, and Work_Zone_Key; optional Shapes and Translations JSON | Mark the candidate row invalid | Complete the required API fields or remove it from the proposed configuration; use only a JSON array for Translations when supplied | A row is proposed as a Work Zone | |
| Design-evidence row | Geographic Eligibility Boundary, Practical Routing Pool Evidence, Key Definition Governance Controlled, Assignment Model, and Post-Change Validation Plan | Block preview at design enforcement | Complete the yellow design-evidence columns in assets/Work_Zones_Input_Template.xlsx; these fields are not REST payload fields | A row is proposed as a Work Zone | |
| Work Zone key | A nonblank Work_Zone_Key of at most 50 characters | Stop the candidate row | Provide a stable key that meets the workbook property definition | A row is proposed as a Work Zone | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A row is entirely blank, or has only a positive integer ID row counter and an optional active/inactive default status | Ignore template scaffolding | Any other populated field makes the row a candidate; missing label/name then fails validation, including explicit false/zero values | |
| A row has a Work_Zone_Name | Candidate Work Zone | Apply field and design validation before preview | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Work_Zone_Key length | Reject values longer than 50 characters | A candidate Work Zone has a key | |
| Work_Zone_Key comparison | Compare keys case-insensitively | Any two candidate Work Zones have keys | |
| Duplicate Work_Zone_Key | Reject the candidate set when a normalized key appears more than once | Any two candidate Work Zones have keys | |
| Translations JSON | Reject a supplied value that is not a JSON array | A candidate Work Zone has Translations JSON | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WZ.VALIDATE_WORKBOOK | decision | 1 | validate_input | valid->WZ.ENFORCE_DESIGN;invalid->WZ.RETURN_ISSUES | none | stop | Before validating or previewing any Work Zone configuration from the workbook. |

## Oracle source boundary (checked 2026-11-09)

The latest release linked by the Field Service Help Center is [26D](https://docs.oracle.com/en/cloud/saas/readiness/service/26d/fscv-26d/index.html). The current cumulative [Add a Work Zone](https://docs.oracle.com/en/cloud/saas/field-service/faadu/add-a-work-zone-in-ffs.html) topic permits comma or newline delimiters and requires keys to be unique across work zones, including different organizations. Parse either delimiter without converting postal-code strings to numbers. Trailing empty delimiter lines are ignored; duplicates, including case-insensitive duplicates across zones, still block preview. Do not silently assign shared keys to one zone or remove coverage to pass validation.

Keys and shapes must be unique within each zone and case-insensitively across active proposed zones. Inactive zones are ignored for cross-zone collisions. Report every conflicting key/shape and affected zone; never enable autoResolveConflicts implicitly. Source: [Oracle create Work Zone contract](https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/op-rest-ofscmetadata-v1-workzones-post.html), checked 2026-11-14 (latest portal: 26D).
