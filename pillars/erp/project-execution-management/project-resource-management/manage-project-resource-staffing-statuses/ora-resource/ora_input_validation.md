# Staffing Status Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.INPUT | step | 10 | validate_input | valid->PSS.REFERENCES;invalid->PSS.ISSUES | none | stop | Every selected staffing-status definition or translation row |

## CSV Column Intent Resolution

Accept ordinary business wording, labels, codes and translations when context
identifies one intended field. Resolve the branch-scoped field before its value;
ask only for a genuine missing business choice. Do not ask the user to invent an
API, internal identifier or configured meaning for an unmapped attribute slot.
These mappings describe all 69 main and 7 translation columns in native order.
The unusual AttributeChar20 position stays between AttributeChar2 and AttributeChar3.

| CSV Column | User Intent |
|---|---|
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.StatusName | Resource staffing-status display name or evaluation label, such as Synthetic Evaluation. It is the business identity within ObjectType; not a generated code supplied by the user. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.ObjectType | Status-definition family. This task uses RESOURCE; it does not configure assignment status definitions. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.Description | Explanation of what the evaluation label means; optional text, maximum 255 characters. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.ActiveFlag | Make this custom evaluation label active/available or inactive; explicit Yes/No or ON/OFF normalizes to Y/N. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.UsedBy | Who may set this custom staffing status: Project manager = PM, Resource manager = RM, or both = PMRM. SYSTEM describes application-controlled delivered statuses and is not a custom-row choice. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.SeededFlag | Delivered-versus-custom identity metadata. New custom definitions use N; preserve existing metadata and never represent a customer definition as delivered. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.SystemFlow | Staffing progression family. New custom evaluation definitions use NOM_FLOW; preserve existing delivered flow metadata. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.SystemStatusCode | Underlying nomination classification. New custom evaluation definitions use IN_PROCESS; preserve existing delivered classification. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.InitialStatusFlag | Initial-status designation is read-only in the task UI. New custom definitions use N; preserve existing designation rather than promoting a new initial status. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.NextAllowableStatusFlag | Native transition-control metadata; preserve existing value. It is not a general customer checkbox for additional evaluation terminology. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.EnableWfFlag | Native workflow-control metadata; preserve existing value, with no invented new-row workflow default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.WfFailureStatusCode | Native workflow failure-transition metadata; preserve existing value; no workflow configuration is inferred from a desired evaluation label. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.WfSuccessStatusCode | Native workflow success-transition metadata; preserve existing value; no workflow configuration is inferred. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeCategory | Optional configured attribute context; preserve existing context unless an applicable deployed business mapping has been verified. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar1 | Optional configured text attribute 1 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar2 | Optional configured text attribute 2 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar20 | Optional configured text attribute 20 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar3 | Optional configured text attribute 3 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar4 | Optional configured text attribute 4 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar5 | Optional configured text attribute 5 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar6 | Optional configured text attribute 6 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar7 | Optional configured text attribute 7 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar8 | Optional configured text attribute 8 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar9 | Optional configured text attribute 9 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar10 | Optional configured text attribute 10 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar11 | Optional configured text attribute 11 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar12 | Optional configured text attribute 12 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar13 | Optional configured text attribute 13 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar14 | Optional configured text attribute 14 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar15 | Optional configured text attribute 15 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar16 | Optional configured text attribute 16 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar17 | Optional configured text attribute 17 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar18 | Optional configured text attribute 18 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeChar19 | Optional configured text attribute 19 (150 characters maximum). Resolve a verified configured business label; a slot number alone supplies no business meaning. Preserve unrelated values. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate1 | Optional configured calendar-date attribute 1. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate2 | Optional configured calendar-date attribute 2. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate3 | Optional configured calendar-date attribute 3. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate4 | Optional configured calendar-date attribute 4. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate5 | Optional configured calendar-date attribute 5. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate6 | Optional configured calendar-date attribute 6. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate7 | Optional configured calendar-date attribute 7. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate8 | Optional configured calendar-date attribute 8. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate9 | Optional configured calendar-date attribute 9. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate10 | Optional configured calendar-date attribute 10. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate11 | Optional configured calendar-date attribute 11. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate12 | Optional configured calendar-date attribute 12. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate13 | Optional configured calendar-date attribute 13. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate14 | Optional configured calendar-date attribute 14. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeDate15 | Optional configured calendar-date attribute 15. Resolve its verified business label and normalize an explicit valid date; do not invent a resource eligibility or status end-date meaning. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber1 | Optional configured decimal attribute 1. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber2 | Optional configured decimal attribute 2. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber3 | Optional configured decimal attribute 3. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber4 | Optional configured decimal attribute 4. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber5 | Optional configured decimal attribute 5. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber6 | Optional configured decimal attribute 6. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber7 | Optional configured decimal attribute 7. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber8 | Optional configured decimal attribute 8. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber9 | Optional configured decimal attribute 9. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber10 | Optional configured decimal attribute 10. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber11 | Optional configured decimal attribute 11. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber12 | Optional configured decimal attribute 12. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber13 | Optional configured decimal attribute 13. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber14 | Optional configured decimal attribute 14. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeNumber15 | Optional configured decimal attribute 15. Resolve its verified business label; require a finite numeric value and do not infer percentage or monetary semantics. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeTimestamp1 | Optional configured timestamp attribute 1. Resolve its verified business label; preserve supplied time-zone intent and do not invent a timestamp default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeTimestamp2 | Optional configured timestamp attribute 2. Resolve its verified business label; preserve supplied time-zone intent and do not invent a timestamp default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeTimestamp3 | Optional configured timestamp attribute 3. Resolve its verified business label; preserve supplied time-zone intent and do not invent a timestamp default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeTimestamp4 | Optional configured timestamp attribute 4. Resolve its verified business label; preserve supplied time-zone intent and do not invent a timestamp default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv.AttributeTimestamp5 | Optional configured timestamp attribute 5. Resolve its verified business label; preserve supplied time-zone intent and do not invent a timestamp default. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.StatusName | Parent definition's exact StatusName; use the selected main-row key, not the translated label. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.ObjectType | Parent definition's ObjectType; must match the selected RESOURCE parent key. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.ObjectType | Translation's native object family; agree with parent ObjectType. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.Language | Language in which the translated name/description is supplied; resolve canonical Oracle language code. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.StatusName | Translated staffing-status display name, maximum 80 characters; separate from the parent-key StatusName. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.Description | Translated explanation, maximum 255 characters; preserve omitted existing text until native presence semantics are established. |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv.SourceLang | Source language of the translation; resolve its Oracle code independently from Language rather than forcing equality. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Scope | Exact task, selected target, create/update/read intent and source artifact | MISSING_BUSINESS_INPUT | Obtain the business intent or target; do not substitute a similarly named task | Every request | |
| Definition identity | StatusName and ObjectType | MISSING_BUSINESS_INPUT | Supply a nonblank evaluation name and use RESOURCE for this task | Main row | |
| Setter authority | PM, RM or PMRM, or unambiguous business meaning | Use the documented create default only when omitted on create | Resolve Project manager, Resource manager or both; SYSTEM is not an additional custom-status choice | Custom definition create/update | |
| Translation identity | Both prefixed parent keys, matching ObjectType, Language, translated StatusName and SourceLang | MISSING_BUSINESS_INPUT for genuinely missing translation text/language choice | Bind to the exact main definition and resolve both language values | Translation supplied | resolve_status_language |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Native package | Preserve exact task CSV names and ASM_SETUP_CSV_METADATA.xml through core.data-loader's FSM workflow. Retain native header order and quoting; reject duplicate headers, unsafe paths and mismatched row widths | FSM source | |
| Identity and size | StatusName is required and at most 80 characters; ObjectType is required and RESOURCE in this task. Description is optional and at most 255 characters; never truncate | Main/translated name or description | |
| Unique names | Use ObjectType + StatusName as the native matching tuple. Reject duplicate candidate tuples; compare supplied native context when present. Native FSM import validates target matching | Main rows | |
| Boolean fields | Populated ActiveFlag, SeededFlag, InitialStatusFlag, NextAllowableStatusFlag and EnableWfFlag use Y/N. Normalize explicit business Yes/No or ON/OFF before writing; do not turn blank into a guessed value | Supplied flag | |
| Setter domain | PM = Project manager; RM = Resource manager; PMRM = both; SYSTEM is application-controlled and preserved only on existing delivered definitions | UsedBy | |
| Custom evaluation shape | New custom rows use RESOURCE, SeededFlag N, NOM_FLOW, IN_PROCESS and InitialStatusFlag N. Do not change an existing classification/initial designation via a generic field edit | Create custom definition | |
| Delivered definitions | Preserve RESOURCE definitions positively identified as delivered by supplied native context or native validation; use additional custom terminology instead | Known delivered row | |
| Insert-only native fields | Preserve ObjectType, SeededFlag, SystemFlow, SystemStatusCode, InitialStatusFlag, NextAllowableStatusFlag and workflow transition controls on update. Readability does not make them ordinary update inputs | Existing definition | |
| Parent linkage | Every translation's two prefixed parent values match one selected/existing main tuple; its own ObjectType agrees with that parent | Translation row | |
| Languages | Language and SourceLang are separate Oracle language codes, each at most 4 characters; resolve codes from common language metadata, without an unsupported installed-only rejection | Translation row | resolve_status_language |
| Generic strings | AttributeCategory is at most 30 characters; AttributeChar1 through AttributeChar20 are at most 150 each. Use explicit native columns or supplied configured business labels and preserve unrelated values | Optional generic attributes | |
| Generic dates | Prepare an explicit valid calendar date in ISO form; impossible dates fail static validation. These slots do not establish status effective-date fields | AttributeDate1 through AttributeDate15 | |
| Generic numbers | Require finite decimal values; do not infer precision, percentage range or currency from a numbered slot | AttributeNumber1 through AttributeNumber15 | |
| Generic timestamps | Require an explicit valid ISO date/time representation; preserve supplied timezone intent and let the selected native serialization contract govern its final lexical form | AttributeTimestamp1 through AttributeTimestamp5 | |
| Presence | Preserve supplied native source values and requested changes separately. Do not invent blank/null sentinels or silently replace source values; use the core owner's native FSM conversion and validation rules | Omitted, blank or null input | |
| No-op evidence | Return already_matches only from supplied authoritative native state or the owning workflow's actual no-change result; otherwise keep the native execution outcome distinct | Repeat request | |

## Native Members

| Member | Columns | Role |
|---|---|---|
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS.csv | 69 | Parent definitions keyed by ObjectType and StatusName |
| ORA_PJR_PROJECT_RESOURCE_STAFFING_STATUS_TRANSLATION.csv | 7 | Parent-qualified language rows |
| ASM_SETUP_CSV_METADATA.xml | Native metadata | Retain with the exact native package under the core owner's workflow |

The acquired task template was header-only and reported release 11.13.27.01.0.
It proves column shape, not successful import or current-target parity. Do not
add a generated status-code column or an invented effective-date column.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Translation requested | Resolve language | Use the supported common language lookup for each supplied language | resolve_status_language |
| No translation supplied | Continue | Evaluate the native definition fields without a language request | |
| Proven duplicate or protected delivered row | Invalid action | Report the actual tuple/restriction without silently overwriting | |
