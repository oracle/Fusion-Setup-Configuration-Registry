# Requirements workbook to native FSM package

Use this path when the user supplies this skill's completed requirements XLSX or
a two-column CSV and requests implementation or local preparation. For inspection
only, keep the existing review workflow. This is an offline preparation operation:
it does not authenticate, create exports, import, submit or grant approval.
The helper requires Python 3.10 or newer.

1. Retain the original requirements and a verified completed current-settings
   export for `HRT_MANAGE_TALENT_NOTIFICATIONS` from the selected environment.
   A header-only template cannot resolve notification identities. Follow the
   existing export workflow if a current-settings source is needed.
2. Run the owning helper with the source export's verified SHA-256 and environment
   origin. Use new output paths.

   ```bash
   python3 scripts/notification_intake.py build \
     --input requirements.xlsx \
     --export current-notifications.zip \
     --export-sha256 VERIFIED_SHA256 \
     --environment https://selected-pod.example \
     --output notifications-fsm.zip \
     --report notification-mapping.json
   ```

3. Inspect the mapping report and business change list. Unique exact `NotifId`,
   `NotifName` or `NotifLabel` values resolve only to eligible `HRT` rows. Enabled
   values must be explicit. Consistent repeated requirements retain all source
   row references but produce one change; conflicting requirements block.
4. Resolve every ambiguous or business-intent row through the full inventory and
   the skill's conversational selection. The helper returns exit 2 and a mapping
   report, without a ZIP, while any row is unresolved. Do not discard rows or
   invent a semantic match. Continue the existing reviewed-selection workflow once
   the user has resolved the mapping.
   An exact identity found only under another product returns `validation_failed`
   with `out_of_scope_notification`, not a candidate-selection question. Invalid
   product evidence also blocks the entire set; neither case produces a ZIP.
5. Continue the owning task rules and Core validation with the prepared native
   ZIP, using `source_mode=generated_configuration`. Keep the workbook and mapping
   report as provenance. This is not a user-supplied native package. Data Loader's
   exact immutable preview and authenticated human approval still govern imports.

The XLSX reader preserves the Instructions sheet and guidance above the intake
header. CSV headers are `Notification Identifier, Label, or Business Intent` and
`Notification Enabled`; use CSV quoting for the first header. The shorter
`Notification Identifier or Label`, `Business Intent` and `Desired Workforce
Outcome` first-column aliases are accepted. Extra populated columns/sheets,
formulas and unsupported workbook content are rejected rather than discarded.

The existing `notification_review.py` owns the package format: original metadata
and changed notification rows are retained; only `NotifEnabled` is changed.
Unrelated CSV members remain header-only to avoid replaying unrelated data. When
all selected states already match, the result is `exact_match_no_change` with a
report and no empty ZIP. `--dry-run` reports the same findings without publishing
files. Exit 1 indicates invalid inputs or an artifact-write failure.

In FSCR Plus, invoke this script through the private helper's `skill` command.
The host supplies the selected pod origin; omit `--environment` from caller args.
Requirements belong to this stage's inputs or shared runbook inputs; the current
export belongs to this run's exports. The adapter publishes the optional dataset
and mapping report to the selected stage's folders and preserves source hashes.
Test and Process use this same conversion; Test never submits the package.
