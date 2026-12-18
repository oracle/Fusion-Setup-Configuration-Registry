# Maintenance Condition Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.INPUT | step | 10 | validate_input | valid->MCC.LOOKUPS;invalid->MCC.ISSUES | none | stop | Every condition request and native source row |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task scope | Exact task, target, condition Name and create/update/enable/disable intent | Collect actual missing business facts | Identify the intended condition and changes; no import is authorized by preparation | Every request | |
| Condition values | DisplayName, positive integral ProcessOrder or explicit relative order intent, and PersonTypeCode, with applicable create defaults | Report genuinely missing business intent | Resolve relative order using the defaulting resource and an authoritative current-data export before native payload validation | Create or intended update | |
| Update intent | Exact target condition name and requested changes | Collect actual missing business identity or change intent | Preserve supplied native values and use existing authorized state when available; do not force an additional state export | Update or enable/disable | |
| Job selection | One or more requested existing job names when JobBasedFlag=Y | Report missing selection | Select the intended job(s); no HCM job is created | Job-based selection | resolve_condition_job |
| Hierarchy selection | Intended organization, tree and structure when hierarchy inclusion is requested | Collect the actual missing selection | Preserve Name1, TreeCode and TreeStructureCode; native import validates the combination | IncludeOrgHierarchy=Y | |
| Native task package | Current exact-task metadata and the applicable native CSV members below | Acquire through the owning export workflow when selected; do not invent metadata | Use native task headers, parent references and exact task binding | CSV/ZIP preparation | |

## CSV Column Intent Resolution

Resolve business intent to one scoped column before its value. Accept codes,
labels, meanings, descriptions, translations and ordinary wording where context
identifies one field. The examples are not an exhaustive vocabulary. Ask only
for actual business ambiguity. A real lookup acquisition failure does not prove bad input.

| CSV Column | User Intent |
|---|---|
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.DisplayName | Condition name; unique user-facing label within the selected target context. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.BillRate | Bill/charge-out rate assigned to resources matching this condition; not the cost rate. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.BillRateCurrencyCode | Currency associated with the bill rate; resolve a canonical currency code. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.CostRate | Resource cost per unit of work; keep separate from the customer bill rate. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.CostRateCurrencyCode | Currency associated with the cost rate; do not copy the bill currency without intent/default authority. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.Description | Condition description or explanatory text. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.JobBasedFlag | Restrict selection to the specified job rows; explicit Yes/No maps to Y/N. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.PersonTypeCode | Employee = EMP; contingent worker = CWK; employee and contingent worker = ECWK. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.ProcessOrder | Positive whole-number processing priority; lower values are evaluated first. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.SchedulingFlag | Manage resource availability and staffing for matching resources; explicit Yes/No maps to Y/N. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.UnitOfMeasure | Rate unit; use the verified Projects unit code, with create default HOURS. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.ScheduleName | Existing resource work/scheduling calendar name, not an accounting-period calendar. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.ProjectRoleName | Existing primary project role name, not an enterprise security role or provisioning request. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.Name | Resource pool name assigned by the condition; this alias is not the condition name. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.EffectiveEndDate | End of the selected department reference slice; not a condition end date. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.EffectiveStartDate | Start of the selected department reference slice; not a condition start date. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.Name1 | Organization / Department in HCM Person Selection Criteria; accept organization, HCM organization or department wording. This is the organization criterion, distinct from resource pool Name and business unit Name2. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.Name2 | Business Unit in HCM Person Selection Criteria; accept business unit or BU wording. This is the business unit criterion, distinct from organization/department Name1 and resource pool Name. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.TreeCode | Organization hierarchy/tree selected for hierarchy-based scope. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.TreeStructureCode | Structure associated with the selected organization tree. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.EnableConditionFlag | Enable/disable whether this condition participates in the separate maintenance process; Y/N. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv.IncludeOrgHierarchy | Include the hierarchy under the selected organization; explicit Yes/No maps to Y/N. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv.PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.DisplayName | Parent condition name for this job-selection row. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv.JobName | Existing HCM job selected as a condition criterion; preserve intended job/set context. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv.EffectiveStartDate | Start of the selected HCM job reference slice; not the condition date. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv.EffectiveEndDate | End of the selected HCM job reference slice; not the condition date. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv.PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.DisplayName | Original parent condition name, separate from translated DisplayName. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv.Language | Target translation language code resolved from business wording or the canonical code. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv.Description | Translated condition description. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv.DisplayName | Translated condition name; do not overwrite its parent-reference key. |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv.SourceLang | Source-language code; it need not equal the target Language. |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Name is required and at most 240 characters; Description at most 2000. Preserve user text without truncation | Supplied parent/translation values | |
| Process order | Require a positive integer, greater than zero, within the 18-digit integral field; reject zero, negative and fractional values rather than rounding | ProcessOrder supplied | |
| Person type | Resolve Employee/EMP, Contingent Worker/CWK, or both/ECWK to the canonical code. Other populated values are not members of this fixed domain | PersonTypeCode | |
| Flags | JobBasedFlag, SchedulingFlag, EnableConditionFlag and IncludeOrgHierarchy accept Y/N after unambiguous Boolean business-input normalization. Do not turn arbitrary words into N | Populated flag | |
| Rates | Numeric decimal representation with at most 22 total digits and 5 decimal places; no silent rounding. No extra positive-only rate bound is invented | BillRate or CostRate supplied | |
| Currency coupling | A populated BillRate needs BillRateCurrencyCode; a populated CostRate needs CostRateCurrencyCode | Rate assignment | resolve_condition_currency |
| Job-based row | Require at least one actual job-selection child when JobBasedFlag=Y; preserve parent association and reject duplicate selected job identity per condition | Job-based condition | resolve_condition_job |
| Reference dates | Validate an actual date representation through the selected native format. Department and job effective dates are reference-context fields, not condition lifecycle dates; do not invent sentinel dates | Native effective fields supplied | |
| Parent/child association | Each criteria/translation row must link to the intended parent DisplayName. Do not confuse translated DisplayName with parent key | Child row | |
| Presence on update | Preserve supplied values and requested field presence. Use an authorized current-state carrier when already provided; do not force additional acquisition or manufacture a clear token/default | Update | |
| UI-only criteria coverage | Location and Position are not columns in this acquired native package. Preserve requested intent and report the affected operation as unsupported by this template rather than inventing columns or failing unrelated supported fields | Location or Position change requested | |
| Save versus process | Importing/saving a condition does not create or update labor resources and does not authorize either maintenance process | Every operation | |

## Native Package Contract

Use the exact task-native CSV headers plus preserved ASM_SETUP_CSV_METADATA.xml.
These FSM CSVs include their native header rows. Preserve parent-reference
columns and metadata task binding; do not use headerless FBDI formatting.

| CSV Member | Column Count | Identity / Reference |
|---|---|---|
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES.csv | 22 | Parent DisplayName; retain target-resolved condition identity internally |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_SELECTION_CRITERIA.csv | 4 | Parent DisplayName plus selected target job identity |
| PJT_PROJECT_RESOURCE_MAINTENANCE_CONDITION_RESOURCE_VALUES_TRANSLATION.csv | 5 | Parent condition and translation Language; SourceLang is separate |

A template-only package proves schema acquisition, not current condition state,
successful import, reference eligibility or blank/null semantics. Keep raw target
exports in the active project's exports directory; never copy target metadata or
customer setup into reusable task fixtures. No extra CSV columns, invented IDs,
retirement actions or file-absence deletion semantics are defined.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Common reference selected | Verify | Run the applicable named lookup at the active workflow's read-only step | |
| Proven static invalidity | Invalid | Report the exact field and task error; correct that input without inventing a lookup diagnosis | |
| Unexpected native column | Invalid source | Correct the actual extra column rather than invent a native field | |
