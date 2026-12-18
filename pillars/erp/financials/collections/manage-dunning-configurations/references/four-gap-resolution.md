# Source-language update contract

For an existing Dunning translation, supply the exact parent Name and Language key. An explicit SourceLang update must include the intended Name and Description, including values that should remain unchanged. Select a source language with an existing translation row in this plan. This defines the supported preparation path; it does not claim that every other language-reference arrangement is invalid in Fusion.

Language identifies the translation row. SourceLang records provenance. Changing SourceLang does not ask this skill to translate, copy or infer text. Supply every intended text and provenance change explicitly. The preview must retain the exact provenance notice showing the selected row and before/after SourceLang.

Preserve the parent identity, audit fields, details, other translations and other plans. Reconciliation must compare the full selected aggregate and reject unrequested text propagation. A reverse update requires a matching current aggregate, a separate design and exact import approval. Do not automatically retry an uncertain update.

This is offline preparation support. Native persistence and any native translation side effects require later governed qualification.

## Other capability boundaries

This update does not enable invoice-copy attachment/delivery, context migration for plans with existing details, or physical Delete. Keep their current task-specific validation boundaries. Do not substitute disabling, end-dating or omitted rows for deletion, or silently replace old details during a context change.

The [native operation contracts](native-operation-contracts.md) now describe the existing native invoice-attachment implementation, scalar root Update and native Delete interfaces. Their availability does not add an adapter execution route. In particular, invoice delivery must not be described as absent solely because a plan-flag parameter is unused in a different inspected path.
