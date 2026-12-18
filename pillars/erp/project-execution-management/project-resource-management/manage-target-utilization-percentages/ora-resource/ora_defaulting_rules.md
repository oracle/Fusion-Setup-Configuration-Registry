# Target Utilization Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.DEFAULTS | step | 40 | apply_default | resolved->TUP.DESIGN;issues->TUP.RETURN_ISSUES | TUP.DEPENDENCIES | stop | Preserve explicit values and already supplied existing-state context |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Explicit percentage | Preserve the supplied numeric percentage, including zero | Any native job row | No | |
| Requested inheritance | Use the current enterprise percentage only when actually supplied in the current request/context and the user requests that inheritance | New row prepared with an available explicit inherited value | No | |
| Unrequested supplied values | Preserve the values already present in the provided native source or existing-state carrier | Update preparation | No | |

The import preparation uses the supplied source/context without inventing a
percentage. If no required percentage or requested inherited value is supplied,
collect that business value. Never silently substitute 100.

The UI's first enterprise initialization is 100 and its Add Row action copies
the current enterprise percentage. These UI behaviors are not unconditional
native CSV defaults. JobName and the two HCM reference dates come from supplied
native input or the supported job lookup, not invented defaults.

For resources, a matching primary-HCM-job override takes precedence over the
enterprise target; otherwise the enterprise target applies. These derived rules
do not introduce an individual-resource or pool target CSV field.
