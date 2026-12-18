# Community membership registration checklist

Use this checklist after the [discovery workflow](community-membership-workflow.md).
It records what must be established before enabling each operation. Resource and
field candidates below come from the earlier source review; current deployment
must confirm them. Matching names alone never establish an executable contract.

| Business operation | Candidate component and fields | Specific unresolved evidence |
|---|---|---|
| add_manager | userAccess; userAccessPersonId, userAccessType; POST | Manager enum, parent key, create-required fields, exact person eligibility and distinct role result |
| add_member | direct membershipCriteria; membershipCriteriaType, membershipType; POST | Source enum/identity confirmed in VM follow-up; deployed mapping, processing receipt and final userAccess role remain open |
| change_member_type | userAccess; userAccessNumber, userAccessType; PATCH | Role key resolution, regular/required enum mapping, effective dating and required-learning effects |
| remove_member | `userAccess`; `learningItemNumber` + `userAccessNumber`; `PATCH`; `userAccessStatus=ORA_ASSN_REC_WITHDRAWN`; `userAccessStatusChangeType=ORA_WITHDRAW_SPEC` | UI HAR shows this exact withdrawal transition; the qualification environment registration snapshots confirm both fields and keys for all three subtypes. Live Data Loader withdrawal and retained-manager readback passed across all three types on 15 October 2026 |
| remove_manager | `userAccess`; `learningItemNumber` + `userAccessNumber`; same UI-observed PATCH transition | the qualification environment registration snapshots confirm the fields and keys. Keep at least one other active manager; live withdrawal and retained-manager readback passed across all three types on 15 October 2026 |
| approve_request | userAccess is a candidate, exact route unconfirmed | Pending identity, method/action, payload and resulting voluntary membership |
| reject_request | userAccess is a candidate, exact route unconfirmed | Pending identity, method/action, payload and retained rejected state |

For every row, capture the following in a project-specific evidence matrix:

| Evidence | Record and verify |
|---|---|
| Provenance | Environment, Run Book binding, capture time, source revision and fingerprint; distinguish cached payload, source and live response |
| Ancestry | Business object and discriminator; complete parent chain; distinguish direct membershipCriteria from nested group criteria |
| Parent key | Registered PARENT fields and user-key alternatives; exact selected parent ID/number; no inherited catalog-association assumptions |
| Local key | Actual role/criterion key; LOCAL mapping and update lookup; person ID alone is not a role key |
| Actions | Registered MERGE capability, advertised collection/item methods and any action contract; no guessed DELETE |
| Fields | Unique template and registered attributes; writable-on-create/update behaviour; required/excluded fields and header-only values |
| Limits and enums | Explicit DataLength/precision, lookup/LOV source, mandatory flags; absence means unknown, never fabricated constraints |
| Effective dating | Enable userAccess Is Effective Date; publish/reconcile and confirm effectiveOf in live metadata/template. Removal requires RangeMode=UPDATE, independently confirmed by the member-removal HAR and live loads |
| Access | Operation-specific and subtype-specific access plus authorized person lookup; GET success does not prove write access |
| Processing | Receipt/job/status, expected eventual role result, bounded wait and uncertain-write reconciliation |
| Preservation | Other roles and memberships, active manager minimum and required-learning effects |
| Verification | Exact parent/person/role readback, complete pagination and expected terminal state |

Discovery reports missing components/Describe children, duplicate columns or
attributes, unknown required-field flags, key candidates and field writability.
It always leaves mutation_ready false. Key candidates are reported for review;
no generic inference selects a parent user-key set or local surrogate mapping.

Classify each evidence item as confirmed, absent in captured evidence, unconfirmed,
or contradicted. Keep a source reference, observation date and next action per gap.
Historical absence from an APEX payload is not a current deployment defect.
Only propose BO registration changes after comparing current registration with a
proven service contract. Processing/exclusion/concurrency gaps may require backend
work instead of registration changes. Never publish changes from this checklist alone.

See [12 October VM follow-up](community-membership-operation-contract.md) for confirmed source enums, direct criterion processing and remaining live gaps.
