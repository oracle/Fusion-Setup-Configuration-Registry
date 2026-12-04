# Manage Late Charge Schedules: input validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULES::ScheduleName, AR_CHARGE_SCHEDULE_HEADER::BucketName, AR_CHARGE_SCHEDULE_HEADER::EndDate, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::SetCode, AR_CHARGE_SCHEDULE_HEADER::StartDate, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_HEADER::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::BucketName, AR_CHARGE_SCHEDULE_LINE::BucketSequenceNum, AR_CHARGE_SCHEDULE_LINE::Rate, AR_CHARGE_SCHEDULE_LINE::SetCode, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULES.ScheduleName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.StartDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.EndDate, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.BucketName, AR_CHARGE_SCHEDULE_LINE::AR_CHARGE_SCHEDULE_HEADER.SetCode -->
<!-- fscr-update-fields: AR_CHARGE_SCHEDULES::ScheduleDescription, AR_CHARGE_SCHEDULE_HEADER::ScheduleHeaderType, AR_CHARGE_SCHEDULE_HEADER::Status, AR_CHARGE_SCHEDULE_LINE::Amount, AR_CHARGE_SCHEDULE_LINE::Rate -->

Validate the exact task and explicit create/update intent. Nineteen wire create selectors comprise thirteen own business fields and six source-backed ancestor selectors. Five non-key business fields are mutable. Forty-eight DFF fields remain governed unresolved inputs; fifteen audit fields reject caller values. Neither a ready validation rule nor a successful offline build establishes live qualification.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Root identity | ScheduleName | Return MISSING | Require an explicit exact name; check qualified baseline uniqueness | Every operation |  |
| Complete hierarchy identity | Header root/set/tier/start/end; line full header plus own set/tier/sequence | Return MISSING | Require all five/eight key properties, including explicit blank EndDate; reject missing properties, JSON null and blank reference values | Child operations |  |
| Fresh current baseline | Exact task/environment/release package | Return MISSING | Read baseline with exact schema/header checks; reject duplicate qualified identities; retain unqualified rows as preservation-only data | Every operation |  |
| Explicit create inputs | Required source fields and intended method/status/charge | Return MISSING | Require explicit source-required values; never synthesize defaults from an export or UI expression | Create |  |
| Reference evidence | Full targetKey, requestedValue, environment, release, resolver and nonempty evidence | Return MISSING | Require selected approved workflow evidence for every imported child identity reference, including unchanged ancestor context; generic or override claims do not satisfy hard identity controls | Child operations | resolve_interest_tier |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Identity immutability | Reject all fourteen identity occurrences in mutable values and every identity override; integer sequence aliases denote the same integer key | Every operation |  |
| Date input and ordering | Require exact ISO calendar dates; source EndDate alone allows explicit blank; StartDate must be strictly before finite EndDate | Dates supplied |  |
| Rate | Require a finite decimal and Rate greater than or equal to zero; no invented cap/scale/Amount equivalent | Rate supplied |  |
| Complete create row | Every candidate business cell must equal an explicit target/value/default or blank; reject injected DFF or other unrequested cells | Create |  |
| Preserved values | Preserve every unrequested business cell and row; service-owned audit cells are cleared in candidates | Update and reconciliation |  |
| Configured fields | Preserve unrequested DFFs; requested changes require deployed segment/context/value-set evidence under the governed unresolved-field contract | DFF requested | resolve_dff_context |
| Known invalid input | Reject unknown fields, caller audit values, duplicate/conflicting operations and incomplete identities atomically | Every request |  |

## Complete Field Dispositions

Eighty-two wire attributes equal seventy-six own attributes plus six exact inherited CSV ancestor selectors. Empty inherited metadata types stay empty in ASM XML; the runtime derives date validation from the referenced parent attribute without changing the fingerprint.

| Entity | Field | Package type | Input ownership | Create | Update | Validation boundary | Resolver | Source IDs |
|---|---|---|---|---|---|---|---|---|
| AR_CHARGE_SCHEDULES | ScheduleName | string | Business request within source contract | supported | unresolved | Never override or mutate identity |  | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | ScheduleDescription | string | Business request within source contract | supported | supported | Preserve unless explicitly requested and qualified |  | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | AttributeCategory | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute1 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute2 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute3 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute4 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute5 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute6 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute7 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute8 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute9 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute10 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute11 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute12 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute13 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute14 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | Attribute15 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-ROOT-VO, SRC-CS-ROOT-EO, SRC-CS-ROOT-IMPL |
| AR_CHARGE_SCHEDULES | CreatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-ROOT-VO |
| AR_CHARGE_SCHEDULES | CreationDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-ROOT-VO |
| AR_CHARGE_SCHEDULES | LastUpdatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-ROOT-VO |
| AR_CHARGE_SCHEDULES | LastUpdateDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-ROOT-VO |
| AR_CHARGE_SCHEDULES | LastUpdateLogin | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-ROOT-VO |
| AR_CHARGE_SCHEDULE_HEADER | AR_CHARGE_SCHEDULES.ScheduleName | inherited string | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_HEADER | StartDate | date | Business request within source contract | supported | unresolved | Never override or mutate identity |  | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | EndDate | date | Business request within source contract | supported | unresolved | Never override or mutate identity |  | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | BucketName | string | Business request within source contract | supported | unresolved | Never override or mutate identity | resolve_interest_tier | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | SetCode | string | Business request within source contract | supported | unresolved | Never override or mutate identity | resolve_reference_set | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | ScheduleHeaderType | string | Explicit selected method for FSM import | supported | supported | Preserve unless explicitly requested and qualified; UI VO permits edits only during insertion, so no UI update is inferred | resolve_charge_method | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE, SRC-UI-CHARGE-SCHEDULE-HEADER-VO |
| AR_CHARGE_SCHEDULE_HEADER | Status | string | Business request within source contract | supported | supported | Preserve unless explicitly requested and qualified | resolve_schedule_status | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | AttributeCategory | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute1 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute2 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute3 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute4 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute5 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute6 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute7 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute8 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute9 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute10 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute11 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute12 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute13 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute14 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | Attribute15 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-HDR-VO, SRC-CS-HDR-EO, SRC-CS-HDR-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_HEADER | CreatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-HDR-VO |
| AR_CHARGE_SCHEDULE_HEADER | CreationDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-HDR-VO |
| AR_CHARGE_SCHEDULE_HEADER | LastUpdatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-HDR-VO |
| AR_CHARGE_SCHEDULE_HEADER | LastUpdateDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-HDR-VO |
| AR_CHARGE_SCHEDULE_HEADER | LastUpdateLogin | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-HDR-VO |
| AR_CHARGE_SCHEDULE_LINE | AR_CHARGE_SCHEDULES.ScheduleName | inherited string | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_LINE | AR_CHARGE_SCHEDULE_HEADER.StartDate | inherited date | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_LINE | AR_CHARGE_SCHEDULE_HEADER.EndDate | inherited date | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_LINE | AR_CHARGE_SCHEDULE_HEADER.BucketName | inherited string | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_LINE | AR_CHARGE_SCHEDULE_HEADER.SetCode | inherited string | Immutable derived ancestor selector | supported | unresolved | Never override or mutate identity |  | SRC-CS-BO-REFERENCE-SEED |
| AR_CHARGE_SCHEDULE_LINE | BucketSequenceNum | long | Business request within source contract | supported | unresolved | Never override or mutate identity | resolve_interest_tier_level | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | BucketName | string | Business request within source contract | supported | unresolved | Never override or mutate identity | resolve_interest_tier | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | SetCode | string | Business request within source contract | supported | unresolved | Never override or mutate identity | resolve_reference_set | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Amount | decimal | Business request within source contract | supported | supported | Preserve unless explicitly requested and qualified |  | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Rate | decimal | Business request within source contract | supported | supported | Preserve unless explicitly requested and qualified |  | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | AttributeCategory | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute1 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute2 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute3 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute4 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute5 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute6 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute7 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute8 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute9 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute10 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute11 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute12 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute13 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute14 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | Attribute15 | string | Business request within source contract | unresolved | unresolved | Preserve unless explicitly requested and qualified | resolve_dff_context | SRC-CS-LINE-VO, SRC-CS-LINE-EO, SRC-CS-LINE-IMPL, CODE-HOOK-CANDIDATE |
| AR_CHARGE_SCHEDULE_LINE | CreatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-LINE-VO |
| AR_CHARGE_SCHEDULE_LINE | CreationDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-LINE-VO |
| AR_CHARGE_SCHEDULE_LINE | LastUpdatedBy | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-LINE-VO |
| AR_CHARGE_SCHEDULE_LINE | LastUpdateDate | dateTime | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-LINE-VO |
| AR_CHARGE_SCHEDULE_LINE | LastUpdateLogin | string | Service-owned audit | unsupported | unsupported | Reject caller input |  | SRC-CS-LINE-VO |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCS-VALIDATE-INPUT | decision | 10 | validate_input | valid->LCS-CHECK-DEPENDENCIES;invalid->LCS-HANDLE-ERROR | none | stop | Every selected request; validate exact applicable field/identity contract and return precise missing evidence |
