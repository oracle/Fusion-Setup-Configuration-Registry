# Manage Products Defaults and Presence

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.DEFAULTS | step | 40 | apply_default | resolved->MPR.DESIGN;pending->MPR.DESIGN;invalid->MPR.ISSUES | MPR.DEPENDENCIES | stop | Requested presence states and source contract available |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Product business values | No business default; code, name and family choice are explicit | New product | No | |
| Target identity | Generated or matched by native owning workflow; not portable input | Create or cross-environment import | No | |
| Unrequested update fields | Carry established before-state values; do not serialize an unspecified edit as an empty value | Unrelated update | No | |
| Description clearing | No replacement default; apply Description Presence Policy | Explicit request to clear ProductDesc | No | |
| Product-name change | No implicit name or translation propagation; apply Product Name Change Policy | Explicit product-name change | No | |

Do not invent business codes, names, descriptions, languages, dates or flags.
Preserve omitted, explicit empty and null as different intents. Description
presence and clearing are owned by the policy below; do not require an earlier
successful clearing operation merely to prepare a reviewable clear candidate.
Apply the reference resource's representation boundary to name-only selectors.
A test fixture value is not a production default or evidence of reference validity.

## Description Presence Policy

| Situation | What Happens |
|---|---|
| ProductDesc omitted on update | Preserve the existing description from established before-state in the required native carrier. Omission of business intent is not an instruction to emit an empty cell |
| Nonempty description supplied | Preserve the exact requested string. Do not trim whitespace into an implicit clear |
| Explicit request to clear with empty string or null | Retain a distinct clear intent. Prepare an empty ProductDesc CSV field for each explicitly selected description; never serialize the text null, None, an invented sentinel or an inherited default |
| Empty string or null without an explicit clear intent | Resolve whether the request means preserve or clear before an update candidate is approved; report MPR.CLEAR_SCOPE_REQUIRED when ambiguous |
| Clear request without language scope | Establish whether the product description, specified translation descriptions, or both are requested. A product clear does not silently authorize clearing every translation. Report MPR.CLEAR_SCOPE_REQUIRED until the selected fields are explicit |
| Clear request with complete before-state and explicit scope | Keep ProductCode, ProductName, ProductFamilyCode, parent references, Language and SourceLang unchanged. Carry unrequested values from that same snapshot; change only the selected ProductDesc fields. Keep the acquired native members, headers and metadata intact |
| Main and translation carriers overlap | Reconcile their requested and preserved values before preview. Do not carry a nonempty value for the same selected description in one member while requesting its clear in another. If the relationship is unresolved, retain the affected candidate as pending rather than inventing language propagation |
| Candidate is structurally complete | Return prepared_with_pending_verification and delegate review, immutable approval and the single native import to core.data-loader. An empty field is the clear candidate representation, not proof that native update processing will clear it |
| Native operation has completed | Independently export the saved state through the owning supported workflow. Require every selected description to be empty and every unrequested value, translation and unrelated product to equal the approved before-state before reporting cleared |
| Selected description remains nonempty | Report MPR.CLEAR_NOT_APPLIED with the actual saved value. Do not report success from an import receipt or silently retry with another representation |
| Unrequested value changed | Report MPR.CLEAR_PRESERVATION_FAILED and the actual partial outcome; retain the before-state and diagnostics for the owning recovery workflow. Do not assume automatic rollback |

The policy normalizes business intent and prepares the existing native CSV
carrier. It does not assert a universal native null token or generalize blank
create behavior to an observed update result. Native acceptance and saved-state
verification remain separate outcomes. If the native import retains the old
description, that observation remains a failed clearing result until a supported
alternative representation is established; do not invent one.

## Product Name Change Policy

| Situation | What Happens |
|---|---|
| Product-name change requested | Keep ProductCode unchanged as the native migration matching identity. Retain the current and requested main names as separate intent values; a name edit does not authorize a code change |
| Translation-name scope absent | Establish whether the main name, specified translated names, or both are requested. Do not assume that a main-name change authorizes replacing every translated name; report MPR.INPUT_MISSING for the absent scope |
| Before-state or native parent-binding contract unavailable | Hold the affected rename carrier with MPR.EXECUTION_UNSUPPORTED and pending native binding. Do not fabricate an executable archive or infer the old or new parent-reference value from column spelling. This hold does not invalidate unrelated create or description operations |
| Native parent-binding qualification | Require recorded qualification evidence for the selected target contract, covering unchanged-code matching, the main-name value, the translation parent-reference value, selected translated-name values and any source-language propagation. A header-only template or a successful description update does not qualify a rename |
| Qualified mapping and complete scope available | Serialize the requested main and selected translated names according to that binding. Preserve the exact PJT_PROJECT_PRODUCT.ProductName header and prefix; changing its cell to the qualified relationship value is distinct from changing a displayed translated name |
| Unrequested values | Carry ProductCode, ProductFamilyCode, descriptions, Language, SourceLang and unselected translated names from the same established before-state. Reconcile main and translation carriers before preview; hold a conflict or unqualified propagation instead of silently changing an unrequested name |
| Candidate is structurally complete | Return prepared_with_pending_verification and delegate immutable review, approval and the single import to core.data-loader. Qualification evidence does not replace the current artifact approval, execution identity checks or saved-state verification |
| Native operation has completed | Independently export through the owning supported workflow. Require exactly one intended product under the unchanged ProductCode, the requested main and selected translated names, correct translation-parent associations, unchanged language-row counts and every unrequested value and unrelated product preserved before reporting renamed |
| Native result differs from intent | Report failed or partial with the actual name, parent-association, row-count or preservation differences. Do not report success from an accepted import or retry with another name representation automatically |
| Saved-state evidence unavailable | Report MPR.VERIFICATION_UNAVAILABLE; leave the rename unverified and use the owning verification workflow. Do not infer successful matching or preservation |

This policy owns name-change preparation and verification. It does not supply an
unqualified old-versus-new parent-reference mapping or authorize a native
qualification operation. Qualification and later imports require their selected
owning workflow, explicit operation scope and applicable approval. Product-code
editing remains an invalid unsupported operation for this task.
