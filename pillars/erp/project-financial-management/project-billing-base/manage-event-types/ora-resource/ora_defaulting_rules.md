# Event Type Defaulting Rules

Source: supplied functional review section 4, reconciled entity/view metadata
and UI row setters. Defaults are channel-specific. A UI setter is not a native
import normalization contract. Never default over an existing stored value.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.DEFAULTS | step | 31 | apply_default | resolved->EVT.DEPENDENCIES;issues->EVT.ERROR | EVT.REF.LANGUAGES | stop | Evaluate only channel-qualified defaults after references |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Event Type ID | Application generated; never fabricate | New parent through a qualified execution route | No | |
| StartDateActive | UI application-session local date normalized to midnight; no native default is selected, and the native proposal requires an explicit date | New UI row without a supplied From Date; native proposals require explicit date | No | |
| RevenueFlag / InvoiceFlag | No automatic default in the native proposal: require both explicit business choices. Entity metadata is Y/N and UI view metadata is N/Y; these are distinct layer definitions, and neither proves native omission behavior | Native creation only; do not infer effective UI creation behavior from the conflicting metadata definitions | No | |
| AllowAdjustmentFlag / MigrationFlag / AllowItemFlag | When no business choice is supplied, materialize entity defaults Y/N/N into the complete native row; explicit supplied choices take precedence and must pass design rules. This explicit vector passed ordinary-create native readback; native omitted-field behavior remains unqualified | New ordinary parent; do not overwrite existing values or infer omitted-column behavior | No | |
| Prepayment mode | When neither choice is supplied or selected for a new ordinary type, materialize PrepaymentRequest=N and PrepaymentApplication=N. For a new parent with an explicitly selected prepayment option, preserve that Y and materialize an unspecified opposite choice as N; never overwrite an explicit conflicting choice | New parent only. Explicit Y/N and N/Y create serialization passed independent native readback; do not infer native omitted-column defaults or existing-type update behavior | No | |
| AllowAdjustmentFlag / MigrationFlag / AllowItemFlag for prepayment creation | Materialize N/N/N only where the caller supplies no business choice. Preserve explicit values and let design enforcement reject incompatible choices. This is FSCR filling the verified explicit vector, not a claim about native omitted-column defaults | New parent with exactly one prepayment option selected; fill only unset fields before evaluating the qualified create shape; never default existing values | No | |
| AllowAdjustmentFlag | UI sets N when Migration becomes Y; switching Migration back to N does not restore Y | Explicit UI Migration transition only | Yes, only for this documented UI callback; native conflicting inputs must be rejected | |
| Opposite prepayment choice and AllowAdjustmentFlag | UI clears the opposite choice and sets adjustments N; it does not automatically clear AllowItemFlag | Explicit UI selection of one prepayment choice | Yes, only for this documented UI callback; native proposals serialize explicit qualified create values and never rely on the callback | |
| Prepayment choices | UI clears both when Revenue is set Y or Invoice is set N | Explicit UI processing-flag transition | Yes, only this callback; do not silently rewrite native requested values | |
| Existing checkbox-only maintenance | Apply only the explicit qualified requested flag delta to a complete fresh baseline. Preserve all other existing checkbox and non-checkbox values; materialize no create defaults over stored values | Existing-parent checkbox changes only, subject to design and every applicable usage decision, including only explicitly qualified native_enforced restrictions | No | |
| Description, To Date and tax children | No invented task-specific default; preserve existing values and distinguish absence from clearing | Optional input absent or existing record maintained | No | |
