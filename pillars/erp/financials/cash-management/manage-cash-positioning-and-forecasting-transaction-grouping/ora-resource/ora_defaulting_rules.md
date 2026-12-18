# Transaction grouping defaulting rules

A UI initializer is not invoked by the FSM import hook. Disclose the proposed value in the normalized design and serialize it explicitly. Omission on update preserves the baseline; explicit blank is a separate request.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_CE_CP_DIMENSION_SOURCE.SourceDefaultValue | NOVALUE | create only and value omitted; source-backed UI proposal explicitly shown in design | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.DEFAULT | step | 10 | apply_default | pass->TG.INPUT;fail->TG.ISSUES | none | stop | create or update |

## Evidence

- SRC-CS-UIAM: CubeDimensionAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-CEO: CeCpDimensionSourcesEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
