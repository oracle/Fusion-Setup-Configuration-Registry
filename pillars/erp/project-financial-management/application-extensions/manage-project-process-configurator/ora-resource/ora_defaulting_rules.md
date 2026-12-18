# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ConfigurationType | EXPRESSION; system-controlled, not a business process | New definition with matching native template | No |  |
| Active | Default omitted Active to Yes on Create for all four business processes. Honor explicit Yes/No. On Update, preserve the saved value when omitted. Show the resolved value and default origin in preview, then materialize the native encoding | FSM create or update | No |  |
| BusinessProcess | Canonical meaning matching the validated code | CSV materialization | No | resolve_process_business_code |
| Create source language | Resolve the explicit installed language or the target's single base language when a native code is required. Apply only the task's qualified mapping to `EnteredLanguage` and any explicit source translation row | FSM create | No | resolve_create_languages |
| Description, installed-language text, formula, active state and sibling assignments | Preserve native_preservation_baseline and the resolved REST baseline when omitted; require Native Preservation Evidence before applicable Update | Update | No | verify_native_preservation_baseline |
| Formula alias | UI may remove ordinary spaces from source Name; explicitly validate a supplied/generated alias, including non-ASCII whitespace | New formula assignment | No |  |
| Grouping alias | System-managed artifact value, not customer input. Generate unique zero-based digits for new assignments in prepared selection order; preserve retained source-to-alias mappings on Update and use an unused digit for a new assignment. Do not promise identical serialized ordering across channels | Grouping preparation | No |  |
| Grouping UserConfiguration | Business omission is normal. Native create/update blank cells with the header retained were verified; selected sources drive internal derivation. Preserve unrequested state on Update. Explicit null/markers and omitted native columns remain distinct unqualified encodings; see SKILL.md | FSM grouping create/update | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.DEFAULTS | step | 30 | apply_default | applied->PPC.DEPENDENCIES;invalid->PPC.ISSUES | PPC.REFERENCES | stop | Apply only documented defaults with satisfied prerequisites |
