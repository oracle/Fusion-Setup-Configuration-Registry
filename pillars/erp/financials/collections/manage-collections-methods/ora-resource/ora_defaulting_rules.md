# Collections Methods defaulting boundaries

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Methods business fields | None | No source-backed business default declared by import VO, EO or create hook | No |  |

## Preservation and default boundaries

| Situation | What Happens |
|---|---|
| Omitted update value | Preserve exact baseline value; omission is not a blank or business default. |
| Unused typed slots | Blank unused slots on new owned rows; exactly one typed value remains required. This is representation, not a business default. |
| Audit fields | Service-owned WHO/history fields are not business inputs. Keep baseline evidence for verification; use the approved Data Loader/package processor audit policy, not fabricated identities or dates. |
| UI conditional rows | UI save emits method when nonnull; strategy and grace only for STRATEGIES and nonnull; collector when nonnull. Do not treat these branches as default values or proof import applies UI logic. |
| Fresh create | Collect material method/set choices. Optional defaults remain explicit; never copy an unrelated set or prior fixture. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_DEFAULTS | step | 4 | apply_default | success->CMETH_DESIGN;failure->CMETH_ISSUES | CMETH_DEPENDENCIES | stop | Preserve omissions and apply no invented business defaults |
