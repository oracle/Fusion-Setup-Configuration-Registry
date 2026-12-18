# Manage Additional Intercompany Balancing and Clearing Options: acceptance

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
| Edit receivable or payable account, balancing method, clearing option, clearing BSV or effective date on an existing rule | Reject at input validation before lookup or handoff |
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

Synthetic same-ledger many-to-many case: BSV 01 debit 60, BSV 02 debit 40,
BSV 03 credit 70 and BSV 04 credit 30. The journal totals balance (100 each),
but each BSV is imbalanced. Isolate the scope with no higher-priority rules.
For a create using omitted ClearingOption, first verify native re-export shows
4E. Expect the many-to-many error behavior described in the PDF, rather than
invented clearing lines; native defaults are the chosen initial acceptance.

Separately validate the explicitly selected 3M plus 1C path with a configured
clearing BSV and valid receivable/payable accounts in an approved test. Omitting
the clearing BSV must fail; providing one with 4E must fail. A selected 2E path
must test journal-supplied BSV, configured-rule fallback and neither available
(error), as applicable to the target. These optional behavior variants are not
authorization to change the defaulted creation scenario. Confirm summary/detail
results independently, and do not interpret blank ManyToManyOption as a code.
