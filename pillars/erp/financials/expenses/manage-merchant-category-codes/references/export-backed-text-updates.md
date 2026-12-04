# Export-backed code text updates

Meaning and Description updates use the ordinary FSM candidate route when the
complete existing code and its language rows are retained in the current export.
The workbook fields and blank-means-preserve behavior are unchanged.

Before normalization/build, refresh references, including the complete installed
language population. Bind that environment/time/source evidence and the exact
template and current-export hashes to the snapshot. The existing
`translation_verification` envelope supplies installed identities for this
check; its new-code policy does not authorize existing-code text changes.

For each changed code, require exactly one retained translation per installed
language with matching parent identity and both original label fields. Each
SourceLang must resolve to a self-source row. Every inherited row must match its
source's original Meaning and Description. Exactly one self-source row must
match both projected code labels. No session locale or US default is assumed.
Missing, duplicated, inconsistent, cyclic or ambiguous relationships block.

Overlay only the requested text fields on that source row and rows inheriting
from it. Preserve their Language and SourceLang, independently translated
groups, omitted fields, DFFs and unrelated rows. Submit the existing owned TL
rows explicitly in the native translation CSV; never create translation
identities, reassign SourceLang or synthesize export-omitted seeded rows.

The independent package verifier derives expected child values from the
retained originals, then checks each candidate field. Fresh post-import export
reconciliation must prove the actual code text, complete translation population
and preservation requirements. Candidate validation is not live qualification.
Review any restoration separately; blank workbook cells do not clear text.

Source basis: SRC-MCC-FSM-TEXT-UPDATE in evidence.md. The direct REST stages for
export-omitted seeded codes and lookup-type labels were withdrawn in v0.4.0.
Those requests remain unsupported; this FSM route does not replace them.
Live inherited-text behavior has not yet been qualified by offline regression tests.
