# Cross-Validation Rules Design Policy Reference

This file has no Task Nodes and introduces no task-level business-data gates. The developer explicitly delegates validation to Oracle FBDI. Do not require synthetic combinations, full current-rule baselines, local comparison, segment/hierarchy checks or audit confirmations before the existing FBDI workflow.

Keep the FBDI-only boundary. Do not use FSM export/import or direct REST/ESS/ERP Integrations to bypass core Data Loader. Do not silently change supplied INSERT/DELETE actions or configured import mode. Any requested source/settings change goes through a fresh core preview; task validation delegation does not approve a mutation.

Oracle INSERT may create or update an existing rule name; Replace can remove rules absent from the input. Those are documented effects, not locally verified target outcomes. Do not claim a create-only, identical, no-op or safe-replacement result without evidence, and do not silently select Replace. Core Data Loader retains its preview and approval of the exact request.

## Natural-Language Rule Translation

This section is authoring guidance for a newly requested rule, not target-data validation or a new pre-import gate. Oracle evaluates the validation filter only when the condition is true; the validation must describe an allowed outcome. Use the following synthetic examples only after exact technical segment codes, COA code and enabled preference have been supplied. The symbolic segment codes below are example inputs, not inferred mappings.

| Natural-Language Intent | Condition Filter | Required Validation Filter | Authoring Result |
|---|---|---|---|
| Department 0410 must not use account 6300 | DEPT_CODE / Equals / 0410 | ACCT_CODE / Does not equal / 6300 | Department 0410 with account 6300 fails; other accounts can satisfy this rule |
| Department 0410 may use only account 6300 | DEPT_CODE / Equals / 0410 | ACCT_CODE / Equals / 6300 | Do not invert only into a prohibition |
| Departments 0410 and 0420 may use only accounts 6300 or 6400 | DEPT_CODE / Equals / 0410;0420 | ACCT_CODE / Equals / 6300;6400 | Explicit membership lists stay within the same segment; retain leading zeros |
| Across this entire COA, account 6300 must never be used | Empty condition triple | ACCT_CODE / Does not equal / 6300 | Blank condition applies universally only because scope was explicit |
| If department 0410 and region WEST, forbid account 6300 or product P9, except a named exception | Unresolved Boolean grouping/exception | Not generated from a guess | Ask for the exact condition and allowed-validation grouping or simpler rules; do not split it into stronger independent restrictions |
| Screenshot filters and an error message describe different departments | Do not choose a screenshot field as authoritative | Ask which intended rule to author | Treat the image as reference data, not permission to create its existing record |

For the first example, department 0410/account 6300 must be represented as a failure of the required predicate, not Equals 6300. Other department values are outside that rule's condition. This semantic explanation is generation guidance, not a runtime smoke test or a claim about existing target data.

Do not change effective scope from one department to all departments or from prohibiting one combination to allowing only that combination. Do not import desktop spreadsheet shorthand as FBDI operators. Do not generate Replace, DELETE, a UI write or an alternate REST route from a create request.

## Sources

Developer's FBDI-only scope and latest validation instruction; [Oracle 26D import processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html).

NLP support added 2026-12-02 from the developer request and screenshot concept, using synthetic examples. Oracle [26D rule semantics](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/cross-validation-rules.html) documents the conditional implication and empty-condition behavior; [26D FBDI processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html) documents positional filters, repeated header fields and value separators. The 26D Financials landing page was verified as current on 2026-12-02.
