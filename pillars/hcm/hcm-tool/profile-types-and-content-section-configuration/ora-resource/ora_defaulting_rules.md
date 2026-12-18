# Profile Types and Content Section Configuration Defaulting Rules

## Standard Defaults

| Task Code | Task Name | Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_TYPES | Profile Types | Resolution precedence | Explicit user value; approved project decision; one dominant comparable; documented Oracle rule or safe exclusion; deterministic review-only generation | A technical value is absent | No | resolve_profile_business_context |
| HRT_MANAGE_PROFILE_TYPES | Profile Types | Comparable configuration | No comparable selected | No single source-backed comparable is clearly dominant | No | find_dominant_profile_configuration |
| HRT_MANAGE_PROFILE_TYPES | Profile Types | Profiles V2 seeded target | No default | No exact seeded type is explicitly supplied or resolved from approved evidence | No | |
| HRT_MANAGE_PROFILE_TYPES | Profile Types | Optional component group | Omitted | No explicit value, approved decision, dominant comparable, or documented rule supports it | No | |
| HRT_MANAGE_PROFILE_TYPES | Profile Types | Model-profile section field presentation | For the selected model profile type, preserve the returned section-template Summary/Detail/Hidden display, labels and order from its eligible Person-base B/null-SourceCode and section-template M properties for generic model types; GUIDE uses template G inventory with field-matched Person P/B/null-SourceCode inheritance, Summary/Detail-to-Show conversion, stable template ordering on ties and native G serialization as documented in references/guide-property-selection.md; show resolved fields informationally without confirmation. Ask one focused question only for a genuinely unresolved supported business choice, with field purpose, options and consequences as defined in references/business-intent-contract.md#targeted-field-clarification; retain prior answers. A visible catalog field plus hidden blank-input alternative is resolved, not a choice. Job is one model type, not a template category; do not reuse its field list for others. Do not guess missing metadata or bypass validator defects; final package approval remains required | Any supported non-PERSON model section creation; explicit supported overrides take precedence and Person retains its separate intake flow | No | resolve_model_content_section_properties |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_TYPES | Profile Types | PTCS.PROPOSAL | decision | 4 | apply_default | review_complete->PTCS.NORMALIZE;clarification_required->PTCS.CLARIFY | PTCS.DISCOVERY | stop | Discovery yields one safe review-only proposal |
