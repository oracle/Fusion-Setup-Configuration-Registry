# Design enforcement

Task: Manage Accounting and Reporting Sequences. Source-backed create and matching update are supported; field certainty is independent. Run Book owns task inputs and orchestration; core.data-loader owns payload processing, preview, approval and writes.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Establish exact business target and unique source-backed matching context |
| 2 | Lifecycle | Apply source state/date restrictions to requested fields |
| 3 | Completeness | Do not advance an unresolved applicable rule as if it passed |

## Assignment lifecycle source trace

Reviewed source: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 label 261202.1801.S. File names below are relative to the accountingSequencing component; no personal ADE path is required. The selected workspace file was inaccessible, so the central source checkout was read. Source establishes behavior, not deployment or successful execution. Evidence ID SRC-SEQ-LIFECYCLE-20261203.

| Requested Operation | Fusion Code Path | Qualified Behavior | FSCR Execution Boundary |
|---|---|---|---|
| End-date a sequence association | ui/page/Assignment.jsff EndDate input; model/entity/SeqAssignmentEOImpl.java setEndDate, lines 499-536; SeqAssignmentEO.xml date validator | EndDate must not precede StartDate; equality is permitted. USED associations also enforce the latest opened accounting-period end boundary. | Product behavior is supported. Existing FSM import cannot independently carry old matching EndDate and new EndDate. Keep the in-place CSV update blocked pending a qualified maintenance service. |
| Match an association during FSM import | accountingSequencingService/applicationModule/AccountingSequencingServiceAMImpl.java, lines 1021-1098 | Incoming EndDate is passed to DupSeqAssignmentVO.ResolvePkForParent. No match allocates a new AssignmentId. | A changed CSV key is not a proven update. Do not alter Type or inject a surrogate ID to bypass matching. |
| Disable a ledger/event sequencing setup | uiModel/applicationModule/FinFunAcctSeqAMImpl.java disableAssignment, lines 409-416 | Sets the current SeqContext ObsoleteFlag to Y and commits. This affects the context, rather than the sequence header or one association's UseStatusCode. | Require an exact context and qualified execution plus verification contract. Active-only export disappearance does not establish disabled persisted state. |
| Disable one sequence association | Assignment.jsff disableAssociation binding; AssignmentPageDef.xml lines 134-144; AsgnTreeTableBean.java lines 132-138; FinFunAcctSeqAMImpl.java lines 471-485 | UI enables the action only for USED rows; AM conditionally requests DISABLED for the selected master/detail association. NEW rows do not qualify. SeqAssignmentEOImpl.setUseStatusCode lines 549-560 preserves posted status in normal sessions. | Native action wiring does not authorize direct CSV status updates or prove a status change succeeded. Reconcile the actual persisted result through the selected supported service. |

Keep existing Core Data Loader ownership for imports. A maintenance request is not authorization to replace a missing FSCR route with a browser action. A registered alternative business object must identify this exact accounting-sequencing domain and expose its update contract; similarly named inventory release-sequence objects are unrelated.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Context or assignment targeting | Blocker |  | Actual import identity is ambiguous, missing or inconsistent with the declared package key | Context matching uses table, event, mapped ledger, nullable legal entity and active flag. Parent assignment finder omits context; first-row selection is not uniqueness proof. SRC-CODE-IMPORT-AM; SRC-CODE-RESOLVER-DUPSEQASSIGNMENT. | No guessed matching |
| Version date changes | Blocker |  | End date precedes start date, versions overlap or used/disabled/obsolete-state restrictions fail | Apply SeqVersionEOImpl and CommonUtil validators, including conditional start-date mutability and used-version open-period boundary. SRC-CODE-JAVA-SEQVERSION; SRC-CODE-DEPENDENCY-COMMONUTIL. | Only a separately confirmed business correction |
| Assignment date or priority changes | Blocker |  | Child dates are outside parent interval or source overlap/priority rules fail | Preserve parent-child interval and source eligibility checks. Unresolved serialization/domain claims stay blocked. SRC-CODE-JAVA-SEQCONTEXT; SRC-CODE-JAVA-SEQASSIGNMENT. | No automatic rewrite |
| Deletion or retirement request | Blocker |  | Physical-delete policy is not established for FSM | Service CanDelete and status/end-date fields do not prove physical deletion or restoration. Obtain operation-specific evidence. SRC-CODE-JAVA-SEQHEADER; SRC-CODE-IMPORT-AM-XML. | No inferred delete |
| Unresolved field behavior | Blocker |  | Applicable serialization/domain/state rule is evidence-unresolved | Retain explicit unresolved field disposition. No override may bypass known invalid values, identity, audit, package integrity or authorization. | Only under active core governance where eligible |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SEQ.DESIGN | step | 50 | design_enforcement | success->SEQ.ERROR_GATE;failure->SEQ.RETURN_ISSUES | SEQ.DEFAULTS | stop | create or update |



## Package identity and actual import selection

| Entity | Declared CSV alternate key |
|---|---|
| ORA_GL_ACCOUNTING_SEQ_PARENT | Name |
| GL_ACCOUNTING_SEQ_OPT | Name |
| ORA_GL_ACC_SEQ_ASSIGN_PARENT | ORA_GL_ACCOUNTING_SEQ_PARENT.Name, Priority, HeaderName, JeSourceKey, JeCategoryKey, AccountingEntryType, StartDate, EndDate |
| ORA_GL_SEQ_ASSIGNMENT | GL_ACCOUNTING_SEQ_OPT.Name, Priority |
| ORA_GL_ACCOUNTING_SEQ_HDR | HeaderName |
| ORA_GL_SEQUENCE_VERSION | VersionName, HeaderName |

These are declared FSM CSV alternate keys with qualified parent-reference aliases resolved from metadata. Name is an environment-scoped package key, not a portable business name. Resolve customer context by table/event/ledger/legal-entity against fresh target data, preserve the target Name, and independently validate the actual source import matcher. Never choose the first result or infer a natural key from observed uniqueness. Parent matcher omits context and AccountingEntryType. A distinct declared CSV key must not be treated as proof of unique import selection. Guard creates against existing matcher results; guard updates and child references against zero/multiple/cross-context matches. Source: SRC-CODE-BO-SEED, SRC-CODE-REFERENCE-SEED, SRC-CODE-IMPORT-AM, SRC-CODE-IMPORT-ALLSEQCONTEXTVO, SRC-CODE-IMPORT-DUPSEQASSIGNMENTVO.

Date and numeric key metadata stay unchanged. Only exact source-qualified blank CSV components may be empty. For nonblank exported date keys accept the proven YYYY-MM-DD and YYYY/MM/DD forms at the internal export boundary; customer date input remains ISO. Do not infer a locale.

The two context CSV representations map to the same SeqContextEO. Coordinate conflicting requests and verify the mirrored requested values in both fresh representations; do not report the expected alias change as unrelated drift or ignore a conflicting value. Disabled-context disappearance is not proof of retirement, so this runtime does not authorize context retirement/reactivation.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: GL_ACCOUNTING_SEQ_OPT::ApplicationShortName, GL_ACCOUNTING_SEQ_OPT::ContextType, GL_ACCOUNTING_SEQ_OPT::DateType, GL_ACCOUNTING_SEQ_OPT::EventCode, GL_ACCOUNTING_SEQ_OPT::LedgerName, GL_ACCOUNTING_SEQ_OPT::LegalEntityIdentifier, GL_ACCOUNTING_SEQ_OPT::Name, GL_ACCOUNTING_SEQ_OPT::ObsoleteFlag, GL_ACCOUNTING_SEQ_OPT::RequireAssignFlag, GL_ACCOUNTING_SEQ_OPT::SortOption, GL_ACCOUNTING_SEQ_OPT::TableName, ORA_GL_ACCOUNTING_SEQ_HDR::Description, ORA_GL_ACCOUNTING_SEQ_HDR::HeaderName, ORA_GL_ACCOUNTING_SEQ_HDR::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::ApplicationShortName, ORA_GL_ACCOUNTING_SEQ_PARENT::ContextType, ORA_GL_ACCOUNTING_SEQ_PARENT::DateType, ORA_GL_ACCOUNTING_SEQ_PARENT::EventCode, ORA_GL_ACCOUNTING_SEQ_PARENT::LedgerName, ORA_GL_ACCOUNTING_SEQ_PARENT::LegalEntityIdentifier, ORA_GL_ACCOUNTING_SEQ_PARENT::Name, ORA_GL_ACCOUNTING_SEQ_PARENT::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::RequireAssignFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::SortOption, ORA_GL_ACCOUNTING_SEQ_PARENT::TableName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::AccountingEntryType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::AccountingEventType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::BalanceType, ORA_GL_ACC_SEQ_ASSIGN_PARENT::DocumentCategory, ORA_GL_ACC_SEQ_ASSIGN_PARENT::EndDate, ORA_GL_ACC_SEQ_ASSIGN_PARENT::EventCode, ORA_GL_ACC_SEQ_ASSIGN_PARENT::HeaderName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::JeCategoryKey, ORA_GL_ACC_SEQ_ASSIGN_PARENT::JeSourceKey, ORA_GL_ACC_SEQ_ASSIGN_PARENT::LedgerName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::LegalEntityIdentifier, ORA_GL_ACC_SEQ_ASSIGN_PARENT::ORA_GL_ACCOUNTING_SEQ_PARENT.Name, ORA_GL_ACC_SEQ_ASSIGN_PARENT::Priority, ORA_GL_ACC_SEQ_ASSIGN_PARENT::StartDate, ORA_GL_ACC_SEQ_ASSIGN_PARENT::TableName, ORA_GL_ACC_SEQ_ASSIGN_PARENT::Type, ORA_GL_SEQUENCE_VERSION::EndDate, ORA_GL_SEQUENCE_VERSION::HeaderName, ORA_GL_SEQUENCE_VERSION::InitialValue, ORA_GL_SEQUENCE_VERSION::ORA_GL_ACCOUNTING_SEQ_HDR.HeaderName, ORA_GL_SEQUENCE_VERSION::StartDate, ORA_GL_SEQUENCE_VERSION::VersionName, ORA_GL_SEQ_ASSIGNMENT::AccountingEntryType, ORA_GL_SEQ_ASSIGNMENT::AccountingEventType, ORA_GL_SEQ_ASSIGNMENT::BalanceType, ORA_GL_SEQ_ASSIGNMENT::DocumentCategory, ORA_GL_SEQ_ASSIGNMENT::EndDate, ORA_GL_SEQ_ASSIGNMENT::EventCode, ORA_GL_SEQ_ASSIGNMENT::GL_ACCOUNTING_SEQ_OPT.Name, ORA_GL_SEQ_ASSIGNMENT::HeaderName, ORA_GL_SEQ_ASSIGNMENT::JeCategoryKey, ORA_GL_SEQ_ASSIGNMENT::JeSourceKey, ORA_GL_SEQ_ASSIGNMENT::LedgerName, ORA_GL_SEQ_ASSIGNMENT::LinkContextType, ORA_GL_SEQ_ASSIGNMENT::LinkEndDate, ORA_GL_SEQ_ASSIGNMENT::LinkHeaderName, ORA_GL_SEQ_ASSIGNMENT::LinkJeCategoryKey, ORA_GL_SEQ_ASSIGNMENT::LinkJeSourceKey, ORA_GL_SEQ_ASSIGNMENT::LinkStartDate, ORA_GL_SEQ_ASSIGNMENT::Priority, ORA_GL_SEQ_ASSIGNMENT::StartDate, ORA_GL_SEQ_ASSIGNMENT::TableName, ORA_GL_SEQ_ASSIGNMENT::Type -->
<!-- fscr-update-fields: GL_ACCOUNTING_SEQ_OPT::DateType, GL_ACCOUNTING_SEQ_OPT::RequireAssignFlag, GL_ACCOUNTING_SEQ_OPT::SortOption, ORA_GL_ACCOUNTING_SEQ_HDR::Description, ORA_GL_ACCOUNTING_SEQ_HDR::ObsoleteFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::DateType, ORA_GL_ACCOUNTING_SEQ_PARENT::RequireAssignFlag, ORA_GL_ACCOUNTING_SEQ_PARENT::SortOption, ORA_GL_SEQUENCE_VERSION::EndDate, ORA_GL_SEQUENCE_VERSION::InitialValue, ORA_GL_SEQUENCE_VERSION::StartDate, ORA_GL_SEQ_ASSIGNMENT::AccountingEntryType, ORA_GL_SEQ_ASSIGNMENT::AccountingEventType, ORA_GL_SEQ_ASSIGNMENT::DocumentCategory -->

## Nested parent carriers

The qualified parent-reference columns identify required parent rows in the same XML hierarchy. Normalization materializes existing header/context carriers from the fresh target snapshot and exposes them in packageCarriers in the preview. Their business values remain unchanged except for explicitly requested same-context changes. Version header and qualified header reference must agree. Missing parents are not invented, and independent build/validate entrypoints reject child blueprints without their full declared carriers. When two context groups carry the same logical context, their complete non-audit values must agree to prevent a later group restoring an older value. Sources: SRC-CODE-BO-SEED; SRC-CODE-REFERENCE-SEED; SRC-CODE-IMPORT-AM.

<!-- E2E-DISCOVERY:SEQ-SEM008-VERIFIED-CHARACTER-CEILINGS -->
## Preserve values at verified size boundaries

Reject an overlong input before candidate creation and require the user to correct the intended business value. Never truncate keys, values or parent-reference aliases. Apply only the exact fieldConstraints declared by the source-backed adapter; keep package matching, unsupported-field, domain, numeric/date and approval controls unchanged. Character ceilings are necessary bounds, not a claim about database BYTE/CHAR semantics. Sources SRC-SEM008-CHARACTER-CEILING.

<!-- E2E-DISCOVERY:SEQ-REST-REFERENCE-NAME-RESOLUTION -->
## REST names never replace FSM identity

Resolve a journal display name to its REST internal name, then join that internal name to a fresh same-target journal source/category FSM export to recover JeSourceKey/JeCategoryKey. Preserve explicit and link keys; reject any disagreement or missing/ambiguous mapping. Ledger and legal entity labels must resolve uniquely in the selected environment/locale. Record the proof in the immutable preview; a name lookup does not expand write eligibility or authorize import. Source SRC-REST-NAME-CORE-ROUTE.

<!-- E2E-DISCOVERY:SEQ-ASSIGNMENT-CREATE-DEFAULTS-20261203 -->
## Assignment default provenance and preservation

The defaulting resource owns the six assignment create defaults requested in SRC-USER-SEQ-DEFAULTS-20261203. Before candidate generation, apply those declared defaults only to omitted create inputs, retain explicit user values including explicit blanks as supplied input, and disclose applied defaults in the immutable preview. On update preserve unspecified existing values. A default never changes a targetKey, an insert-only/write boundary, parent/link selection, lookup validation or candidate-bound approval. Do not infer that All is null, a wildcard or a proven configured lookup code; retain normal application/reference validation.
