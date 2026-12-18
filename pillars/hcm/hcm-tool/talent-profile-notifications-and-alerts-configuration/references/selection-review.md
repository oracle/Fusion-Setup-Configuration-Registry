# Offline notification review

Use `scripts/notification_review.py` with Python 3.10 or newer. It performs
local transformations only: no authentication, network calls, upload, import,
or Task Hook approval. Core/shared services remain authoritative for live
operations and export validation. Outputs stay inside the active project's
versioned run artifacts; use a new directory for a changed review.

## Inputs and provenance

After shared export validation, prepare an internal context JSON object:

```json
{
  "environment": "https://example.test",
  "export_sha256": "<validated archive SHA-256>",
  "request_mode": "implementation",
  "scope_intent": "The user's actual scope statement",
  "requested_enabled": "No"
}
```

Read the environment from active core authentication, never from the review CSV.
`export_sha256` comes from the validated receipt. In inspection mode use
`inspect_current_settings` and omit `requested_enabled`. Missing change-state
input remains blank and must be resolved before selecting changes.

The helper checks the ZIP, required semantic columns with unique headers in any order, preserving extra columns, task/completion
metadata, metadata environment against the configured host, and fingerprint.
It does not replace shared checks for export privilege, freshness, full member
contract, source provenance, or optional trusted release metadata.

By default every exact `ProductCode=HRT` row is included. For a narrowed scope
or clearer recipient/event descriptions, supply a scope JSON array accounting
for **every eligible row**, with this shape:

```json
[
  {
    "identifier_field": "NotifName",
    "identifier": "SYNTHETIC_PROFILE_EVENT",
    "include": true,
    "reason": "Exported description matches the user's specified recipients and event.",
    "recipient": "Employee",
    "event": "Use the actual exported event description, retaining its qualifiers."
  }
]
```

Use unique nonblank `NotifId` when supplied; otherwise unique `NotifName`.
Excluded rows need `include: false` and a user-scope/evidence reason. Never
exclude a row solely to shorten a response or rank a preferred interpretation.
Do not invent identifiers, recipients, or events. Without supplied descriptions,
the helper uses the export description and marks recipient context unspecified.

## Create the complete business review

Run from this skill directory; supply absolute project artifact paths:

```text
python3 scripts/notification_review.py create-review \
  --export <fresh-current-export.zip> --context <internal-context.json> \
  --scope <optional-complete-scope-decisions.json> --output-dir <new-review-directory>
```

Omit `--scope` for an unfiltered eligible inventory with unmodified descriptions.
`--dry-run` validates and renders without writing anything. All subcommands
refuse to overwrite existing artifacts.

The outputs are:

- `notification-review.md`: complete business table, without internal identifiers.
- `notification-selection.csv`: all relevant rows and the exact columns
  `Selection ID, Notification, Recipient, Event, Current Enabled, Selected, Requested Enabled`.
- `review-provenance.json`: internal environment/export/identity binding and
  reference values. Save its emitted SHA-256 in trusted run state.

Return the table and a direct CSV link in chat. Do not return raw helper data,
the provenance file, or its hash as the business review. Spreadsheet-formula-like
reference text is escaped in the review only; source bytes remain unchanged.

## Normalize a selection once

Keep the provenance and its saved digest unchanged. The first five CSV columns
must remain exactly as generated. Selected is Yes, No, or blank; omissions and
No/blank leave rows unselected. Requested Enabled accepts the same explicit
state aliases as normal intake. Duplicate rows, even identical duplicates,
require correction instead of being silently combined. Original intake
duplicates may still consolidate before creating a review when they agree.

Associate a returned CSV with the immutable review that issued it, using the
saved run/artifact reference; never assume the latest file with the same name
is its source. If multiple outstanding reviews make the association unclear,
clarify which environment/review the user edited before validation. Never
rebind an earlier selection to a refreshed export solely because its row
numbers or visible descriptions happen to match.

For chat, convert explicit choices to this internal form:

```json
{"choices": ["1", "3"], "requested_enabled": "No"}
```

Unique exact displayed names also work. Explicit `all listed notifications`
uses that string as `choices`. Resolve event-group wording contextually to the
listed row IDs; preserve the user's message and reasoning in run evidence. Do
not use the helper as a natural-language classifier.

For explicit mixed states or deselection in chat, use per-row choices instead:

```json
{"rows": [
  {"selection_id": "1", "selected": true, "requested_enabled": "Yes"},
  {"selection_id": "3", "selected": true, "requested_enabled": "No"},
  {"selection_id": "4", "selected": false}
]}
```

This represents the complete agreed selection, not an implicit merge with older
choices. Resolve an explicit revision against the saved choices before calling
the helper; preserve unaffected confirmed rows and any explicit deselections.

For a literal Yes/No response, use `{"reply": "yes"}` and `--pending-question`
pointing to the **previously recorded question actually shown**:

```json
{
  "kind": "single_proposal",
  "review_sha256": "<saved review-provenance.json SHA-256>",
  "choices": ["1", "3"],
  "requested_enabled": "No"
}
```

A multiple-choice/open selection question is not `single_proposal`. Never
synthesize a proposal after receiving Yes to make that reply pass validation.
The saved digest binds that proposal to the displayed review; an earlier
review's Yes/No question cannot select newly numbered rows. This confirms only
selection, never import approval. Do not combine a reply with different choices
or states in the same normalized answer; clarify conflicting instructions.

```text
python3 scripts/notification_review.py read-selection \
  --export <same-export.zip> --context <internal-context.json> \
  --review <review-provenance.json> --review-sha256 <saved-digest> \
  --csv <returned-selection.csv> --output <new-normalized-selection.json>
```

Use `--chat <normalized-chat-answer.json>` instead of `--csv` for chat selection.
Supplying both reconciles them only when they select identical rows and states;
otherwise ask which should replace the other. A user-explicit replacement is
recorded and validated separately, not silently preferred by timestamp.

An inspection review cannot accept configuration choices or prepare a package.
After explicit change intent, create a new implementation review bound to the
still-valid export. Preserve the user's explicit row choices; do not require
another confirmation solely because the mode changed. Refresh exports and
selections only when evidence is stale or materially changed.

## Prepare the local changed-row package

Only after confirmed implementation selection:

```text
python3 scripts/notification_review.py prepare-package \
  --export <same-export.zip> --context <internal-context.json> \
  --review <review-provenance.json> --review-sha256 <saved-digest> \
  --selection <normalized-selection.json> --output <new-import.zip>
```

The helper rechecks selection identities/current state against the bound export,
copies raw changed rows in source order, and replaces only the serialized
enabled token. Metadata/non-CSV members remain byte-for-byte unchanged; every
required CSV remains present, with unused members header-only. The review CSV
never supplies technical import fields. No change or empty selection produces
no ZIP. An empty selection is not a successful configuration.

Record the resulting archive digest and manifest, then hand that exact ZIP and
task context to `core.data-loader`. Its validation, Task Hook, preview, approval,
and execution remain mandatory. The helper does not create or modify those
envelopes. A prepared local ZIP is not authorization to submit.

On continuation after accepted submission, do not invoke this preparation path
again: use the persisted load reference and the execution contract's readback
path. On evidence drift, stop and rebuild the review through the owning flow;
never overwrite artifacts or reuse stale selection/approval.
