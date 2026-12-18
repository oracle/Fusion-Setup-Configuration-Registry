# Ordinary workbook edits

The workbook supports governed updates to the Default Card Expense Type and
existing mapping targets for one rule at a time. It derives a complete
translation preservation payload from the exact fresh baseline, including
blank descriptions. A forward candidate can also populate a blank mapping
target. Nonproduction `EXM_MC_PRODUCT_CODE` round trips verified an
existing-rule default edit and an existing mapping-target replacement. The
mapping-target round trip validated the unchanged default in both exact ZIPs
and preserved every other business value and row identity. Each separately
approved restoration reproduced the original non-audit state. Submit only after
candidate-specific Data Loader approval.

The rule's Name and Source Lookup Type and each code's full portable key must
already exist uniquely. The compiler accepts only changed, nonempty, single-line
default or target codes. This preservation-only mode rejects Create, Clear, Description requests, key or
ownership changes, direct translation input, and operation/default overrides.
An unchanged workbook yields no package.

The preview distinguishes requested business updates from derived parent context
and translation preservation. Every selected-parent translation is derived with
its exact Language, Description and SourceLang. Independent translations are
preserved even if the root's translated Description setter runs in another
worker language. Root-before-related import traversal and literal translation
setters underpin this contract. Source IDs and public verification entry point
are declared in ordinary-state-contract.json.

Before candidate use, normalize and independently revalidate the exact ZIP against
the bound baseline, template metadata, full derived state and complete current
lookup evidence. Validate every transmitted default and every source/target code,
including unchanged parent context. Editing workbook reference sheets cannot
establish validity. The task-local validate-ordinary-state command provides an
offline proof. Submit only through the active Run Book and Data Loader after
the exact-candidate Task Hook passes with `--require-governed-forward`.

Reconciliation checks all identities and non-audit business values across roots,
mappings and translations. For this preservation-only mode, root Description
also remains equal to baseline. Any omitted, new, unrelated or changed translation
fails. The distinct restoration mode retains its own original-state contracts.

A reverse plan must use a fresh post-forward export and newly derived
dependencies. Never copy the forward baseline binding into a reverse candidate.
Verify forward success first and obtain a new exact design confirmation and
native candidate-specific approval for the reverse operation. No cleanup is
automatic, and a failed earlier test remains failed after successful restoration.

Description Language is collected separately for the distinct
[Description compiler](description-workbook.md). Its forward route permits a
change when it affects only the selected language. Choices come from that existing rule's exported language
keys, not a global installed-language inference. No Description request is
silently reduced to the root's export-session projection. Reverse and Clear
retain separate requirements.
