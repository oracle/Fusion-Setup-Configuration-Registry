# Manage Intercompany Balancing Rules: acceptance

## Synthetic preparation cases

| Case | Expected result |
|---|---|
| Correct task metadata, exact BO member, well-formed CSV | Package shape accepted; target readiness still requires actual evidence |
| Foreign task metadata or other balancing task's CSV | Block swapped task, even when filename outside ZIP looks correct |
| Duplicate header, truncated CSV row, malformed XML, unsafe path or header-only import | Exclude recoverable wrong-width rows individually; block unsafe package structures before handoff |
| Friendly COA/ledger/LE resolves uniquely and supplied identifiers agree | Derive missing portable identifiers from target; retain evidence |
| Missing/duplicate target name or conflicting name and identifier | Block; do not choose first or synthesize ID |
| Each supported explicit delimiter, zeros, empty pieces and noncontiguous physical slots | Direct split preserved; missing required segments rejected by COA validation |
| Delimiter occurs inside a value, no explicit delimiter, wrong count or unknown slot map | Request corrected representation; never guess |
| Create with native defaultable values omitted | Native defaults only after target template behavior is verified; verify actual re-export |
| Edit debit or credit account, a descriptive flexfield, or an effective date on an existing rule | Reject at input validation before lookup or handoff |
| Input contains both a create and an edit | Reject the edit and preview the valid create |
| End earlier than start, overlapping effective interval or duplicate input key | Block; same-day interval alone is permitted |
| Eight verified exact repeats and two new rows | Report eight skipped and preview only two. All repeats finish without handoff. Reject a differing business field on its source record and preview the remaining creates |
| Process completes with skipped row warning | Partial/failed outcome; inspect log and re-export before retry |

Local helper checks are run with:

```sh
python3.12 -m unittest discover -s pillars/erp/financials/intercompany/tests -v
```

Fixtures are generated synthetically in memory. These checks do not run Fusion
entity validators, prove reference resolution, or exercise a live import.

## Functional acceptance in an approved test environment

Keep import acceptance separate from journal balancing acceptance. Create a new rule and verify it by same-scope re-export. Verify an edit is blocked and an exact repeat completes without submission. Record selected target/release, exact requested scope,
process IDs/logs, observed defaults, row counts and field comparisons. Do not
run these merely because repository tests passed.

Synthetic two-LE case adapted from PDF pages 4–5: six segments, primary BSV in
segment 1, natural account in segment 3 and intercompany in segment 6.
LE Alpha owns BSV 01; LE Beta owns 02. Input is debit 100 to
`01-000-1000-0000-000-00` and credit 100 to `02-000-1000-0000-000-00`.
With payable template account 9000 and receivable template account 5000,
expect additional credit 100 to `01-000-9000-0000-000-02` and debit 100 to
`02-000-5000-0000-000-01`. Verify both BSVs and the journal balance to zero.
Use native optional defaults; do not override clearing behavior for this 1:1 case.
Also test incompatible ledger categories, invalid BSV/LE ownership and an
invalid debit or credit combination; expect native validation failure with no
unreported partial application. Specific BSV rules outrank LE, ledger and COA
rules; isolate the test scope so a more specific existing rule cannot mask it.

## Four-level create from a fresh checkout

Invoke this skill once with one COA, ledger, LE and specific PBSV rule. Use fresh
target reads, two delimited accounts per row and non-overlapping historical
days. Verify exact ownership for both PBSVs, FROM-chart slot order for each
account and dated eligibility for the combinations and values. Expect one
Data Loader preview with four new rows. Repeat with an expired combination, an
unresolved slot and a missing owner separately. Each must identify the affected
row and preview the remaining eligible rows. Record native import only if separately
approved and confirmed by same-scope read-back.
