# Enrollment, title and processing provenance — 13 October 2026

Historical findings from SPL 1.7.2 / Catalog 1.13.2. Current behavior is defined
in [state and verification](state-and-verification.md); execution and retention
are defined in [fixed execution](fixed-execution.md). These notes do not certify a live route.

## Enrollment semantics

Current [Oracle enrollment-period guidance](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f39633.htm)
distinguishes publication-aligned enrollment from an independent Specific date
range. Read the current learningItemEnrollCondition LOV and enabled/effective
setup codes, then bind the selected mode and resulting date group to the owner
findings. Never copy a lookup result between targets or renew its timestamp.

Read-only source inspection used the healthy gparuchu_bronze1 view at label
FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261011.1800.S. The subsequently supplied deployed label is
FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261011.0930.S, so label identity differs;
relevant-file equivalence was initially unverified. Later exact-label reads
qualified fourteen relevant files, as recorded in source-qualified-processing.md;
this does not qualify every deployed binary. Beneath hcm/components/hcmLearn/common/model/src/
oracle/apps/hcm/learn/common/model/items/digitallearning:

- util/DigitalLearningValidationUtil.java, validateLearningItemEnrollmentRules
  and syncEnrollmentDates (lines 978–1036), apply to all five affected mode/date
  attributes. Missing mode defaults to ORA_WHEN_VISIBLE. That mode copies a
  non-null publication start and always copies publication end, including null.
- The same file, validateLearningItemEnrollmentDates (lines 780–800), requires
  non-null publication/enrollment starts for an independent range and rejects
  an enrollment end before its start. Do not infer omitted POST defaults.

Only qualified, exact derived effects enter the approval preview and read-back
allowance. A different calendar date remains a failure. Legacy receipt reads
retain their original validation version and strict expected-value comparison;
they cannot authorize new preparation under old rules.

## Title-only queries

[Oracle collection documentation](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-get.html)
and target Describe advertise learningItemTitle as queryable. Live controls
nevertheless missed independently readable Draft and Active items. Exact-number
queries worked; adding the correct title filter to an exact-number finder worked,
and adding the wrong title returned no match.

The reviewed view/DigitalLearningVO.xml defines learningItemTitleFromDB as an
entity-backed Name (line 2613) but learningItemTitle as IsSelected=false and
IsPersistent=false (line 2917). The public getter delegates to the database
attribute in DigitalLearningVORowImpl.java (lines 5011–5024). This is a plausible
explanation for different database-filter and fetched-row behavior, not a
confirmed deployed-runtime root cause. No corrected public title-only route
passed positive, missing-title and duplicate controls. Do not query the hidden
database attribute. The separately qualified specialist index adapter is described
in [search and read-back qualification](search-and-readback-repair.md). Retain public REST title lookup as
unavailable/inconclusive on failed controls and resolve mutations by number/ID.

## Processing evidence

entity/SelfPacedDLELearningLearningItemDEOImpl.java (lines 92–118) submits
CoordinateLearningCatalogChangesJob after commit, independently of the parent
status flags. The returned job number is logged; it is not returned by this
method as an item-level REST receipt. Empty changeRequests/messages cannot
prove that submission or its completion. Draft alone is not an exemption.

Oracle lists [Process Learning Catalog Items](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
separately from [initial search-index ingestion](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html).
A supplied ESS request may report SUCCEEDED while omitting its definition,
parameters, item scope and observation time. Preserve that raw state and any
conflicting Core flag, but keep item processing unverified. The SPL evidence
interpreter accepts attributable catalog-processing success/failure/pending or
an explicitly source-backed operation/content exemption. It never submits jobs
or changes Core's status interpretation.

The remaining qualification work is to connect a target-supported process or
item status to each exact post-load observation. A process name, global ingest
success or matching lifecycle flags does not provide that connection.

See [source-qualified processing](source-qualified-processing.md) for the later
operation-specific trace and the 1.7.3 / 1.13.3 qualification changes.
