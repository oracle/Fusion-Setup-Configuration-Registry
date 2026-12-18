# Manage AutoPost Criteria Sets Defaults

UI-observed initialization is evidence for the tested form, not proof of a universal product default. Preserve explicit supported user choices. Values in populated reference rows are never default sources.

On update, preserve every unspecified current parent field and existing child value from the fresh complete baseline. The create defaults below apply only to new parents or genuinely new child fields; they never reset retained fields. Explicit supported changes override the preserved value. Missing baseline values remain unresolved rather than being filled from a similar definition.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | N | Omitted; fresh UI initialization | No |  |
| SubmitApprovalAsCreator | Y | Omitted; fresh UI initialization | No |  |
| SubmitAllPrioritiesFlag | Y | Omitted; fresh UI initialization | No |  |
| ActualFlag | A | Omitted; fresh row UI initialization | No |  |
| NumOfPriorityOptions | Blank | Process All Yes and no explicit verified retained value | No |  |
| EffectiveDaysBefore; EffectiveDaysAfter | Blank; Blank | Omitted; fresh UI initialization | No |  |
| SecurityFlag | Required explicit UI-equivalent value | Blank was rejected as required. Explicit Y matches the UI-created package and passed a bounded disabled-set, Process All, specific-ledger Actual/All-period create with complete parent/criterion read-back. The documented SECURITY_FLAG enables definition access set security. This is a verified choice for that compatible create scope, not a universal default or proof of another target's policy. Do not infer permission to disable it or change access assignments | No |  |
| Ledger, source, category, period, priority | No default | Collect all selection decisions; All is an explicit scope choice | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.DEFAULTS | step | 40 | apply_default | success->AP.DESIGN;failure->AP.RETURN_ISSUES | AP.DEPENDENCIES | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create AutoPost Criteria Set form, saved synthetic criteria set and reopened options; Enabled initially clear, batch creator approval initially selected, Process All initially Yes, number-of-criteria conditional enablement, Actual row default and All/Actual/Encumbrance choices were observed. Numeric zero in the limited-criteria count produced GL-781529; signed date offsets persisted in a saved, reopened and exported UI case. Distinct tuples at equal priority saved; an exact duplicate tuple at a different priority was rejected with GL-781250. A ledger-set criterion with a compatible named period also saved, reopened and exported. These are UI/export results, not successful native-import claims. Before/after FSM exports confirmed exact linkage and ALL tokens. No tenant-specific choice is reusable input.

Oracle sources: [26D posting overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/automatic-or-manual-journal-posting.html), [26D AutoPost execution](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/how-can-i-run-the-autopost-process.html), [26D GL_AUTOMATIC_POSTING_SETS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingsets-10188.html), [26D GL_AUTOMATIC_POSTING_OPTIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingoptions-10185.html), [journal categories GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html), [REST endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html). Verify latest applicable docs and actual target metadata; do not equate API version with quarterly release.

Public ADF source/category resolution was live-verified. Public ADF catalog inspection did not establish a direct criteria-set definition GET. Code-backed conclusions and their revision limits are stated below; the root cause of the native create failure remains unresolved. Definition-read coverage is owned by ora_reference_lookups.md. Some optional UI fields may be absent from the FSM package; a visible input alone never authorizes an invented CSV column.

See the [verified code and runtime evidence](ora_reference_lookups.md#evidence-and-boundaries) for the task contract and revision limits.
