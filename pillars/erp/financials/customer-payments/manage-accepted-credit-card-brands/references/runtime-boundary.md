# Card Brands preparation boundary

`scripts/fsm_task_adapter.py` is the task's fixed offline preparation extension.
The filename and command/artifact protocol remain stable for existing callers;
the implementation is not a configurable FSM framework.

- The only package is `IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS`, with its exact
  brand, translation and issuer-range CSV schemas and metadata member.
- Brand and translation create/update fields, immutable identities, derived
  `Code`, the create-only digit-check default and Accepted value normalization
  are fixed source-backed task rules. Issuer ranges remain preservation data.
- Translation inheritance, independent-language preservation, parent-qualified
  CSV context, narrow reverse updates and fresh-export reconciliation remain
  task-owned behavior. Metadata and unrelated values remain protected.
- `e2e-adapter.json` describes that implementation. It cannot install other
  tasks/entities, change field types, grant operations, alter defaults or add
  generic date-alias, nullable-key or unresolved-field override policies.
  A changed business contract requires reviewed task code and regression tests.

The helper prepares and verifies this task's candidate before Data Loader intake.
Its package, baseline and all-cell comparison checks are local preconditions,
not a substitute for Core validation. It has no authentication, remote transport,
job submission, import approval, polling or cross-task orchestration. The active
Run Book, Data Loader and Task Hook retain their governed responsibilities.
Never rebuild or modify an immutable artifact already retained for approval or
submission by Core. Changed inputs require a fresh governed attempt.

The regression bundle retains the existing business and output-safety checks
and adds attempts to repurpose the helper through altered task/schema/policy
metadata. These must fail before producing a candidate.
