# Manage Item Classes Reference Lookups

The fresh same-target Manage Item Classes task export and the approved Run Book
context are the supported evidence sources for this workflow. These rules do
not authorize an undocumented REST fallback.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_item_class_package_baseline | Before final-package readiness validation | Fresh same-target task-level FSM export, target and release identity, process status, archive inventory, headers, and fingerprint | Require successful task evidence, an unchanged separate baseline, and the exact delta-package scope and format defined in Lookup Execution Rules | Sanitized baseline and delta-package receipt with per-member submitted and excluded row counts | Stale, partial, wrong-target, warning, failure, missing member, or ambiguous evidence blocks |
| resolve_parent_item_class | Before CREATE or parent change | Complete current item-class export, the complete normalized proposed item-class delta, and supplied ParentItemClassName | Resolve exactly one eligible enabled parent from the effective target hierarchy and validated proposed classes using the Parent Resolution Contract below; a valid proposed CREATE parent need not already exist in Fusion | Parent natural key, target and proposed match counts, resolved identity count, parent origin, eligibility, and hierarchy order | Zero eligible matches across both sources, conflicting identities, ambiguity, disabled parent, invalid proposed ancestor, self-parenting, or cycle blocks |
| find_item_class_conflict | Before CREATE or material UPDATE | Complete current item-class export and requested class identity and definition | Match ItemClassCode and ItemClassName, then compare parent, type, flags, generation methods, and supported associations | Existing match, conflicting definition, or create-candidacy receipt | Equivalent match requires reuse; conflict, duplicate identity, or incomplete scope blocks |
| resolve_item_class_references | Before packaging explicit associations | Fresh task export and approved Run Book references for lifecycle phases, attachment categories, assignees, entities, groups, and attributes | Require one exact applicable match for every explicit non-inherited reference | Natural keys and eligibility receipts only | Zero, many, inactive, incompatible, or unsupported matches block |
| verify_post_import_item_class | After a successful central Data Loader import | Fresh same-target task-level re-export and requested supported definition | Require one exact class for each requested row and compare its parent relationship, class Description, all supported non-inherited requested values, and NIR graph rows; compare unrelated baseline setup semantically for unintended changes | Sanitized verification receipt and semantic differences | Zero, many, mismatch, warning, or incomplete export requires reconciliation; do not replay blindly |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Task export | Use a fresh same-target Manage Item Classes export with successful task status as the baseline and reference authority. |
| Baseline preservation | Keep the complete successful target export unchanged as a separate baseline for identity, hierarchy, reference resolution, and post-import comparison. Build a distinct import ZIP; never append proposed rows to the complete exported data for replay. |
| Delta-package format | Use the baseline member paths, ASM metadata, exact CSV headers, column order, encoding, and value formats. Retain every original CSV member; a member with no requested supported records contains its original header only. Preserve non-data members unchanged. |
| Delta-package scope | Submit only requested new item-class rows and explicitly requested supported association rows necessary for those classes. Include an existing-class change only with explicit update intent and approved impact assessment. Existing roots, reused parents, unrelated classes, and their associations remain lookup evidence, not import records. No delete or replace-all action is authorized; excluding a row from the import is not a request to delete it from the target. |
| Delta-package receipt | Compare submitted rows against the approved normalized delta, not against the baseline as if omitted rows were deletions. Record baseline and separate final-package fingerprints, member/header checks, per-member submitted and excluded baseline counts, intended creates and approved updates, and zero unintended writes or delete instructions. Unexpected rows, missing requested rows, or missing required members block preview. |
| Validation scope | Validate every submitted row and all its applicable target/proposed dependencies. Retain unrelated baseline diagnostics separately; defects confined to excluded records do not require replay or remediation to create the requested classes. A defect affecting a submitted row, requested association, chosen ancestor, required reference, or baseline authority still blocks. |
| Broader export container | Accept a broader functional-area or offering export only when the archive is available, every member required by this task completed successfully with no warning or partial rows, every failure is proven outside this task, and target, release, freshness, hierarchy, headers, and fingerprint are verified. Record and disclose the scoped exception. |
| Inherited lifecycle phase or attachment category | Treat it only as inheritance evidence and never copy it into the child-class delta. |
| EGO_ITEM_USER_DEF_ATTRS association | Classify it as unsupported in this package path; its presence in an export is not proof that this workflow may create the association. |
| Unresolved reference | Stop. Do not fuzzy-match, select the first row, invent a physical identifier, or call an undocumented endpoint. |
| Receipt | Record target, release, task code, as-of time, normalized inputs, match counts, natural keys, eligibility, process status, archive fingerprint, and sanitized evidence; exclude credentials, tokens, and sensitive payloads. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MICS.RESOLVE_REFERENCES | step | 20 | reference_lookup | resolved->MICS.CHECK_DEPENDENCIES;blocked->MICS.HANDLE_ERROR;failure->MICS.HANDLE_ERROR | MICS.VALIDATE_INPUT | stop | Resolve every applicable local reference from approved export and Run Book evidence |

## Parent Resolution Contract

Apply this contract to resolve_parent_item_class for the complete proposed
item-class delta, including forward references. Preserved baseline rows are
not additional create requests. This resolves dependencies locally; creation
remains in the existing single FSM import through core.data-loader.

| Situation | What Happens |
|---|---|
| Proposed identities | Apply required-input and find_item_class_conflict checks to every proposed row before accepting it as a parent. Reject duplicate proposed codes or names and conflicting target identities. Retain exact reuse and explicitly approved update classifications; do not turn a target conflict into a new parent. |
| Parent source | Match ParentItemClassName exactly in the current export and validated proposed rows. A proposed parent must be enabled and eligible. Count an existing class and its exact reusable proposal as one canonical identity, not two matches; do not fuzzy-match or invent IDs. |
| Effective hierarchy | Retain target relationships and incorporate the proposed definitions; replace an existing edge only for an explicitly approved parent change. Reject self-parenting, cycles including affected target ancestors, unresolved or ambiguous edges, disabled parents, and invalid proposed ancestors. New-class chains must reach an eligible existing target ancestor. |
| Input order | Resolve the complete set before rejecting a forward reference. Derive a parent-before-child hierarchy order independently of row order, with ItemClassCode as a stable tie-breaker for independent siblings. Return all requested levels for the same FSM import; do not require precreating parents or manual imports by level. |
| Evidence per proposed row | Retain class identity, requested parent, exact target match count, exact proposed match count, canonical resolved identity count, target/proposed origin, eligibility, and blocking reason or successful resolution. Zero target matches alone is not a failure when one eligible proposed parent resolves. A summary PASS cannot replace this evidence. |

Other reference resolvers retain their existing sources and eligibility rules;
a proposed item class does not establish unrelated lifecycle, attachment, NIR,
or EFF references. Every applicable task gate must pass before Data Loader
preview; parent resolution does not waive input or design failures.

Package-format source: Oracle Fusion Cloud Applications 26D, Export and Import CSV File Packages, Modify Setup Data in a CSV File: https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html. All CSV members remain present; unused data members retain headers only.
