# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Submit | Error |  | Confirmation omits the process, selected organization or target environment | Show a concise action confirmation and provide the exact payload for review. Include a brief business-impact note only when current evidence establishes a material consequence relevant to approval. Do not append generic hierarchy/version uncertainty. | No |
| Submit | Error |  | Report no-work/errors or missing cost bases are treated as a successful build | A nonempty loop or terminal success does not prove compiled values were built. Inspect the execution report and independent results; the no-multipliers message is NO_EFFECT. | No |
| Optional independent verification | Error |  | The supplied comparison assumes a rounding branch that does not match the target | Disclose the evidence and precision used; do not claim verified multiplier values from scheduler status alone. Missing verification evidence does not block submission. | No |
| Submit | Error |  | The confirmation promises atomic rollback or claims recosting without evidence | Do not make unsupported guarantees. Keep commit and recosting details in maintainer guidance; explain them when requested or relevant to observed results. Do not initiate recosting here. | No |
| Submit | Error |  | FSM migration is proposed as a substitute request or multiplier baseline | The non-CSV FSM object exports a marker, not multiplier rows. Its import compiles all schedules without this Organization selector. Never use it as a fallback request or an independent baseline. | No |
| Optional independent verification | Error |  | A UI calculation or unverified readback is proposed as proof of business results | Disclose independently supplied evidence and its coverage. No automated business readback or report installation is selected here. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_expenditure_organization | Submit | Exact active organization ID and name | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.DESIGN | step | 5 | design_enforcement | passed->BNM.GATE;failure->BNM.ISSUES | BNM.REFERENCES | stop | Enforce the task scope, side effects, preservation and independent-success rules |
