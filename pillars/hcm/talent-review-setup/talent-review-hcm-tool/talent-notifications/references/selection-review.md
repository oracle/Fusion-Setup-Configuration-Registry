# Offline review, selection and readback

Use these helpers only after the routed shared export/validation steps have produced the authoritative archive. They make no external calls. Write inputs/outputs under safe, versioned paths in the selected project. The examples use placeholders, not environment or notification constants.

## Trusted context and inventory

`context.json` is internal run context:
```json
{"environment":"https://example.test","export_sha256":"<validated-export-sha256>","request_mode":"implementation","scope_intent":"<original user scope>","requested_enabled":"No"}
```
For inspection use request_mode inspect_current_settings and omit requested_enabled.

```text
python -B scripts/notification_state.py inspect --export <fresh.zip> --context <context.json> --notification "<exact target label>"
python -B scripts/notification_review.py create-review --export <fresh.zip> --context <context.json> --output-dir <new-review-dir> --dry-run
```
Then run create-review without dry-run to persist review-provenance.json, notification-selection.csv and notification-review.md. Record the emitted review SHA-256 in trusted run state. Relative scripts above are under this skill directory. Inspect supports --field NotifId or NotifName only for explicitly identified keys.

For narrow scope, pass --scope with a complete array of every eligible HRR identity:
```json
[{"identifier_field":"NotifId","identifier":"<export key>","include":true,"reason":"<user scope evidence>","recipient":"<known recipient or uncertainty>","event":"<export event description>"}]
```
Excluded rows need include false and a reason. Identity and current-state fields are authoritative export values; do not infer recipient data when not supplied by the export.

## User selection

CSV columns: Selection ID, Notification, Recipient, Event, Current Enabled, Selected, Requested Enabled. First five are readonly. Selected accepts Yes/No/blank. Changes require explicit Requested Enabled. Review-only spreadsheet escaping never changes export bytes.

Chat input may be:
```json
{"choices":["<displayed row number>"],"requested_enabled":"No"}
```
Exact displayed names or "all listed notifications" are also accepted. Use rows for explicit per-row mixed states. Ambiguous names need row numbers. A bare yes/no is accepted only against a previously persisted single_proposal question bound to the same review SHA-256, exact choices and desired state. Do not synthesize such a question retroactively.

```text
python -B scripts/notification_review.py read-selection --export <fresh.zip> --context <context.json> --review <review-provenance.json> --review-sha256 <trusted-digest> --chat <answer.json> --output <new-selection.json> --dry-run
python -B scripts/notification_review.py prepare-package --export <fresh.zip> --context <context.json> --review <review-provenance.json> --review-sha256 <trusted-digest> --selection <selection.json> --output <new-immutable.zip> --dry-run
```
After validation run without dry-run. Alternatively --csv supplies the edited review; both chat and CSV must agree. Never overwrite an existing artifact. No-op selections create no ZIP. Record selection and ZIP hashes in trusted state. These commands never approve or start an import.

## Post-import readback

Only after successful recorded import completion and independent approved shared export/validation:
```text
python -B scripts/notification_state.py verify-readback --export <new-readback.zip> --context <readback-context.json> --review <original-review.json> --review-sha256 <trusted-review-digest> --selection <original-selection.json> --selection-sha256 <trusted-selection-digest>
```
Readback context has the configured environment, fresh validated export_sha256 and request_mode continuation. Persist the returned JSON under the project's validation results. Original immutable keys and desired states remain bound to the original review; do not regenerate a new selection from the readback.
