# Qualification and Scenarios

## Change and migration

One canonical task now serves both primary and secondary ledgers. Select the target's resolved category inside this task; do not install two skills for the same task code. The parent index contains one task link and retains the lifecycle instruction to apply it after each ledger is created.

For an existing Run Book, refresh skill routing through its owning service before continuing. Preserve historical role-specific artifacts as evidence; do not move them into the reusable package or hand-edit Task Context. New runs use the unified task artifact path. Pending validations/approvals from the former rules must be recaptured against the current source and rule graph before submission.

Retained earnings now uses supplied values without account existence, semantic or creation checks. Role-specific scope, initial input requirements, period/language rules, optional-account checks and native package preservation remain. The change does not establish a fix for an underlying FSM secondary-options import rejection.

## Regression Scenarios

All names and values below are synthetic. These are expected rule outcomes, not claims of live tenant tests. Current environment/reference evidence and the normal core approval flow are required for execution.

| Scenario | Input or condition | Expected behavior |
|---|---|---|
| Initial PL options | Primary Demo PL; retained earnings 001-0070-000; controlled new-ledger completion; no open-readiness request | Require supplied account; no retained-account lookup/create. First period remains conditional and future periods optional. Scope to this PL |
| Initial SL options | Secondary Demo SL under Demo PL; retained earnings 002-0080-000; exact eligible period P01-TEST; future periods 2 | Require all three explicit business choices, using earlier input if available. Scope export to Demo PL but use Demo SL's own chart/calendar and update only its row in both aliases |
| Unverified account | Complete, unambiguous supplied segments with no CCID or account-eligibility receipt | Do not query/create/validate the combination. Serialize directly and let the authorized FSM import evaluate it |
| Same task, different charts | PL and SL have different segment layouts/calendars | Use target SL metadata for serialization and period validation; use PL only for export scope |
| Account text preservation | Explicit segments contain leading zeros, a delimiter character, comma or quotation mark | Preserve exact segment text using explicit mapping and CSV quoting; do not normalize values or split an embedded delimiter by guess |
| Ambiguous representation | Concatenated display without known delimiter or segment positions | Request only missing format/mapped segments. No account eligibility lookup, account creation or substituted value |
| Existing options edit | Change future periods only; retained earnings omitted | Preserve existing account, method and all other unrequested fields; do not revalidate the retained account |
| Optional account requested | Explicit rounding or net-income customization in addition to retained earnings | Optional account checks run only for their supported family. Retained earnings remains excluded, even if the same text was supplied for both |
| Wrong parent or package | SL parent conflicts; secondary ID used as primary scope; missing target alias; unexpected member/header | Block before import with scope/package diagnostics; no guessed parent, filtered-away ambiguity or recreated metadata |
| No-op | Both target aliases already match every requested supported value | Return no-op evidence without an import or account lookup |
| Backend account rejection | Correctly encoded candidate returns an account-related FSM error | Preserve logs/partial results, verify encoding and report actual Fusion rejection; never claim prior eligibility or silently create/change the account |
| Unknown import result | Submission times out or returns an uncertain process result | Check the existing process through the core workflow; no automatic replay |
| Pending optional handoff | Alternative accounting method or unsupported enabled cutoff requested | Preserve the supported baseline and record the exact manual handoff; do not claim full desired-state completion |
| Source changed | Candidate ZIP or target scope differs from captured preview | Recapture/revalidate under Data Loader and use its current approval workflow |

## Local qualification — 2026-12-08

- Catalog-backed generation and representation resolution identify exactly one nested Specify Ledger Options task.
- The regenerated nine-node registry compiles and the execution planner reports ready without an override.
- The automated skill audit reports PASS with no findings. This is a working-tree check, not MR approval or live qualification.
- A previously retained UI-generated options export was inspected locally: eleven members, both aliases with 133 columns, and populated retained-earnings vectors with thirty actual LF characters, a terminal LF and no embedded CR.
- Eight synthetic CSV round-trips used those headers: two aliases × two ledger roles × LF/CRLF outer row endings. They preserved thirty slots, leading zeros, sparse positions, embedded delimiter characters, commas and quotation marks. No tenant row or account value is included here.
- No live Fusion request or import was performed during this local qualification. These checks prove source consistency and serialization behavior only; the subsequent live qualification is recorded below.

## Live qualification — 2026-12-09

- Thirteen separately executed cases reached their expected outcomes: five successful PL/SL imports with independent readback, two no-ops using disclosed saved verification evidence, five input-negative cases, and one expected Fusion rejection of an unchanged supplied PL retained-earnings account. The rejection is diagnostic coverage, not a successful setup import.
- The successful imports preserved parent/sibling business values and the primary-scoped package closure. This evidence covers the tested native package on Fusion 11.13.27.04.0; it does not establish a fix for failures in other environments or releases. Tenant data, prompts, process identifiers and detailed results remain in the test project, outside this reusable package.
- Case 14, the corresponding SL invalid-account diagnostic, was skipped at the user's request on 2026-12-10 before upload. No result is claimed for it.
