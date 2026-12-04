# Paying Relationship Assignment Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_PAY_REL_ASSIGNMENTS::AssignmentType, AR_PAY_REL_ASSIGNMENTS::TreeStructureCode, AR_PAY_REL_ASSIGNMENTS::StartDateActive, AR_PAY_REL_ASSIGNMENTS::EndDateActive, AR_PAY_REL_ASSIGNMENTS::Status -->
<!-- fscr-update-fields: AR_PAY_REL_ASSIGNMENTS::StartDateActive, AR_PAY_REL_ASSIGNMENTS::EndDateActive, AR_PAY_REL_ASSIGNMENTS::Status -->

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Exact task and package identity | AR_MANAGE_CUSTOMER_PAYING_RELATIONSHIP_ASSIGNMENTS; AR_PAY_REL_ASSIGNMENTS; exact current template/baseline | Stop before candidate generation | Use exact-task export/template workflow; do not substitute task display name or internal XML filename for CSV identity | Every request |  |
| Paying assignment identity | AssignmentType and TreeStructureCode together | Ask for missing business choice or exact hierarchy type | Resolve the named choices; this is the source AltKey and excludes dates | Create and update |  |
| Explicit core create values | StartDateActive and Status in addition to both key fields; optional EndDateActive | Ask for an explicit complete date or status choice | Entity-init defaults exist, but omitted/blank CSV behavior is unqualified; do not silently materialize server current date | Create |  |
| Exact update target and requested fields | One existing AltKey tuple plus explicit changes in StartDateActive; EndDateActive; Status | Clarify missing target or requested change; no accidental create | Use fresh exact-task baseline; key-preservation and operation policy belong to design enforcement | Update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Template structure and row arity | Require AR_PAY_REL_ASSIGNMENTS.csv and ASM_SETUP_CSV_METADATA.xml, exact task/node/BO binding and 27 parsed fields per data row; preserve explicit trailing blanks and reject malformed rows | Candidate package |  |
| CSV versus XML order | Map metadata type by attribute name, then preserve actual CSV header order: AssignmentType,TreeStructureCode,CreatedBy first; XML lists CreatedBy first; never transpose values | Every package mapping |  |
| Date shape | Use the declared strict task adapter date input contract; reject incomplete/ambiguous dates instead of inferring locale; do not infer serialization from database DATE type | Date supplied |  |
| Combined-date relationship | When combined candidate EndDateActive is nonnull, require EndDateActive >= StartDateActive, including equality; compare requested date against the preserved other date on updates; source message key FND:::FND_CMN_END_ERLY_EQ_STRT_DATE | Create or changed date |  |
| Source-known choice domains | Only the exact source-backed AssignmentType codes and task Status A/I choice contract are established; current eligibility and mapping use owning reference lookups; missing import validator is not claimed | Choice input |  |
| String precision | Recorded model precisions do not declare byte-versus-character unit; runtime length-unit enforcement remains TBD until its qualified contract is supplied; never infer from longest exported value | String-length boundary |  |
| Unknown or unresolved requested field | Reject unsupported package fields; do not silently allow CreatedByModule or AttributeCategory/Attribute1–15 from package presence alone; retain their unresolved semantic contracts for the governed exact-field decision | Requested field outside source-backed allowlists |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A function choice needs target verification | Verify | Use the owning lookup definition; unresolved callable contract remains TBD | resolve_paying_relationship_function |
| A hierarchy type needs target verification | Verify | Use the owning lookup definition; do not infer authority from a typed code | resolve_customer_hierarchy_type |
| A status choice needs target verification | Verify | Use the owning lookup definition; do not confuse UI date side effects with FSM behavior | resolve_paying_assignment_status |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.INPUT | step | 10 | validate_input | pass->PAYREL.LOOKUPS;fail->PAYREL.ERROR | none | stop | Every selected request |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-FSM-PACKAGE | Exact-task template/current export evidence in authoring register; release 11.13.27.01.0; one CSV entity, 27 columns and one node. Source rows are not redistributed. |
| SRC-CS-EO | PayingRelationshipAssignmentEO.xml; FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309; attributes53–446, AltKey447–460, date validator581–599 |
| SRC-CS-SERVICE-VO | Service PayingRelationshipAssignmentVO.xml; same recorded revision; EntityUsage50–52, exported attributes53–244, AltKey245–250 |
| SRC-CS-EO-IMPL | PayingRelationshipAssignmentEOImpl.java; same recorded revision; scalar setters and initDefaults771–782 |
| SRC-CS-BO-SEED | SetupBusinessObjectSD.xml; same recorded revision; task BO block5411–5496, alternate-key flags5458/5488 |
