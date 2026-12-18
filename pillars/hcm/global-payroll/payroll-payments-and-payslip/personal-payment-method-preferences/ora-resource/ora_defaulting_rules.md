# Personal Payment Method Preferences Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|

No automatic defaults are configured. For CREATE, leave an omitted Payment Amount Type unset without prompting for a value. For MERGE, preserve the latest existing Payment Amount Type unless the user explicitly supplies a validated replacement. Explicit Amount, Percentage, and Both selections retain their existing code mappings in ora_reference_lookups.md.

## Sources

- Developer instruction: remove only automatic Payment Amount Type defaulting to Both (B); preserve explicit selections and all other task behavior.
