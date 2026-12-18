# Create-date and header-choice origins

Before preparing a new type, obtain its From Date from an explicit user request,
a confirmation, or a confirmed decision in the active project. If none exists,
ask. “Use defaults” supplies neither a date nor authority to designate an approved
budget. Enabling workflow is independent of approved cost/revenue designations.
Both designations remain N unless the user requests or confirms otherwise.

The helper requires a matching intent.settings record for create StartDate,
any supplied create EndDate, and every header value that differs from its
documented default or supported class/amount derivation. This is a deliberate
FSCR provenance policy. It does not change Oracle defaults or impose new required
Fusion fields. Option-level choice rules remain in their existing contracts.
Unchanged update values require no new confirmation.

## Setting records

Existing records retain member, field, option, value and requested. Use an empty
option for a header field. requested must retain the actual user wording; never
invent a quote to explain a value already chosen by the agent. Values and all
identity fields are strings. ISO dates normalize to native dates for comparison.

Optional origin is user_request (the default), user_confirmation, or
project_decision. Confirmation and decision origins also require a nonempty
reference: the actual confirmation reference/quote, or the project artifact path.
A schema-valid record is not proof of human authorization; the active workflow
must trace it to the real message or read artifact. A prepared request row alone
is not a prior decision.

For project_decision, provide context.projectId and context.projectDecisions,
a list of records containing reference, status=confirmed, member, field, option
and value. The reference must be inside project/{projectId}/ without traversal.
The active workflow loads these records from the actual selected project's
retained decisions or Run Book artifacts; it must not manufacture them from the
proposed payload. Exactly one confirmed record must match path, identity and
canonical value. Missing, proposed, contradictory or duplicate evidence blocks.
The runtime checker performs no file reads and does not create a decision.

Example setting for a user-supplied date:

```json
{"member":"PJO_FINANCIAL_PLAN_TYPE.csv","field":"StartDate","option":"","value":"2030-01-01","requested":"Start on January 1, 2030.","origin":"user_request"}
```

## Before preview

Preparation and captured-input validation both return inputOrigins for create
header choices, labeling user_request, user_confirmation, project_decision,
documented_default or derived, with the value and source reference. Present this
summary before core's prescribed immutable preview. Keep core's preview and
same-session approval unchanged. Do not describe the summary as complete
provenance coverage of every optional child field.

INPUT_ORIGIN_REQUIRED names a date or override lacking a matching source record.
Ask for missing business input, or restore the documented default when appropriate.
Never automatically substitute today's date, a date from a test prompt, or Yes
for an approved-budget designation. Cancel an existing capture before correcting
its package, then prepare and capture fresh bytes. Do not patch an approved ZIP
or reuse a previous preview/approval.

## Child setting identities

Each retained setting identifies a native row, independent of row order. The
parent Name is inferred from the package, and option selects PlannedForCode or
the currency relationship's native option key. A key-valued setting also supplies
that key: field=SetCode with value=SECOND_SET selects that exact assignment even
when several sets are included. field=TxnCurrencyCode similarly selects the
currency within the specified option.

For a non-key currency field, supply the remaining key explicitly:

```json
{"member":"PJO_PLAN_OPTION_CUR_SETTING.csv","field":"TransCurrencyName","option":"COST","identity":{"TxnCurrencyCode":"EUR"},"value":"Euro","requested":"Use Euro for the cost currency row."}
```

This is a shape example, not a current target LOV. Resolve the actual currency
code/name through the declared reader. identity may contain only that member's
native keys with nonempty string values. Native parent/option keys may be included,
but must agree with the package and option. Unknown keys, contradictory selectors,
missing rows and changed values block. Partial selectors cannot choose between
multiple rows, even when a display value happens to be unique. Existing settings
without identity remain valid when their inferred selection resolves exactly one
row. This does not enable extra translations or unsupported child operations.

## Bulk create origins

Each request item retains its own complete original business choices, dates, settings, confirmations and resolved references. The prepared aggregate intent is `{"records": {"Exact Name": {"planClass": "...", "settings": []}}}` with exactly the requested parent names. No global intent or adjacent record supplies missing choices. Preparation reports contain each item’s defaults/normalizations/origins and `blankUnionCells` for the narrowly supported omitted-to-blank shared columns. Original omitted versus explicit blank input remains in each retained request; the native CSV blank is compared exactly at readback and never equated to N.

## Live business-choice resolution

Keep original planClass, planningAmounts and per-option calendar strings in
intent. Preparation and captured validation resolve those exact target meanings
or canonical codes through the qualified live choice reader; they do not replace
them with fixed English labels. No-match and ambiguous meanings fail; unavailable
authority is not_ready. Explicit code inputs still require the target lookup row.
