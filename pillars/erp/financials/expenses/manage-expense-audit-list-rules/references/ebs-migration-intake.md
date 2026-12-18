# CSV migration intake

Use when the supplied CSV matches this task's audit-list signature. The customer
may simply ask to find the suitable skill and import the file. Identify it from
headers and `RULE_SET_TYPE=AUDIT_LIST`, not the filename or a source-choice
question. The customer already has the extract: do not supply SQL, ask them to
run a query, request database credentials or start a database connection.

## Identify and map

Run `scripts/ebs_intake.py --detect <file.csv>` locally. A match identifies
`EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES`; a non-match returns to the router without
Fusion calls. Missing/malformed audit-list columns require correction, not a
guessed skill. The Expenses parent retains other CSV routes, including profiles.

Map supported source columns using the contract below. The agent supplies any
internal decision file from answers explicitly given for the current CSV request;
it is optional when no decision is needed. Do not reuse choices from earlier
imports or conversations, even when the source bytes are identical. Do not ask
the customer to author JSON, choose EBS/Fusion, fill a second workbook or repeat
values unambiguously supplied in this request.

Follow [Resolve missing mappings](../SKILL.md#resolve-missing-mappings) for every
missing or ambiguous mapping required for the FSM import. Inspect all records first and ask for all known
required missing inputs together, using open-ended text questions rather than suggested
answer lists. Explain each question in terms of the customer's rule and values,
without internal column names, source IDs or JSON. For example, if both inputs
are missing for a rule named Travel Audit:

> To prepare Travel Audit, please provide:
> - What currency should apply to the monthly limit of 5,000? Enter the currency code.
> - How many days should an individual remain on the audit list when that monthly limit is exceeded?

Apply the same approach to required flags, thresholds and target mappings.
Additional source information without a supported FSM target stays in source
evidence and is omitted from the import without a customer question. Do not
assume a required value or select the first target match. Use the current answers to resolve the mapping, then
validate them against the supported contract and target environment. Keep import
blocked while any required answer remains unresolved.

## Prepare and import through the existing FSM workflow

1. Validate the CSV locally and retain every source record's disposition.
2. Resolve the selected project/environment and existing Run Book prerequisites.
   When monthly amount is enabled, read fresh Currency choices and run
   exact-code Currency preflight through `scripts/validate_currency.py` for each
   supplied monthly amount currency, following the task lookup rules.
   Keep the successful receipts; no failed lookup is a verified currency.
3. Obtain a fresh same-task current-setup export and the genuine FSM template
   through the existing shared/core workflow and its approval requirements.
4. Convert the CSV and produce a design for the normal task adapter:

```text
python scripts/ebs_intake.py --csv <supplied.csv> --references <fresh-catalog.json> --environment <target> --baseline <fresh-current.zip> --project-root <project> --output <project>/artifacts/<new-review.json> --design-output <project>/artifacts/<new-design.json> [--decisions <agent-prepared-decisions.json>] [--currency-receipts <exact-preflight-receipts.json>]
```

   `--dry-run` performs the local preparation without writing outputs. Receipt
   input and reference catalog are needed only when monthly amount is enabled.
   For other CSVs omit both, avoiding unused Currency lookups. Receipts contain `environment`,
   timezone-aware `captured_at` within one hour, and `items` using the existing
   successful prerequisite shape (`entity`, `field`, `resolver`, `value`,
   `status=verified`, `evidence`). The host creates it from actual successful
   exact-code checks; never synthesize a successful receipt from a catalog or
   failed request. The helper makes no external calls.

   The CSV review is regenerated from the original bytes and mapping decisions.
   Its SHA-256 binding prevents a changed source or edited model being reused.
   The design also binds the baseline SHA-256. A changed baseline requires
   regeneration before normalization. Failed or unresolved intake releases no
   design or partial import batch. If other rule families are present, return
   their records to the owning router for resolution before any partial load.

   With no explicit action, an absent exact target name becomes Create; one
   exact match becomes Edit; ambiguous names block. An explicit Create/Edit
   decision is honored and must agree with the baseline. Source flags are
   explicit Y/N in this CSV route, including supported flag updates; workbook
   blank-to-preserve semantics must not replace these source values.
5. Run the existing task normalizer, validators, package builder, determinism
   and preservation checks on that design. No raw EBS CSV is uploaded. Keep
   source identities/WHO values out of Fusion keys/audit fields. Preserve native
   metadata and keep the assignment CSV header-only.
6. Present the core Data Loader's final validation/load preview, obtain its
   required exact-artifact approval, submit through that same importer, monitor
   completion and verify the rule. Do not add another workbook confirmation or
   stop after generating a local design when the customer requested import.

## Optional workbook review

Only if the customer requests an editable review workbook, use the existing
environment helper with `--csv <source.csv>` (`--ebs-rules` remains an alias) and
optional `--ebs-decisions`. It populates the standard workbook from source
values and fresh environment Currency choices. The manual workbook retains
inferred criteria and blank Edit preservation; it cannot express an explicit
disable. Do not force such CSV edits through that narrower workbook interface.

Retain source extracts under project exports and reviews/designs/decisions under
project artifacts. Source data and evidence never authorize a live operation.

## Packaging scope

Only rule create/edit operations reach the existing FSM adapter. Keep native
metadata and headers, including a header-only assignment CSV. Do not import,
end-date or otherwise change existing BU assignments. Reconciliation still
checks baseline assignments for preservation.

## Source contract

Accept comma-delimited UTF-8 CSV, optionally with BOM, quoted commas, escaped
quotes, CRLF/LF and multiline cells. Headers use EBS column names, ignoring
header case and surrounding header whitespace. Reject duplicate/blank headers,
unequal row widths, binary/oversized files and duplicate source identities.
Only empty cells mean null. `NULL`, `N/A`, whitespace and leading zeros remain
literal values. CSV contents never execute. Preserve original record/physical
line numbers, all values and source SHA-256 in the report.

Required rule headers: `RULE_SET_ID`, `RULE_SET_NAME`, `RULE_SET_TYPE`,
`RECEIPT_DELAY_RULE_FLAG`, `MONTHLY_TOTAL_RULE_FLAG`,
`MONTHLY_VIOLATIONS_RULE_FLAG`, `MONTHLY_REPORTS_RULE_FLAG`. Include each enabled
criterion's threshold and `AUDIT_TERM_DURATION_DAYS`. Use the supplied named columns directly; this customer workflow does not
provide or execute extraction queries.
No extraction query is required or executed. This rules-only task does not map
rule-definition effective dates. Additional nonblank source settings without an
FSM target are retained as source-only evidence, not imported or prompted about.
Missing required values and nullable flags are not defaulted.

Select only rules whose explicit `RULE_SET_TYPE` is `AUDIT_LIST`. A full-table
CSV can include other families: report their exclusion
as outside this task, retaining their source records. A missing family is an
error. Do not infer the family from the name or migrate audit-list membership.

| EBS source | Supported FSM field / treatment |
|---|---|
| RULE_SET_NAME, DESCRIPTION | Name, Description; explicit rename decisions allowed |
| RECEIPT_DELAY_RULE_FLAG / RECEIPT_DELAY_DAYS | ReceiptDelayFlag / ReceiptDelayDays |
| MONTHLY_TOTAL_RULE_FLAG / MONTHLY_TOTAL_ALLOWED | MonthlyTotalFlag / MonthlyTotalLimit |
| MONTHLY_VIOLATIONS_RULE_FLAG / MONTHLY_VIOLATIONS_ALLOWED | MonthlyViolationsFlag / MonthlyViolationsLimit |
| MONTHLY_REPORTS_RULE_FLAG / MONTHLY_REPORTS_ALLOWED | MonthlyReportsFlag / MonthlyReportsLimit |
| AUDIT_TERM_DURATION_DAYS | Copy the shared duration to the list-days field of each enabled criterion, with lineage; never invent different criterion durations |
| CURRENCY_CODE | Preserve source context. Monthly amount requires an explicit currency decision tied to the unchanged amount and checked against the target environment |
| RULE_SET_ID | Source parent join only; never copy to a Fusion primary key |
| WHO, version, edition columns | Source provenance only; never import EBS audit ownership |
| Root START_DATE / END_DATE or other additional fields without an FSM target | Retain as source-only evidence; omit from import without prompting. Never relocate into assignment dates |

Flags must explicitly be Y/N. Blank or unknown flags are unresolved. Enabled
thresholds and durations use the existing positive-number contract. Values for
disabled thresholds remain in source evidence and are not written as active
settings. An EBS duration-only rule requires review because its shared manual
audit retention setting has no qualified field in this task's target model.

The fresh FSM baseline selects Create or Edit by exact target rule name when
no explicit action was supplied. A supplied action must agree with that baseline.
Editing does not rename an existing Fusion rule. EBS definition
start/end dates have no mapped rule field here; retain them in source evidence
without prompting. Do not turn them into BU assignments.

## Mapping decisions

Synthetic example; these values are not defaults:

```json
{
  "monthly_currencies": {"100": {"value": "USD", "decision_ref": "decisions/amount-unit.json"}}
}
```

Keys are exact source IDs, including leading zeros. `rule_names`, `rule_actions`
use the same `{value, decision_ref}` shape. Missing
monthly currency never comes from an unrelated audit-selection amount currency
or from a guessed operating-unit ledger currency. Changing a nonempty source
currency without converting its amount is unsupported.

Source-only extra fields need no exclusion decision. Intake records their values
as `source_only_not_imported`; this does not implement their behavior in Fusion.
Existing explicit `exclusions.rules.<source ID>.<exact source field>` entries
remain readable when supplied with nonempty `reason` and `decision_ref`, but do
not ask customers to create them. Required FSM mappings cannot be excluded to
pass validation. Unused/unknown decisions remain errors.

Show only the specific missing business choices when intake is blocked. After resolution, retain evidence in the project and continue the existing
FSM design, package and import flow without a mandatory workbook handoff. Do not add optional follow-up offers.

## Qualification

Source IDs: `SRC-EBS-AUDLIST-COMPARISON`, `SRC-EBS-AUDLIST-GUIDE`,
`SRC-EBS-AUDLIST-DB-20261123` in the source register. The comparison covers EBS
12.2.2 and Fusion 26D. The Oracle Financials documentation landing page still
resolved to 26D on 23 November 2026. Direct access to its paired table page was
unavailable; target FSM columns remain qualified by this task's existing source
contracts and native export. Development-time read-only IntelliJ checks verified
the EBS header columns, actual AUDIT_LIST discriminator and assignment join.
They do not prove every EBS customization or authorize runtime database access.
