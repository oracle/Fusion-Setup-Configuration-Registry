# Learning configuration decision ownership

Read [availability and intake](availability-and-intake.md) first. Ownership does not establish target-release applicability. Ask only about the settings selected by the user. Present related decisions in
one grouped review, using verified current values. An omitted choice is unchanged.

| Decision | Owner and consumer |
|---|---|
| Catalog access, learner/manager request flows and prior-completion defaults | Configure Learning Defaults; preserve independent learner and manager choices |
| Learner hierarchy and assignment defaults | Configure Learning Defaults; resolve selected hierarchy through its owner |
| Configure Evaluation | Excluded from this update workflow; questionnaire authoring remains with its owner |
| Virtual attendance defaults | Configure Learning Defaults; provider readiness remains separate |
| Conversations, self-service browsing and alert flags | Configure Learning Defaults owns only exposed configuration fields |
| Legacy completion-certificate configuration and artwork library | Retained concepts; unresolved service mappings block execution. Authoring templates/content belongs to their owning providers; no invented configuration fields |
| Concurrency, automatic processing and execution identity | Configure Background Processing |
| Job submission, scheduling and operational workload tests | Separately requested operations workflow using Core ESS |
| Existing catalog items, assignments and user groups | Their owning task; configuration defaults do not implicitly rewrite existing records |

Business intent and current values are separate from recommended tuning. Do not
apply reference defaults over current settings. No question should ask the user
to supply a technical fact that an available declared reader can resolve.
