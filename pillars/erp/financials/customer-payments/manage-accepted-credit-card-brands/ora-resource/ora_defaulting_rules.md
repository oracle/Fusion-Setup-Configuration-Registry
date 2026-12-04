# Defaulting rules


| Field | Rule |
| --- | --- |
| DigitCheckFlag | Default to Y only when omitted on create. Show the default in the design preview. Preserve an explicitly supplied valid value. |
| Code | Derive from immutable CardIssuerCode for each emitted brand row. Do not treat this as an independent business input. |
| Accepted | Require an explicit value on create. Do not infer a default from the UI. |

Omitted update inputs preserve the fresh baseline. Included blank CSV cells clear values. Exported Code may be blank; do not treat that as a request to clear the brand identity. Issuer ranges are preserved reference data.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCB_DEFAULT | step | 30 | apply_default | success->CCB_DESIGN | CCB_DEPENDENCY | stop | true |
