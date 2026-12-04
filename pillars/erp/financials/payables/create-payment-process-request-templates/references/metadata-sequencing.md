# PPR export-local metadata sequencing

## Source evidence

`NodeSequence` describes ordering within an exported XML document; it is not
a fixed business object identifier. The task descriptor's historical sequence
numbers must not be used to reject an otherwise valid exact-task export solely
because its numbering differs. Entity identity remains bound to the declared
business object name, exact XML node path, ordered CSV headers and field types.

The task's six source-derived `package.entities` contracts retain the same
`PaymentProcessRequestTemplateVO` root and exact paired XML node paths. Their
historical sequence values remain fixture defaults; they are not fixed business
object identities. The task enables the existing `export-local` policy to accept
positive sequence numbers from each supported export while validating its
structure. No source export or import candidate is rewritten to renumber it.

## XML document group

`package.nodeSequencePolicy.xmlFileByEntity` maps all six entities to the single
logical XML document group `PaymentProcessRequestTemplateVO`. This is the group
identifier for the common XML tree, not an extra ZIP member or a claimed download
filename. All six declared paths begin with
`/PaymentProcessRequestTemplateVO/PaymentProcessRequestTemplateVORow`:

| Entity | Node below the common root | Hierarchy level |
| --- | --- | --- |
| `ORA_PAYMENT_PROCESS_REQUEST_TEMPLATES` | root row | 1 |
| `ORA_PPR_BU_GROUP` | `BusinessUnitGroup/BusinessUnitGroupVORow` | 2 |
| `ORA_PPR_CURRENCY_GROUP` | `CurrencyGroup/CurrencyGroupVORow` | 2 |
| `ORA_PPR_LE_GROUP` | `LegalEntityGroup/LegalEntityGroupVORow` | 2 |
| `ORA_PPR_PAY_GROUP` | `PayGroup/PayGroupVORow` | 2 |
| `ORA_PPR_SOURCE_GROUP` | `SourceGroup/SourceGroupVORow` | 2 |

Sequence values must be positive integers and unique within the same document
and hierarchy level. Two child entities cannot share a sequence. A root and
child can share a sequence because their hierarchy levels differ. The policy
requires a complete entity mapping and supporting evidence. It does not relax
exact task identity, successful export status, object inventory, node paths,
ordered CSV headers, attribute types, schema fingerprint or archive safety.

## Reconciliation

Use the unmodified exact-task export as input to the normal `reconcile` command.
Numbering differences alone must not prevent comparison of requested values,
source effects, preservation or the exact membership of all five collections.
A local matching result remains `COMPARISON_ONLY` with
`persistenceVerified: false`; the independent acquisition and import observations
in [persistence verification](persistence-verification.md) are still required.
Do not repeat a successful create import to work around a readback error.
