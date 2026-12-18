# Specify Ledger Options Input Validation

One task covers PRIMARY and SECONDARY targets. Retained earnings is supplied input, not a reference to resolve or an account to create. These checks protect scope and serialization; Fusion owns account eligibility during import.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target ledger | LedgerName or LedgerId; PrimaryLedgerName or SecondaryLedgerName aliases | Block before export or edit | Capture one exact target. A supplied category must agree with the resolved ledger; both name and ID must identify the same row | Always | resolve_target_ledger |
| Secondary parent | SourcePrimaryLedgerId or SourcePrimaryLedgerName, or authoritative relationship receipt | Block before scoped export | Reuse the exact secondary creation/relationship evidence; a supplied primary must agree with it | Target is SECONDARY | resolve_secondary_primary_parent |
| Retained earnings | RetainedEarningsAccount business combination | Block initial options completion | Ask for the account text only; reuse a value explicitly supplied earlier. Do not request a CCID or account-validation/creation step | Initial options completion for either role |  |
| First period | FirstLedgerPeriodName or FirstOpenedPeriod | Block the triggered completion path | Reuse the user's exact selection; otherwise ask them to choose an eligible period | Initial SL options completion, PL operational/open readiness, or explicit period change | resolve_first_open_period |
| Future periods | FutureEnterablePeriodsLimit or NumberOfFutureEnterablePeriods | Block initial SL options completion only | Reuse explicit user intent or ask for an integer; PL omission remains optional | Initial SL options completion or explicit override |  |
| COA format evidence | Current delimiter, segment display order and physical-column mapping, or an unambiguous ordered segment input bound to the target chart | Stop only if the supplied account cannot be represented unambiguously | Reuse ledger-creation/COA structure evidence. Ask only for missing format or segment positions; do not inspect segment-value existence or request another account | An account display must be serialized | read_coa_format_evidence |
| Optional feature | Only the explicitly requested feature's business inputs | Block only the unsupported/underspecified request | Use the feature boundary in design enforcement; do not turn optional families into a baseline questionnaire | User opts in |  |

## User Intake Classification

| Business Input | Intake Class | Applies When | Contract |
|---|---|---|---|
| Target/parent scope | Required exact identity | Always; parent for SL | If PrimaryLedgerName and SecondaryLedgerName are both present, target the secondary and reconcile the primary as parent; reject contradictory explicit target/role |
| Retained earnings | Required supplied value for initial completion; optional on later edits | Both roles | No default, substitution or eligibility check. Preserve omitted values on completed-ledger edits; explicit clearing is unsupported |
| First period | Role/outcome-dependent business input | As specified above | A supplied choice counts as confirmation. Do not select the earliest service result or discard adjustment periods |
| Future periods | Required for initial SL completion, optional for PL | As specified above | Explicit prior input counts as confirmation; export/create defaults alone do not |
| Accounting method | Controlled baseline with optional desired-state input | Newly FSCR-created ledger | Keep Standard Accrual; another method display is a manual-handoff request, not permission to author technical code/type |
| Journal Description Language | Resolver-derived English default | Newly FSCR-created assigned-method options row has blank language | Do not ask for or hardcode a technical language code |
| Optional flags/accounts | Opt-in | Explicitly requested family only | Existing values remain unchanged when omitted; retained earnings never inherits optional-account lookup rules |
| IDs, audit and lifecycle values | Not user intake | Always | Preserve the export; do not synthesize identifiers, completion state or relationship changes |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Missing values | Treat null or whitespace-only required text as missing; retain original text in the task record | Required inputs |  |
| Exact identities | Reject conflicting aliases and leading/trailing whitespace in ledger, period or method identities; preserve case and punctuation | Identity inputs |  |
| Retained-earnings pass-through | Preserve exact supplied segment text, leading zeros, case and punctuation. Do not test CCID existence, value-set membership, AccountType, enablement, dates, posting, summary or balance flags; do not call accountCombinationsLOV or route FBDI creation for this field | RetainedEarningsAccount supplied, PRIMARY or SECONDARY |  |
| Account representation | Require only an unambiguous mapping of supplied segments to the target COA's physical slots. Do not guess separators, split a segment containing the separator, strip whitespace, pad values or replace them. Ask for explicit segments if the display cannot be parsed unambiguously | Serialization is needed | read_coa_format_evidence |
| Future-period range | Accept an integer 0 through 999; reject booleans, decimals and decorated numeric text | Future periods supplied |  |
| First-period membership | Require the exact user choice in the target ledger's period set and period type; keep adjustment periods eligible | Period required or supplied | resolve_first_open_period |
| Technical method input | Code/type/language codes are not direct intake; use the existing controlled method policy or named alternative-method handoff | Physical method values supplied |  |
| Posting cutoff | Enabled intent requires a supported nonblank timezone; never infer UTC. Direct enabled-cutoff customization remains a manual handoff | PostingCutoffFlag Y requested |  |
| Reversal criteria | AutorevAfterOpenPrdFlag Y alone does not require CriteriaSetName; request it only for explicit custom criteria | Reversal discussed |  |
| Unrequested fields | Preserve rather than default/reset existing values; reject unsupported or service-owned writes | Every candidate |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SLO.INPUT | decision | 10 | validate_input | valid->SLO.REFERENCES;blocked->SLO.ERROR | none | stop | Validate supplied intent and representation inputs for the resolved role; no retained-earnings eligibility check |
