# Catalog acceptance coverage

Use the packaged task contracts below for acceptance planning.

All 57 non-CAP acceptance cases map to the authored contracts below. Historical
version 8 fixtures retain their original source version; their task selectors
follow the canonical names. This review does not relabel historical offline
fixtures or claim that conditional operations have passed on a live target.

| Task | Acceptance cases | Contract and operation boundary |
|---|---|---|
| Manage Self-Paced Learning | SPL-AT-01–SPL-AT-09 | [Task contract](../manage-self-paced-learning/SKILL.md); [approved SPL-AT-01 clarification and scenarios](../manage-self-paced-learning/references/spl-at-01-proposal-readiness.md) distinguish preliminary proposals from execution readiness; verify the selected operation, preserve readback and partial outcomes. |
| Manage Events | EVT-AT-01–EVT-AT-08 | [Task contract](../manage-events/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |
| Manage Courses | CRS-AT-01–CRS-AT-08 | [Task contract](../manage-courses/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |
| Manage Learning Paths | LPT-AT-01–LPT-AT-08 | [Task contract](../manage-learning-paths/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |
| Manage Official Communities | OCM-AT-01–OCM-AT-08 | [Task contract](../manage-official-communities/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |
| Manage Categories | CAT-AT-01–CAT-AT-08 | [Task contract](../manage-categories/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |
| Manage Topics | TOP-AT-01–TOP-AT-08 | [Task contract](../manage-topics/SKILL.md); verify the selected operation, preserve readback and partial outcomes. |

The nine foundation dependencies remain baseline or conditional checks:
profile options, lookups, value sets, flexfields, security profiles, questionnaires,
Redwood extensions, filtered lists and data roles. Do not create every foundation
or treat a Describe response as proof of people access or write privileges.

The 2026-10-02 reconciliation adds full component ancestry and requested-field
mapping checks to each registration resolver. Community subtype/lifecycle
restrictions, Event parent/activity creation and Path section nesting remain
mandatory. See [REST and registration reconciliation](rest-registration-contract.md).

Live acceptance uses an environment-bound Run Book, only the designated test
accounts, the existing default CAP as a read dependency, immutable test artifacts
and the selected route’s approval gate. Record each case as passed, blocked,
failed or pending; keep actual test IDs in the project, never in this reusable skill.
