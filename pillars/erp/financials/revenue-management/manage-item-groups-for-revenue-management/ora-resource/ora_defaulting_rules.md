# Item Groups Defaults and preservation

## Rules

| Field or Group | Create | Update | Evidence Boundary |
| --- | --- | --- | --- |
| Business inputs | Request explicit values where required | Preserve every field outside the requested change | Template presence does not establish a default |
| Inventory identifiers | Supply portable organization and item references | Preserve original target identity | Fusion resolves identifiers during import |
| Translation language and flexfield segments | Require verified defaults or explicit qualified inputs | Preserve existing rows and values | Do not infer SourceLang from Language or silently clear blank segments |

## Task Nodes

Input validation and design enforcement apply the preservation rules above.
