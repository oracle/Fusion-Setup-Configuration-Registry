# Design Enforcement

Task: IEX_MANAGE_AGING_METHODS / Manage Aging Methods. Business outcome: group receivables into agreed aging periods. Keep header, ordered lines and their translations associated. Run Book owns orchestration and Data Loader owns candidate assembly, preview, approval and writes.

EO validations establish source-level behavior; they do not establish target-release import success. The 26D UI documents contiguous -9999..9999 coverage and read-only endpoints; commented source validators are not active import proof.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resulting design | Evaluate baseline plus requested changes, preserving omitted children |
| 2 | Domain checks | Apply sourced line/header rules and configured prerequisites |
| 3 | Application boundaries | Disclose unresolved import/default/translation/DFF behavior before the active approval workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Aging line cardinality | Qualification |  | Published UI guidance describes 2–7 lines, but a universal FSM import maximum is not qualified | Use the complete agreed ordered design; no inferred AP rule or maximum-volume claim | Only explicit corrected design |
| Every resulting line | Error |  | DaysStart must be strictly less than DaysTo; reject inverted/equal bounds and negative-to-positive spans | Correct integer day bounds | Only explicit corrected design |
| Non-INTTIER sequence zero | Error |  | First sequence-zero start must be -9999 under registered line validation | Retain source-backed boundary | Only explicit corrected design |
| Adjacent ordered lines | Error |  | Next DaysStart minus previous DaysTo must equal 1; reject overlap or gaps | Correct agreed contiguous intervals | Only explicit corrected design |
| Resulting method anchors | Error |  | Require at least one CURRENT line ending at 0 and at least one PAST line starting at 1; later PAST lines may start later | Validate exact accepted Type separately | Only explicit corrected design |
| Dependent report | Error |  | Verify intended report selection through its owning workflow before business acceptance; preserve a visible unverified report outcome when unavailable, and do not mutate the report from this task | Verify report selection before business acceptance | No automatic report mutation |
| Translations and DFF | Error | resolve_aging_translation_language | For a requested translation, require target-installed language/source-language evidence and exact parent-line keys; do not infer fallback or heading preservation | Keep translations attached to exact parent lines | Only explicit corrected design |
| DFF fields requested | Error | resolve_aging_dff_configuration | For requested DFF fields, require deployed entity-specific context/segment constraints; hold those fields when evidence is absent | Apply distinct header and line DFF definitions | Only explicit corrected design |
| Lifecycle other than create/update | Error |  | Delete, key rename/move, resequencing and end-date operations lack transport proof | Clarify supported alternative; never delete referenced methods | No inferred lifecycle support |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_aging_translation_language | translation requested | Verified target-installed Language and SourceLang for the requested translation; no inferred fallback; stop that request if unavailable | ora_reference_lookups.md |
| resolve_aging_dff_configuration | DFF requested | Verified deployed header or line context, segments, mandatory segments and value-set contract for the requested DFF; stop that request if unavailable | ora_reference_lookups.md |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX.DESIGN | decision | 50 | design_enforcement | pass->IEX.RETURN_READY;invalid->IEX.RETURN_ISSUES | none | stop | create or update |


<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_AGING_BUCKET_LINE::BucketSequenceNum, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE::AttributeCategory, IEX_AGING_BUCKET_LINE::Attribute1, IEX_AGING_BUCKET_LINE::Attribute2, IEX_AGING_BUCKET_LINE::Attribute3, IEX_AGING_BUCKET_LINE::Attribute4, IEX_AGING_BUCKET_LINE::Attribute5, IEX_AGING_BUCKET_LINE::Attribute6, IEX_AGING_BUCKET_LINE::Attribute7, IEX_AGING_BUCKET_LINE::Attribute8, IEX_AGING_BUCKET_LINE::Attribute9, IEX_AGING_BUCKET_LINE::Attribute10, IEX_AGING_BUCKET_LINE::Attribute11, IEX_AGING_BUCKET_LINE::Attribute12, IEX_AGING_BUCKET_LINE::Attribute13, IEX_AGING_BUCKET_LINE::Attribute14, IEX_AGING_BUCKET_LINE::Attribute15, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading1, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::Language, IEX_AGING_BUCKET_LINE_TRANSLATION::SourceLang, IEX_AGING_BUCKET::BucketName, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET::AgingType, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::AttributeCategory, IEX_AGING_BUCKET::Attribute1, IEX_AGING_BUCKET::Attribute2, IEX_AGING_BUCKET::Attribute3, IEX_AGING_BUCKET::Attribute4, IEX_AGING_BUCKET::Attribute5, IEX_AGING_BUCKET::Attribute6, IEX_AGING_BUCKET::Attribute7, IEX_AGING_BUCKET::Attribute8, IEX_AGING_BUCKET::Attribute9, IEX_AGING_BUCKET::Attribute10, IEX_AGING_BUCKET::Attribute11, IEX_AGING_BUCKET::Attribute12, IEX_AGING_BUCKET::Attribute13, IEX_AGING_BUCKET::Attribute14, IEX_AGING_BUCKET::Attribute15, IEX_AGING_BUCKET::SetCode, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET_LINE.BucketSequenceNum -->
<!-- fscr-update-fields: IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE::AttributeCategory, IEX_AGING_BUCKET_LINE::Attribute1, IEX_AGING_BUCKET_LINE::Attribute2, IEX_AGING_BUCKET_LINE::Attribute3, IEX_AGING_BUCKET_LINE::Attribute4, IEX_AGING_BUCKET_LINE::Attribute5, IEX_AGING_BUCKET_LINE::Attribute6, IEX_AGING_BUCKET_LINE::Attribute7, IEX_AGING_BUCKET_LINE::Attribute8, IEX_AGING_BUCKET_LINE::Attribute9, IEX_AGING_BUCKET_LINE::Attribute10, IEX_AGING_BUCKET_LINE::Attribute11, IEX_AGING_BUCKET_LINE::Attribute12, IEX_AGING_BUCKET_LINE::Attribute13, IEX_AGING_BUCKET_LINE::Attribute14, IEX_AGING_BUCKET_LINE::Attribute15, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading1, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::SourceLang, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::AttributeCategory, IEX_AGING_BUCKET::Attribute1, IEX_AGING_BUCKET::Attribute2, IEX_AGING_BUCKET::Attribute3, IEX_AGING_BUCKET::Attribute4, IEX_AGING_BUCKET::Attribute5, IEX_AGING_BUCKET::Attribute6, IEX_AGING_BUCKET::Attribute7, IEX_AGING_BUCKET::Attribute8, IEX_AGING_BUCKET::Attribute9, IEX_AGING_BUCKET::Attribute10, IEX_AGING_BUCKET::Attribute11, IEX_AGING_BUCKET::Attribute12, IEX_AGING_BUCKET::Attribute13, IEX_AGING_BUCKET::Attribute14, IEX_AGING_BUCKET::Attribute15 -->

## Hierarchical package and effective-design contract

Carry each requested line's exact matching header; carry each requested translation's line and header. Reuse explicit parent operations, otherwise copy the fresh-baseline parent unchanged with audit fields blank. Reject missing/wrong-set parents, modified supporting values and removed supporting rows. Do not infer a parent from a similar name.

For a new method, require explicit Status, AgingType and complete agreed ordered lines. Do not rely on automatic default lines. For changed lines, validate the resulting complete sibling set: sequence consecutive from zero, first range starts -9999, integer day boundaries, start strictly below end, no negative-to-positive crossing, no overlap or gap, a CURRENT line ending0 and at least one PAST line starting1. Other PAST lines may start later. Require ReportHeading1 and source-defined15-character headings. Atomic preflight does not establish transactional rollback.

Translation changes require an exact parent line and explicit SourceLang with verified target language evidence. DFF scalar transport is conditional: require matching entity-specific deployed context/segment configuration for AR_AGING_BUCKETS or AR_AGING_BUCKET_LINES. Keep optional DFF and translation gaps local to requested fields. Never copy another team's context or lookup values. DFF clearing remains unqualified.

Source chain: exact AgingServiceAM.importData/readXML, linked service AM/VOs, AgingBucketsEOImpl/AgingBucketLinesEOImpl, DFF registration and framework-owner FAQ. Peer implementation patterns are references, not IEX import evidence.
