# Workbook intake and lookup preflight

Use assets/ManageCorporateCardExpenseTypes_Input.xlsx. Sheet guidance occupies rows 1–3; exact headers are on row 4 and data starts on row 5. The two sheets are Corporate Card Expense Types (code business fields) and Lookup Type Details (optional labels for the existing fixed lookup type). Do not place operational instructions or approvals in cells. The source workbook is business data only.

Older workbooks containing all four original sheets remain accepted only when both Translations and Lookup Type Translations have blank data tables. Populated legacy translation tables are rejected with an explicit unsupported-input message; they are never silently ignored. The legacy sheet definitions are retained solely to validate old workbook structure. Missing required sheets, partial legacy layouts and unknown sheets are rejected. Explicit translation maintenance remains unqualified and is not offered in the current template; automatically initialized translations during ordinary code creation are unchanged.

Codes, set codes, languages and text must remain text, preserving leading zeros and literal spaces. Sequence accepts signed integer text up to 18 digits; numeric Excel sequence cells are accepted only within 15-digit safe precision. Start Date and End Date accept strict ISO text or whole-day Excel serials with date-only display formats, using the workbook's 1900 or 1904 date system. Ordinary formats such as m/d/yyyy, dd-mmm-yyyy and yyyy\-mm\-dd, including escaped/quoted separators and locale prefixes, are supported. Fractional dates, time-bearing formats, timestamps, out-of-range dates and the fictitious 1900 leap day are rejected. Enabled accepts Yes/No labels or exact package codes Y/N. Existing-record blank cells preserve existing values. No implicit clearing is implemented.

The parser rejects formulas, macros, external relationships, embedded/query data, duplicate ZIP members, unsafe paths, unexpected sheets/headers, unknown populated columns, conflicting duplicate identities, booleans/errors and lossy numeric identifiers. Blank table rows are ignored. Every supplied value retains sheet/cell provenance. A workbook/chat correction must produce a new reviewed artifact and preserve the original source hash; it cannot carry forward approval of a changed candidate.

```sh
python scripts/workbook_intake.py <workbook.xlsx> --output <new-project-artifact.json>
python scripts/workbook_intake.py <workbook.xlsx> --lookup-evidence <captured-evidence.json> --environment <target-name> --output <new-preflight-artifact.json>
```

Use durable project artifact paths. The script refuses output overwrite, makes no network request and cannot import. The active implementation router must select core.fusion-api.apps-common.lookups and the supported core REST client for each live lookup. Follow the owning ora_reference_lookups.md contracts, active identity/privilege checks and diagnostic persistence. Do not run direct URLs as an alternative execution route.

## Captured lookup evidence contract

The implementation workflow must supply independently captured evidence, never assertions taken from workbook cells. Top-level keys are task_code, environment, captured_at (timezone-aware ISO timestamp), and checks. Evidence must be from the selected environment and captured within the workflow's freshness limit (at most 60 minutes); refresh it before candidate handoff.

Every check contains status=succeeded, complete=true, has_more=false, source_ref pointing to the retained routed evidence, and rows. Preserve raw request/response and origin/pagination diagnostics separately in the project. Unavailable and incomplete checks stop this deterministic preflight; they are distinct from successful zero-match and ambiguity. Any separately supported governed application-validation decision belongs to the active core workflow and does not alter these results.

| Check | Required contract |
|---|---|
| type | Exactly one EXM_CARD_EXPENSE_TYPE, actual ViewApplicationId, ModuleId and CustomizationLevel |
| sets | One exact SetCode match per selected code; SetId and a verified view_compatible=true |
| codes | Complete fixed-type/view population; set_aware=true; each row includes literal LookupCode, SetCode, Meaning, EnabledFlag and preserved business values. Generic REST rows alone cannot satisfy this contract. |
| languages | For translation intake: exact LanguageCode and available=true, including Source Language where supplied |

Follow [set-aware lookup evidence](set-aware-lookup-evidence.md) and use `scripts/assemble_lookup_evidence.py` to establish contextual identities from the currently described one-to-one child and independently resolved reference sets. This is a read-only identity join, not a DFF operation. Stop if that relationship, a complete child identity, the set mapping or set/view association cannot be proven. Never add set identity by assumption, choose the first code match, treat an empty FSM export as absence or default a reference set to COMMON.

Preflight produces operation intent and cell provenance, not a validated import candidate. It checks contextual code matches, set compatibility, resulting meaning uniqueness and date relationships, defaults new Enabled to Y, retains old blanks and blocks unqualified translation propagation. Fixed parent labels produce an update intent only. A result with candidate_ready=false never authorizes or bypasses adapter validation or Data Loader.

Use `scripts/prepare_workbook_candidate.py` for code-only FSM workbooks. Populated Lookup Type Details selects Apps Common Lookups prerequisites and requires a qualified Data Loader write contract, which is currently missing. Capture with `--bind-parent-view` and use `scripts/prepare_lookup_type_patch.py` for an exact, validated label payload and complete staged plan. Recheck retained intent with `--verify-prepared`; both commands return `BLOCKED_LOADER_CONTRACT` and exit nonzero until a Data Loader contract is qualified. The helper performs no HTTP and grants no approval. [Fixed lookup-type label updates](lookup-type-label-updates.md) defines the workflow. No missing Task Hook REST command or parent CSV route is used.

FSM code candidates retain the exact normalized design, package integrity, deterministic build and reconciliation requirements and active Run Book/core.data-loader approval flow. Label writes remain blocked by the Data Loader contract gap documented in `ora_rest_execution.md`; no direct REST fallback is allowed. Verify the approved labels and protected fields from independent fresh captures before any mixed-workbook code stage. The code builder accepts parent labels only when already satisfied, records `verified_parent_labels`, and emits no parent CSV row. Already-matching labels need no PATCH or write approval. Keep each stage's initiation, outcome, readback and Run Book synchronization separate. Stop before retry after failures, timeouts or lost responses; complete the whole workbook only after all requested stages reconcile.
