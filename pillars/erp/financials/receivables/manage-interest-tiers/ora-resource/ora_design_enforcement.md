# Manage Interest Tiers Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_AGING_BUCKET::AgingType, IEX_AGING_BUCKET::BucketName, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::SetCode, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::BucketSequenceNum, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET_LINE.BucketSequenceNum, IEX_AGING_BUCKET_LINE_TRANSLATION::Language -->
<!-- fscr-update-fields: IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type -->

supportedOperations: [create, update]

Create and update are supported under SME-IT-C1 with exact field markers. SME-IT-C2–C5 confirms portable matching, immutable selectors, ownership, explicit create lines and preservation of omitted existing rows. Delete/copy/cleanup remain evidence-unresolved. Blank updates, DFFs and Status domain remain blocked where affected. Every translation mutation is blocked under C7 until its lifecycle contract is confirmed; ownership alone is not mutation support and no override may enable it; static support is not live qualification.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and authority | Keep Interest Tiers distinct from general aging and charge schedules; establish authoritative evaluation inputs |
| 2 | Range and linkage | Evaluate qualified day, sequence, contiguity and identity evidence |
| 3 | Lifecycle gate | Require qualified operation, preservation, verification and release compatibility before preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Child days evaluated | Error | TBD - authoritative evaluation inputs and applicable runtime method | Reviewed child validator requires nonnull DaysStart.compareTo(DaysTo) < 0; equal fails | Preserve exact strict inequality; do not relax to <= | No automatic correction |
| INTTIER general-aging exceptions | Error | TBD - execution-time evaluation authority; SME-IT-C6 confirms INTTIER task mapping | Do not apply CURRENT end0, PAST start1, min2/max7 child-count or negative-crossing/firstline-start rules gated by AgingType != INTTIER | Record exemption; no maximum tier count follows from an exempt max7 rule | No invented count or sentinel rows |
| Sequence and contiguous buckets | Error | TBD - authoritative child set and order | Header method validators have no INTTIER gate; traversal helper and intValue conversions are implementation-specific | Qualify actual sequence/contiguity behavior; do not generalize beyond captured code | No resequencing or range rewriting |
| Identity or omitted children | Error | TBD - runtime verification and complete affected-row evidence | SME-IT-C2 uses BucketName+SetCode, parent+BucketSequenceNum, line+Language. Nine portable key columns are immutable update selectors; key change is not rename/resequence. SME-IT-C5 preserves omitted existing unrelated aging records, lines and translations; this does not define blank-cell handling or create-time translation defaults | Preserve omitted existing rows; reject key-changing updates and block requested blank updates pending qualification | No delete/copy/cleanup or automatic resequence |
| Preview or mutation requested | Error | TBD - candidate capability, configured domains, runtime verification and release qualification | Create/update statically supported, but Status codes, blank-cell effects, all32 DFF contracts, all translation mutation contracts including SourceLang/both headings, translation participation/default/propagation, safe runtime verification and 26.10 compatibility remain unresolved | Block only affected capability; do not describe all lifecycle operations as unproven | No readiness bypass, translation-mutation override or manufactured defaults |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.DESIGN | step | 50 | design_enforcement | qualified->IT.GATE;unresolved->RETURN_ISSUES | IT.DEFAULTS | stop | Before any preview; execution-time data authority remains unresolved |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  SRC-CODE-AGING-CHILD-EOIMPL: AgingBucketLinesEOImpl.java validateDaysToGreaterThanDaysFrom747–759; SRC-CODE-AGING-CHILD-EO: AgingBucketLinesEO.xml validator conditions560–590; SRC-CODE-AGING-HEADER-EO: AgingBucketsEO.xml validator conditions656–720; SRC-CODE-AGING-HEADER-EOIMPL: AgingBucketsEOImpl.java validateBucketSequence/getNextRow796–911 and validateContiguousBuckets1025–1091. Exact capture revisions and internal source locations are retained in the external SourceRegister.
