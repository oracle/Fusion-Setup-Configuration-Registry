# Specify Ledger Options Defaulting Rules

Use the same retained-earnings transformation for both roles. Its source is the supplied business value, never a resolved CCID or a replacement returned by an account lookup.

## Population Classes

| Population Class | Policy |
|---|---|
| User supplied | Retained earnings has no business default. Explicit earlier input is reusable; a displayed/exported value alone is not user confirmation for initial completion |
| Format derived | Encode the exact supplied segments in the target COA's physical positions; this is serialization, not account validation |
| Resolver derived | Ledger/parent identity, period membership and enabled language code come from their declared references |
| Export derived or inherited | Preserve existing unrequested options, alias-only fields, closure rows, headers and service-owned values |
| Controlled role default | Use only a proven same-release, same-role new-ledger baseline; never overwrite a supplied value or an established option |
| Intentional blank | Preserve blanks where permitted; do not coerce every blank flag to N or use create-time blank language in an assigned-method options save |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Ledger identity and scope | No default | Always | No | resolve_target_ledger |
| RetEarnCcidSegments | Exact supplied segment values transformed into the package's multiline vector; preserve existing when omitted on a completed-options edit | Initial PL/SL completion or explicit retained-earnings change | No; no account lookup, substitution, padding of segment text or CCID creation | read_coa_format_evidence |
| FirstLedgerPeriodName | No business default; preserve existing on unrelated edits | Initial SL completion, PL operational/open readiness or explicit change | No | resolve_first_open_period |
| FutureEnterablePeriodsLimit | Required explicit integer for initial SL completion; preserve existing for PL, otherwise propose 1 only for a matching new PL baseline | Role-specific initial completion or explicit override | No | read_options_export |
| SlaAccountingMethodCode, SlaAccountingMethodType | STANDARD_ACCRUAL, S for a newly FSCR-created PL or SL at any conversion level; preserve established method on other edits | New-ledger flow or existing options edit | No direct arbitrary-method authoring | read_accounting_method_evidence |
| SlaDescriptionLanguage | Preserve authoritative existing code; if blank for the new assigned-method save use returned enabled English code | Newly FSCR-created PL/SL options save | No hardcoded EN or US | resolve_method_language |
| RequestedAccountingMethodName, MethodChangeUIHandoffRequired | Exact desired alternative and Y, only in a non-CSV handoff receipt | Another method explicitly requested | Never add receipt fields to CSV | read_accounting_method_evidence |
| NumberOfProcessors, ProcessingUnitSize, ProjectsImplementedTrans, CreateJeFlag, AutorevAfterOpenPrdFlag, EnfSeqDateCorrelationCode | 1, 5000, false, Y, Y, N respectively | Proven same-release new PRIMARY baseline; existing values take precedence | No; do not extrapolate these PL defaults to an SL | read_options_export |
| SequencingModeCode, SingleCurrencyJournalFlag, BalanceMjeByCurrencyFlag | Preserve inherited secondary values exactly | SECONDARY target | No | read_options_export |
| CumTransCcidSegments, ResEncumCcidSegments, RoundingCcidSegments, SlaEntCurBalSusSegments, SlaLedgerCurBalSusSegments, IntercoGainLossSegments, CrossLgrClrAccSegments, SuspenseAccountCcidSegments | Preserve existing or intentional blank when optional family omitted | Optional account-backed families | No; requested supported posting accounts use resolve_optional_account and family prerequisites | read_options_export |
| NetIncomeCcidSegments | Preserve existing or intentional blank | Average-balances family omitted | No; requested net income requires its separate nonposting/balance-enabled role evidence or manual handoff | read_options_export |
| AutorevAfterOpenPrdFlag, CriteriaSetName | Preserve current value/blank; Y may coexist with blank criteria | No explicit custom reversal criteria | No | read_options_export |
| PostingCutoffFlag, PostingCutoffTimezoneCode, PostingCutoffDate | Preserve existing; proven new disabled baseline N, blank, blank | Cutoff not requested | No; enabled customization remains a manual handoff, never guess timezone | read_options_export |
| SuspenseAllowedFlag, AllowIntercompanyPostFlag, TrackRoundingImbalanceFlag, EnableAverageBalancesFlag, EnableBudgetaryControlFlag, RequireBudgetJournalsFlag, EnableJeApprovalFlag, EnableAutomaticTaxFlag | Preserve existing; N only for a proven matching new-role disabled baseline | Family omitted | No | read_options_export |
| ConsolidationLedgerFlag, TranslateEodFlag, TranslateQatdFlag, TranslateYatdFlag, SlaBalByLedgerCurrFlag, EnableReconciliationFlag, SlaLedgerCashBasisFlag, UssglOptionCode | Preserve existing; N only for a proven matching new-role disabled baseline | Family omitted | No | read_options_export |
| ValidateJournalRefDate, JrnlsGroupByDateFlag, PriorPrdNotificationFlag, PopUpStatAccountFlag, NetClosingBalFlag, IncomeStmtAdbStatusCode | Preserve existing; N only for a proven matching new-role disabled baseline | Family omitted | No | read_options_export |
| TaxDefaultLeTrans | Preserve existing or legitimate blank | Automatic tax not requested or verified evidence permits blank | No; never synthesize legal-entity IDs | read_options_export |
| RevalFromPriLgrCurr, optional rates, thresholds, strict-close, calendar, criteria, tax/SLA helpers | Preserve existing or intentional blank | Feature not requested | No; an explicit change needs its supported contract or manual handoff | read_options_export |
| AttributeCategory and Attribute1 through Attribute15 | Preserve existing or intentional blank | DFF not explicitly requested with deployed-context evidence | No | read_options_export |
| BalSegValueOptionCode, RelationshipEnabledFlag, Name1 and implicit-DAS references | Preserve exported values | Both roles | No; do not manufacture prerequisites or copy values from another ledger to work around an import failure | read_options_export |
| IDs, short name, audit, process, status, lifecycle and undocumented fields | Preserve exactly | Always | No | read_options_export |

## Retained-Earnings CSV Serialization

| Step | Required Behavior |
|---|---|
| Source | Use RetainedEarningsAccount or the user's explicit mapped segment values unchanged. Account existence and business flags are not prerequisites |
| Parse | Use the target COA's known delimiter and display-to-physical mapping. Preserve leading zeros, punctuation and segment text. If parsing is ambiguous, obtain explicit segment positions; do not guess or query account eligibility |
| Construct | For the validated 133-column options contract, allocate 30 physical slots. Put each supplied segment in its authoritative SEGMENT position and leave unused slots empty; join all 30 slots with actual LF and append one terminal LF |
| Emit | Use a standards-compliant CSV writer with the original header, delimiter, encoding and outer row terminator. Store the vector as one quoted field. Embedded LF is independent of an outer CRLF row terminator |
| Prohibited substitutions | Never write the CCID, whole concatenated display, literal backslash-n, CRLF inside the vector, guessed zero-filled segments or a value copied from another ledger |
| Alias parity | Assign the identical vector to the exact target row in both GL_PRIMARY_LEDGER.csv and GL_SECONDARY_LEDGER.csv, irrespective of target category |
| Round-trip | Reparse the candidate, recover 30 slots plus terminal LF, and compare each populated slot to the supplied segment text. Verify that no extra CSV row was created by embedded newlines |
| Unknown shape | Stop on an unsupported member/header/vector contract; do not change the business account to make an unknown format pass |
| Verification | Compare the post-import target vector semantically to the supplied segments in both aliases. A successful local round-trip proves only encoding, not Fusion acceptance |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SLO.DEFAULTS | step | 40 | apply_default | applied->SLO.DESIGN;blocked->SLO.ERROR | SLO.DEPENDENCIES | stop | Serialize supplied values, apply only triggered role defaults and preserve all other fields |
