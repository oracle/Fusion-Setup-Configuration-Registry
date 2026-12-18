# Product-team onboarding package

The end user supplies the policy in their chosen format. The LLM interprets it
using the selected workflow's verified product references and template metadata,
and authors SRC rules JSON directly. Product teams supply business meanings and
the output contract, not a document-format recipe or a deterministic converter.

Use [product-input-template.json](product-input-template.json) to collect product
knowledge. The [workflow directory](supported-workflows.md) lists profiles and
reference navigation. These are product inputs, not a new end-user rule language.

| Supply or confirm | Product-owned knowledge |
| --- | --- |
| Workflow and template | Exact workflow/task identity, owner/reviewers, supported native JSON shape and selected-template compatibility evidence |
| Attributes | Object-scoped codes, fact aliases, types, synonyms, units, sign/currency, null and display/code distinctions; no sample-policy allowlist |
| Associations and flexfields | Cardinality, child correlation, aggregate meaning, customer contexts and authoritative resolution routes |
| Routing and outcomes | Available action/recipient types, hierarchy meaning, supported sequencing, voting, notification and no-match semantics |
| Runtime readiness | General checks applied only to dependencies actually used by the supplied policy; no fixture users, BUs, levels or thresholds |
| Acceptance evidence | Synthetic examples clearly separated from product requirements, plus cases derived for each actual policy |

Do not ask product teams to restate facts available in the selected template.
Retain verified label/code reconciliations with their template evidence. Resolve
conflicts explicitly; never substitute a similar label or database column.

## Onboard a workflow

1. Keep its knowledge under the owning product's `references/workflows/<workflow-slug>/`
   directory and preserve source provenance. Keep product-wide references at their
   existing locations. Provide navigation for semantics, objects/attributes, associations,
   flexfields, dependent objects, template contract, enablement and acceptance cases.
2. Register workflow code, display name, aliases, owner/reviewers and its
   `references/workflows/<workflow-slug>/` directory in
   `workflow-directory.json` under `schemaVersion: 1`. Declare explicit allowed
   originating tasks, their default, and preparation coverage/limitations. The [common profile](workflow-profile.md) resolves
   shared settings and path conventions. Add `workflow-exceptions.md` in that
   product directory only for exceptions; do not create a product JSON profile.
   Generate missing catalog-backed product task skills and delegate their SRC
   mechanics to the common task. Each registration must declare `securityTask`
   pointing to the security-owning task's `references/security-requirements.json`.
   Supply its exact task code/name, seeded role code/name and associated
   configuration privilege codes/names, including the approved custom-role option.
   The common task reads these requirements; do not duplicate a universal Financials
   role requirement in its adapters or use a privilege code as an FSM task code.
3. Describe the native SRC rules JSON required by that consumer, including
   identity, stages, rules, conditions, actions and dependency representation.
   The [shared output contract](interpretation-contract.md) provides the observed
   common shape; verify it against the selected product template. Pin actual
   workbook identity, hash and code bindings per run. Seeds are maintained as
   current; no release/version selection is needed. Keep historical
   workbook pins and example-specific requirements in acceptance fixtures.
4. Review LLM-authored SRC JSON against representative policies and metadata.
   Check unsupported or ambiguous requirements explicitly. Do not require a typed
   intermediate file or fixed policy source-location syntax.
5. Inspect the template's import signature and record its hash-bound
   [native import interface](workflow-profile.md#product-exceptions). Verify
   output validation, actual native import/save/readback and direct ZIP packaging
   for each supported template/platform. The direct ZIP must contain the exact
   saved populated workbook and imported JSON. Generate Rules/native ZIP macros
   are not a qualification requirement for this delivery route. Record [local adapter limits](local-validation-limits.md)
   separately from product/template support. A gap in either blocks its dependent
   execution stage; it must not silently change the policy.
   Generate the [recorded qualification report](operation-capabilities.md#correlate-recorded-native-qualification)
   from retained native plans and package results. Keep original execution identity
   distinct from current verification and record failed attempts as well as passes.
6. Register the workflow and its exception reference in
   [supported workflows](supported-workflows.md). Verify the approved upload
   route. Representative transaction cases are product reference material,
   not a completion gate for the flow ending at ESS.

Knowledge coverage does not certify template exposure or runtime behavior.
Fictional examples illustrate contracts; their recipients, thresholds, hierarchy
levels, currencies and notification choices must not become product defaults.
Reuse the shared preparation/upload flow instead of creating a task-level copy.
