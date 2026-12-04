# Manage Interest Tiers Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_AGING_BUCKET::AgingType, IEX_AGING_BUCKET::BucketName, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::SetCode, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::BucketSequenceNum, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET_LINE.BucketSequenceNum, IEX_AGING_BUCKET_LINE_TRANSLATION::Language -->
<!-- fscr-update-fields: IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type -->

supportedOperations: [create, update]

Create and update are supported authoring operations under SME-IT-C1. Portable identity, field ownership and minimum create inputs are confirmed by SME-IT-C2–C4. Omitted existing rows are preserved under SME-IT-C5. Delete, copy and cleanup remain evidence-unresolved. Blank-cell handling, Status codes, DFFs and translation participation/default/propagation remain bounded gaps under SME-IT-C5–C7. Static support is not live qualification; 26.10 compatibility remains unverified.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Lifecycle contract | Create or update within the exact field markers and immutable selectors; delete/copy/cleanup TBD | Return MISSING for an unresolved capability | Apply SME-IT-C1–C7; qualify candidate-specific gaps and runtime verification before live use | Every proposed operation | |
| Header identity | BucketName + SetCode required on create and as matched update selectors; AgingType + Status additionally required on create | Stop for missing required identity/create fields | SME-IT-C2/C4; physical IDs resolved internally; no key rename operation | Header selected | resolve_reference_data_set |
| Child relationship | Explicit create detail lines supply BucketSequenceNum, DaysStart, DaysTo, Type, ReportHeading1 and parent CSV key prefixes | Stop for missing create line data; do not synthesize rows | SME-IT-C2/C4; Description and ReportHeading2 are optional; blank-cell serialization remains TBD | Base line created or updated | |
| Translation identity | Parent identity + BucketSequenceNum + Language select translation; identity only qualified under SME-IT-C2; translation SourceLang/ReportHeading1/ReportHeading2 create/update contracts unresolved under SME-IT-C7 | Block every translation mutation; this is not overrideable until its lifecycle contract is confirmed | SME-IT-C2/C3/C7; do not infer optional translations or SourceLang defaults | Translation affected or base create participation must be known | resolve_translation_language |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exported shape | Preserve /AgingBucketsVO/AgingBucketsVORow → AgingBucketLines/AgingBucketLinesVORow → AgingBucketLinesTranslation/AgingBucketLinesTranslationVORow. 62 native attributes plus 5 ancestor CSV key-prefix columns = 67 serialized columns: header26, child29, translation12. Position is the serialized CSV ordinal; metadata_position retains the native metadata ordinal. Prefix keys repeat parent identity and are not new business attributes. SME-IT-C2/C5 confirms identity and omitted-row preservation; blank-cell semantics TBD | Package input reviewed | |
| Header string precision | EO BucketName20, Status30, AgingType30, Description240, AttributeCategory30 and Attribute1–15 each150. These are captured string Precision constraints; encoding/FSM boundary behavior TBD | Named header field supplied | |
| Child shape | BucketSequenceNum Long precision18 scale0; DaysStart/DaysTo nonnull BigDecimal metadata; ReportHeading1 nonnull length15 and ReportHeading2 length15. SME-IT-C4 requires sequence, both day bounds, Type and ReportHeading1 on line create; ReportHeading2 optional. No implicit line default | Child field supplied | |
| Child descriptive fields | Type length30, AttributeCategory30, Attribute1–15 each150; DFF context-enabled semantics TBD | Child field supplied | resolve_aging_line_type |
| Translation shape | Both headings length15; Language and SourceLang nonnull metadata strings length4. SME-IT-C2 portable key is parent BucketName+SetCode+BucketSequenceNum+Language. Hidden EO PK differs in representation. Translation participation, source-language defaults and heading propagation TBD under SME-IT-C7 | Translation row supplied | resolve_translation_source_language |
| Audit history | All15 audit/history caller fields are excluded by SME-IT-C3 and VO/EO history metadata; never serialize caller values or invent audit values | Any audit field encountered | |
| Field operation allowlists | Use exact create17/update7 entity-qualified markers, including 5 ancestor key-prefix fields on create. Nine portable key columns are immutable update selectors, not changes. Header AgingType update excluded by while_insert VO metadata; SME ownership does not override this. Translation Language plus 3 ancestor columns qualify identity only; no translation mutable field is permitted on update. Translation SourceLang and both headings have unresolved create/update contracts under C7. All32 DFF field contracts remain TBD | Any operation value supplied | |
| Data authority | SME-IT-C1–C7 is the confirmed product contract for bounded operation/ownership/identity/preservation/code facts; source metadata supplies documented types and constraints. Execution-time resolver/domain/verification qualification remains TBD; supplied values alone do not establish local authority | Validation attempted | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Lookup contract remains Partial | Blocked | TBD - qualify configured values, callable resolver and task eligibility before dependent preview | resolve_reference_data_set |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.VALIDATE | step | 10 | validate_input | valid->IT.LOOKUPS;unresolved->RETURN_ISSUES | none | stop | Create/update supported statically; unresolved candidate-specific capability blocks readiness |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  user-authorized CPTCXCSQY task export ASM_SETUP_CSV_METADATA.xml and entity CSV headers; SRC-CODE-AGING-HEADER-VO: AgingBucketsVO.xml ViewAttribute metadata64–264; SRC-CODE-AGING-HEADER-EO: AgingBucketsEO.xml attributes157–482 and AltKey534–547; SRC-CODE-AGING-CHILD-EO: AgingBucketLinesEO.xml attributes34–465; SRC-CODE-AGING-TRANSLATION-EO: AgingBucketLinesTranslationEO.xml attributes17–147 and key148–165. Exact capture revisions and internal source locations are retained in the external SourceRegister.
