# Defaulting Rules

Source: design sections 2 and 4. UI defaulting must not be represented as proven FSM importer behavior.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Category Name | No default | Create | No | |
| UI From Date | Current application-local date normalized to start of day | New task UI row omits From Date | No; valid explicit date wins | |
| FSM From Date | Resolve an omitted create From Date to the captured current business date and explicitly write StartDateActive as YYYY/MM/DD; no reliance on importer defaulting | New category with omitted From Date and established business-date context; see From Date Resolution | No; valid explicit date wins | |
| Existing From Date | Preserve stored value unless explicitly changed | Update | No | find_expenditure_category |
| Existing Description | Copy the exact stored Description into the submitted row, including a known empty value; never substitute blank when the baseline field is missing or unknown. This is client-side preservation, not a Fusion omission default | User omits Description on update; require a unique complete target-matching baseline, otherwise stop | No; explicit text or clear intent wins | find_expenditure_category |
| New Description | No product default established; an omitted description on create may remain an unused blank template cell. Do not borrow a value from another category | Create without Description | No | |
| Existing To Date and DFFs | Preserve resolved existing values unless explicitly changed; do not infer server omission or clearing behavior from the description test | Omitted update input; unresolved serialization remains gated | No | find_expenditure_category |
| Customer DFF configuration | No reusable customer defaults. Resolve segment names/prompts, exact mappings, context and constraints from the current bound Foundation metadata and declared value-set evidence; never infer from sample data or value-set names | DFF requested | No | resolve_expenditure_category_dff |
| Customer DFF values | No fabricated sample value or inferred context; retain explicit supplied values subject to runtime validation | DFF requested | No | |
| DFF configured defaults | Exported DefaultType/DefaultValue is metadata, not proof of category-import defaulting. Do not evaluate SQL/expressions or synthesize required values locally. Require an independently resolved default or user value when applicable required data is missing | Applicable required DFF value omitted | No | resolve_expenditure_category_dff |

## From Date Resolution

Use `scripts/resolve_from_date.py` during assisted preparation. This local helper
only resolves dates; it does not implement the other task rules, discover Fusion
configuration, prepare a ZIP or authorize an import.

1. Initial input validation allows an omitted create From Date to reach
   `EXPCAT.APPLY_DEFAULTS`. Invalid supplied dates, blank strings, null values
   and explicit clear intent are not omission and remain rejected. Normalize
   unambiguous business dates before passing ISO or native dates to the helper.
2. For omission on create, use the selected workflow's confirmed application or
   business IANA timezone. An explicitly agreed project/user business timezone
   is acceptable; record that choice and do not claim application-timezone parity
   unless established. Do not silently use the execution host's timezone or UTC.
   Missing or invalid timezone context blocks only requests needing this default.
3. Capture one timezone-aware instant when preparing the batch. Pass that same
   instant as `captured_at` to `resolve_from_date` for every row. The helper
   converts it to the selected timezone and returns the calendar date, serialized
   as `YYYY/MM/DD`, with provenance. It uses the current UTC clock only to capture
   an instant, never as an implicit business timezone.
4. Supplied From Date wins. On updates, omitted From Date preserves the complete
   resolved baseline date, never today's date. Missing baseline is unknown, not
   permission to default. Apply the operation policy in ora_design_enforcement.md.
5. At `EXPCAT.ENFORCE_DESIGN`, validate any effective To Date against the resolved
   From Date, then require populated StartDateActive in every native row. Keep the
   full native header and all existing identity, approval and readback checks.
6. Show whether the date was supplied, defaulted or preserved, the resolved value,
   and (for defaulting) the timezone and captured instant in the review evidence.
   Freeze it in the prepared package. Crossing midnight after preparation does
   not silently rebuild or change the package; an intentional re-preparation
   captures a new instant and requires a new normal preview/approval.

Single-row CLI example, with the timezone taken from the selected workflow:

```bash
python3 scripts/resolve_from_date.py --operation create --timezone "$business_timezone"
```

For a batch, import the helper and pass one shared aware `captured_at` instant;
do not invoke separate live clock captures per row. Explicit dates can be
normalized without timezone context. UI observation motivates this client-side
default; it does not prove an omitted native CSV date would be defaulted by FSM.

## To Date Resolution

Use `resolve_to_date` in `scripts/resolve_from_date.py` for assisted preparation.
For an update without an explicit To Date, provide the verified baseline as
`baseline` (or `--baseline-to-date` on the CLI), including a known blank; a
missing baseline blocks preservation. A clear returns `desired_state` with an
empty logical `EndDateActive` and `execution_ready: false`, without emitting a
native `EndDateActive` value. Its native serialization remains unestablished;
apply the field-specific execution hold in ora_design_enforcement.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.APPLY_DEFAULTS | step | 3 | apply_default | evaluated->EXPCAT.CHECK_READINESS;failure->EXPCAT.RETURN_ISSUES | EXPCAT.RESOLVE_REFERENCES | stop | Resolve omitted create From Date from captured business-date context; preserve explicit inputs and resolved update baselines; require a valid final start date without undefined acquisition |
