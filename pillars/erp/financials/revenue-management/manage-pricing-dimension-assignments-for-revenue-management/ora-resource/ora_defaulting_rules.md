# Pricing dimension assignments - Defaulting and preservation

## Rules

| Field or Group | Create | Update | Evidence Boundary |
| --- | --- | --- | --- |
| Source mappings | Require field-specific evidence | Retain all other slots including blanks | Never derive source IDs from display text |
| Translation and flexfield values | Require release-specific evidence | Preserve unchanged rows, SourceLang, context and segments | Blank input does not authorize clearing |

## Task Nodes

Input validation and design enforcement apply the preservation rules above.
