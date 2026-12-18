# Source language for new period profiles

Each new profile has one source translation for its Name and optional Description.
The request may omit source_language. FSCR uses exactly two selection paths:

1. An explicit source_language wins. With catalog evidence, match a Fusion code
   or the returned Description exactly after case and outer-space normalization.
   Do not silently correct, translate or replace an invalid explicit choice.
2. If omitted, select the single target languagesLOV row with InstalledFlag B.
   This is the approved FSCR defaulting policy. It is not a claim about Oracle
   FSM omission defaults, the user's session language or the language of the text.

No project-language fallback applies. No language code or label is a constant in
the resolver. Multiple installed languages are fine; the omitted-input default
requires exactly one base row. No or multiple base rows requires an explicit
business-language choice. A failed, incomplete, wrong-target or stale read needs
implementation-owner investigation; it does not establish invalid customer data.

Explicit null, empty and whitespace-only choices are invalid. Only an omitted
field requests the default. Description remains optional and is copied unchanged;
this workflow does not translate its content or add arbitrary language rows.

## Acquire the target catalog

At the skill's evidence-acquisition phase, use the public core REST CLI through
the read-only helper. The selected project's active Run Book must bind the same
HTTPS target. This operation reads configuration; it creates no export process.

```text
python3 pillars/erp/project-financial-management/project-control/manage-period-profiles/scripts/acquire_language_lookup.py --project-root project/PROJECT --environment https://selected-fusion-origin --output project/PROJECT/artifacts/language-lookup.json --dry-run
```

The dry run checks project/target/output binding without login, a network call or
writing evidence. Remove --dry-run at the declared read-only acquisition step.
Use a new output file. The helper paginates the unfiltered languagesLOV collection
through the core client, requests LanguageCode, Description, InstalledFlag and
ActivationStatus, and checks count, offset and hasMore on every page. It retains
the target, endpoint, acquisition time and complete returned rows. Evidence is
valid for at most 1800 seconds. InstalledFlag B/I is the selected-language
eligibility check; ActivationStatus is retained without introducing another gate.

Pass --language-lookup <language-lookup.json> to prepare_import.py,
evaluate_task_rules.py and verify_readback.py when source_language is omitted or
contains a business-language label. A supplied catalog is always checked; a failed
catalog never falls back to the export-only route. Existing explicit native-code
requests can continue using the demonstrated task-export pair without a catalog.
That compatibility path reports catalogValidation not_checked and label null;
it does not claim installed-language catalog validation.

## Package, preview and verification

Normalize a working copy only and retain the original request unchanged. Populate
Language and SourceLang with the same resolved code. The existing requirement
that this self-source pair is demonstrated in the complete qualified target task
export remains in force. Catalog membership alone does not prove a task-specific
translation relationship. A missing demonstrated pair is an evidence limitation,
not proof that the language is uninstalled.

Preparation reports sourceLanguages per profile: requestedChoice, code, returned
label, source, policy, catalogValidation and, for catalog resolution, catalogSha256.
An omitted choice reports source target_base_language and policy
fscr_target_base_language. The evaluator retains this evidence and verifies the final archive
translation codes. The owner includes sourceLanguages in finalData for the Task Hook
preview and checks current-use evidence before approval.
Show the label/code, selection origin and policy alongside core's unchanged
preview Markdown. Never rewrite the final native archive or add an approval prompt.
Expiry or changed resolution stops before upload and requires fresh preparation,
validation and approval. Bulk profiles resolve independently; one invalid profile
prevents the entire local package from being written.

For subsequent independent readback, retain the resolved native package and
preparation report. The comparison must use the same resolved source language;
when using verify_readback.py to regenerate it from an omitted/label request,
provide --preparation-report <original-preparation-report.json> and current matching catalog evidence. The helper checks the retained request hash and original resolved code/origin before comparing. Investigate a changed resolution;
never reinterpret the original requested state from a later default. Import
status, export acquisition approvals and full baseline preservation still follow
the existing owning workflows.

The resource rules in ora_reference_lookups.md own the resolver contract;
ora_defaulting_rules.md owns the FSCR policy. The current Oracle
[26D endpoint index](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-languages-list-values.html)
and [26D language schema](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-languageslov-languagecode-get.html)
document the read resource and returned fields, not a Period Profiles FSM default.
